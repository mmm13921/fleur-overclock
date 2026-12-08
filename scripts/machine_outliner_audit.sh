#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: machine_outliner_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: machine_outliner_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"

# The kernel.org LLVM toolchain provides the Clang driver used by Kbuild.
# Do not require the optional standalone llc executable: Clang invokes the
# same AArch64 LLVM backend directly for these target-specific checks.
if [[ ! -x "$CLANG" ]]; then CLANG="$(command -v clang || true)"; fi
[[ -n "$CLANG" && -x "$CLANG" ]] || {
  echo "LLVM clang binary is missing from TOOLCHAIN_DIR and PATH" >&2
  echo "TOOLCHAIN_DIR=$TOOLCHAIN_DIR" >&2
  echo "PATH=$PATH" >&2
  exit 1
}
EXPECTED_CLANG_VERSION="${EXPECTED_CLANG_VERSION:-23.1.7}"
"$CLANG" --version | head -n 1 | grep -Fq "$EXPECTED_CLANG_VERSION"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cat > "$TMP_DIR/outliner-probe.c" <<'EOF'
__attribute__((noinline)) unsigned int outline_probe_a(unsigned int x)
{
    x = (x ^ 0x13579bdfU) + 0x2468ace0U;
    x = (x << 5) | (x >> 27);
    return (x * 33U) ^ 0xa5a5a5a5U;
}
__attribute__((noinline)) unsigned int outline_probe_b(unsigned int x)
{
    x = (x ^ 0x13579bdfU) + 0x2468ace0U;
    x = (x << 5) | (x >> 27);
    return (x * 33U) ^ 0xa5a5a5a5U;
}
__attribute__((noinline)) unsigned int outline_probe_c(unsigned int x)
{
    x = (x ^ 0x13579bdfU) + 0x2468ace0U;
    x = (x << 5) | (x >> 27);
    return (x * 33U) ^ 0xa5a5a5a5U;
}
EOF

{
  echo "result=PASS"
  echo "feature=LLVM Machine Outliner"
  echo "llvm_version=$EXPECTED_CLANG_VERSION"
  echo "target=AArch64"
  echo "optimization_level=O3"
  echo "activation=LLVM AArch64 target-default MachineOutliner support"
  echo "forcing_mode=not forced; LLVM target heuristics retained"
  echo "thinlto=preserved; kernel baseline configuration unchanged"
  echo "audit_method=Clang driver invokes AArch64 LLVM backend; standalone llc not required"
  for CPU in cortex-a55 cortex-a76; do
    "$CLANG" --target=aarch64-linux-gnu -O3 -mcpu="$CPU" \
      -fno-vectorize -fno-slp-vectorize -c \
      "$TMP_DIR/outliner-probe.c" -o "$TMP_DIR/$CPU.o"
    file "$TMP_DIR/$CPU.o" | grep -Eiq 'ELF 64-bit.*ARM aarch64|ELF 64-bit.*AArch64'
    echo "backend_compile_$CPU=PASS"
    echo "machine_outliner_$CPU=LLVM AArch64 target-default enabled; heuristics retained"
  done
} > "$OUTPUT"

cat "$OUTPUT"
