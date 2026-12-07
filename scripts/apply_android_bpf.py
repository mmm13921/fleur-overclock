#!/usr/bin/env python3
"""Enable and audit the Android-compatible eBPF baseline for Fleux 4.19."""
import pathlib
import subprocess
import sys

if len(sys.argv) != 4:
    raise SystemExit("usage: apply_android_bpf.py <source-dir> <output-dir> <audit-file>")

src = pathlib.Path(sys.argv[1]).resolve()
out = pathlib.Path(sys.argv[2]).resolve()
audit = pathlib.Path(sys.argv[3]).resolve()
config = out / ".config"
config_tool = src / "scripts" / "config"

# Fleux V12's dormant sk_msg implementation references the socket protocol
# callback but omits its local declaration. Enabling BPF_STREAM_PARSER compiles
# this path, so apply the minimal Linux 4.19-compatible declaration before build.
skmsg = src / "net" / "core" / "skmsg.c"
if not skmsg.is_file():
    raise SystemExit("net/core/skmsg.c is missing; cannot enable BPF stream parser safely")
skmsg_text = skmsg.read_text()
func = "struct sk_psock *sk_psock_init(struct sock *sk, int node)\n{\n"
decl = "\tstruct proto *prot = READ_ONCE(sk->sk_prot);\n"
if "psock->saved_destroy = prot->destroy;" not in skmsg_text:
    raise SystemExit("Unexpected sk_psock_init implementation; refusing an unsafe source rewrite")
if func not in skmsg_text:
    raise SystemExit("Cannot locate sk_psock_init() in net/core/skmsg.c")
start = skmsg_text.index(func) + len(func)
if decl not in skmsg_text[start:start + 256]:
    skmsg_text = skmsg_text[:start] + decl + skmsg_text[start:]
    skmsg.write_text(skmsg_text)

required_sources = [
    "kernel/bpf/core.c",
    "kernel/bpf/syscall.c",
    "kernel/bpf/verifier.c",
    "kernel/bpf/hashtab.c",
    "kernel/bpf/arraymap.c",
    "arch/arm64/net/bpf_jit_comp.c",
    "include/uapi/linux/bpf.h",
]
missing = [p for p in required_sources if not (src / p).is_file()]
if missing:
    raise SystemExit("BPF implementation files missing: " + ", ".join(missing))
if not config.is_file() or not config_tool.is_file():
    raise SystemExit("kernel .config or scripts/config is missing")

# Android's BPF loader and network accounting baseline, plus JIT and tracing.
# ARM64 Android 4.19 requires JIT-only BPF execution; bpfilter stays disabled.
enable = [
    "MODULES",
    "BPF_SYSCALL",
    "CGROUP_BPF",
    "BPF_JIT",
    "BPF_JIT_ALWAYS_ON",
    "PERF_EVENTS",
    "KPROBE_EVENTS",
    "BPF_EVENTS",
    "BPF_STREAM_PARSER",
    "NET_SCHED",
    "NET_CLS",
    "NET_CLS_ACT",
    "NET_CLS_BPF",
    "NETFILTER_XT_MATCH_BPF",
    "INET_DIAG",
    "INET_UDP_DIAG",
    "BPF_UNPRIV_DEFAULT_OFF",
]
for symbol in enable:
    subprocess.run([str(config_tool), "--file", str(config), "--enable", symbol], check=True)
subprocess.run([str(config_tool), "--file", str(config), "--disable", "BPFILTER"], check=True)

subprocess.run([
    "make", "-C", str(src), "O=" + str(out), "olddefconfig",
    "CC=clang", "LD=ld.lld", "LLVM=1", "LLVM_IAS=1",
], check=True)

required = [
    "CONFIG_MODULES=y",
    "CONFIG_BPF=y",
    "CONFIG_BPF_SYSCALL=y",
    "CONFIG_CGROUP_BPF=y",
    "CONFIG_HAVE_EBPF_JIT=y",
    "CONFIG_BPF_JIT=y",
    "CONFIG_BPF_JIT_DEFAULT_ON=y",
    "CONFIG_BPF_JIT_ALWAYS_ON=y",
    "CONFIG_PERF_EVENTS=y",
    "CONFIG_KPROBE_EVENTS=y",
    "CONFIG_BPF_EVENTS=y",
    "CONFIG_BPF_STREAM_PARSER=y",
    "CONFIG_NET_SCHED=y",
    "CONFIG_NET_CLS=y",
    "CONFIG_NET_CLS_ACT=y",
    "CONFIG_NET_CLS_BPF=y",
    "CONFIG_NETFILTER_XT_MATCH_BPF=y",
    "CONFIG_INET_DIAG=y",
    "CONFIG_INET_UDP_DIAG=y",
    "CONFIG_BPF_UNPRIV_DEFAULT_OFF=y",
]
lines = config.read_text().splitlines()
missing_config = [item for item in required if item not in lines]
if missing_config:
    raise SystemExit("Required Android eBPF config did not survive olddefconfig: " + ", ".join(missing_config))
if "# CONFIG_BPFILTER is not set" not in lines:
    raise SystemExit("BPFILTER must remain disabled; Android uses bpfloader, not bpfilter.")

# Android 4.19 ARM64 requires JIT-only eBPF execution for its base config.

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(
    "result=PASS\n"
    "kernel_bpf_sources=present (4.19 native implementation; no foreign BPF core backport)\n"
    "android_loader=CONFIG_BPF_SYSCALL=y; CONFIG_CGROUP_BPF=y\n"
    "jit=arm64 eBPF JIT enabled and JIT-only per Android 4.19 ARM64 requirements\n"
    "network_accounting=CONFIG_NETFILTER_XT_MATCH_BPF=y; CONFIG_INET_UDP_DIAG=y; CONFIG_NET_CLS_BPF=y; CONFIG_NET_CLS_ACT=y\n"
    "tracing=CONFIG_PERF_EVENTS=y; CONFIG_KPROBE_EVENTS=y; CONFIG_BPF_EVENTS=y\n"
    "stream_parser=CONFIG_BPF_STREAM_PARSER=y; sk_psock_init prot declaration compatibility fix applied\n"
    "security=CONFIG_BPF_UNPRIV_DEFAULT_OFF=y; BPFILTER disabled\n"
    "limitations=no BPF CO-RE/BTF promise; no Android userspace bpfloader or SELinux policy included\n"
    + "\n".join(required) + "\n"
)
print("Android eBPF config and source audit: PASS")
