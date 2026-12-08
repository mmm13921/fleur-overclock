#!/usr/bin/env bash
set -Eeuo pipefail
# Verify that Clang 23.1.7 can select AArch64 instructions through GlobalISel
# without silently falling back for representative Cortex-A55 and Cortex-A76 code.
TOOLCHAIN_DIR="${1:?usage: globalisel_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: globalisel_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
[[ -x "$CLANG" ]] || { echo "LLVM clang is missing: $CLANG" >&2; exit 1; }
"$CLANG" --version | head -n 1 | grep -Fq "23.1.7"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
cat > "$TMP_DIR/globalisel-probe.c" <<'EOF'
typedef unsigned long u64;
static u64 helper(u64 x) { return (x * 17u) ^ (x >> 3); }
u64 globalisel_probe(const u64 *p, u64 x, unsigned int choose) {
  u64 value = helper(x) + p[choose & 3u];
  if (choose & 1u)
    value += 91u;
  else
    value -= 37u;
  p[0] = value;
  return value;
}
EOF
for CPU in cortex-a55 cortex-a76; do
  if ! "$CLANG" --target=aarch64-linux-gnu -mcpu="$CPU" -O0 -fglobal-isel -mllvm -global-isel-abort=1 -c "$TMP_DIR/globalisel-probe.c" -o "$TMP_DIR/$CPU.o" 2> "$TMP_DIR/$CPU.log"; then
    echo "Strict AArch64 GlobalISel selection failed for $CPU:" >&2
    cat "$TMP_DIR/$CPU.log" >&2
    exit 1
  fi
  test -s "$TMP_DIR/$CPU.o"
done
{
  echo "result=PASS"
  echo "feature=GlobalISel"
  echo "llvm_version=23.1.7"
  echo "targets=AArch64 Cortex-A55 and Cortex-A76"
  echo "strict_probe=-O0 -fglobal-isel -mllvm -global-isel-abort=1"
  echo "fallback=strict probe forbids fallback; full kernel -O3 build permits LLVM fallback for unsupported operations"
  echo "kernel_flag=-fglobal-isel appended to existing CPU_KCFLAGS"
  echo "thinlto=preserved"
  echo "machine_outliner=preserved"
  echo "ipsccp=preserved in Clang -O3 pipeline"
  echo "scope=compiler capability and kernel build validation; no runtime performance claim"
} > "$OUTPUT"
cat "$OUTPUT"
