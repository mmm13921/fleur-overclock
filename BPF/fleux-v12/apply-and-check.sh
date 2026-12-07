#!/bin/sh
set -eu

if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <fleux-v12-source> <kernel-output-dir>" >&2
    exit 2
fi

SRC=$(CDPATH= cd -- "$1" && pwd)
OUT=$(CDPATH= cd -- "$2" && pwd)
KIT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PATCH="$KIT/0001-fleux-v12-skmsg-proto-init.patch"
FRAGMENT="$KIT/bpf.config"

[ -f "$SRC/net/core/skmsg.c" ] || { echo "Missing net/core/skmsg.c" >&2; exit 1; }
[ -f "$SRC/scripts/kconfig/merge_config.sh" ] || { echo "Missing merge_config.sh" >&2; exit 1; }
[ -f "$OUT/.config" ] || { echo "Missing $OUT/.config; create the base config first" >&2; exit 1; }

if grep -Fq 'struct proto *prot = READ_ONCE(sk->sk_prot);' "$SRC/net/core/skmsg.c"; then
    echo "skmsg compatibility declaration already present; skipping source patch"
elif grep -Fq 'struct proto *prot;' "$SRC/net/core/skmsg.c"; then
    echo "Found a different sk_psock_init() declaration style. Refusing an automatic edit; inspect the function and adapt the patch for this exact source." >&2
    exit 1
elif git -C "$SRC" apply --check "$PATCH"; then
    git -C "$SRC" apply "$PATCH"
else
    echo "Patch does not match this source revision. Do not force it; inspect sk_psock_init() manually." >&2
    exit 1
fi

"$SRC/scripts/kconfig/merge_config.sh" -m "$OUT/.config" "$FRAGMENT"
make -C "$SRC" O="$OUT" olddefconfig

required='CONFIG_BPF=y
CONFIG_BPF_SYSCALL=y
CONFIG_CGROUP_BPF=y
CONFIG_BPF_JIT=y
CONFIG_BPF_JIT_ALWAYS_ON=y
CONFIG_PERF_EVENTS=y
CONFIG_KPROBE_EVENTS=y
CONFIG_BPF_EVENTS=y
CONFIG_BPF_STREAM_PARSER=y
CONFIG_NET_CLS_BPF=y
CONFIG_NETFILTER_XT_MATCH_BPF=y
CONFIG_INET_UDP_DIAG=y
CONFIG_BPF_UNPRIV_DEFAULT_OFF=y'
printf '%s\n' "$required" | while IFS= read -r item; do
    grep -Fxq "$item" "$OUT/.config" || { echo "Missing required config: $item" >&2; exit 1; }
done

grep -Fxq '# CONFIG_BPFILTER is not set' "$OUT/.config" || {
    echo "BPFILTER must remain disabled for this Android baseline" >&2
    exit 1
}

echo "Fleux V12 Android BPF source/config preparation: PASS"
