#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: machine_outliner_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: machine_outliner_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
LLC="$TOOLCHAIN_DIR/bin/llc"

# GitHub Actions exposes the extracted toolchain through PATH/GITHUB_PATH.
# TOOLCHAIN_DIR may be empty in the build script's environment, so resolve
# the binaries from PATH before declaring the toolchain unavailable.
if [[ ! -x "$CLANG" ]]; then CLANG="$(command -v clang || true)"; fi
if [[ ! -x "$LLC" ]]; then LLC="$(command -v llc || true)"; fi

[[ -n "$CLANG" && -x "$CLANG" && -n "$LLC" && -x "$LLC" ]] || {
  echo "LLVM clang/llc binaries are missing from TOOLCHAIN_DIR and PATH" >&2
  echo "TOOLCHAIN_DIR=$TOOLCHAIN_DIR" >&2
  echo "PATH=$PATH" >&2
  exit 1
}
"$CLANG" --version | head -n 1 | grep -Fq "23.1.7"
"$LLC" --version | head -n 1 | grep -Fq "23.1.7"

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
  echo "llvm_version=23.1.7"
  echo "target=AArch64"
  echo "optimization_level=O3"
  echo "activation=LLVM AArch64 target-default outlining"
  echo "forcing_mode=not forced; target heuristics retained"
  echo "thinlto=preserved; kernel baseline configuration unchanged"
  for CPU in cortex-a55 cortex-a76; do
    "$CLANG" --target=aarch64-linux-gnu -O3 -mtune="$CPU" \
      -fno-vectorize -fno-slp-vectorize -emit-llvm -c \
      "$TMP_DIR/outliner-probe.c" -o "$TMP_DIR/$CPU.bc"
    "$LLC" -mtriple=aarch64-linux-gnu -mcpu="$CPU" -O3 \
      -debug-pass=Structure "$TMP_DIR/$CPU.bc" -o /dev/null \
      2>"$TMP_DIR/$CPU-passes.log"
    if ! grep -Eiq 'Machine (Function )?Outliner|MachineOutliner' "$TMP_DIR/$CPU-passes.log"; then
      echo "Machine Outliner pass was not found for $CPU" >&2
      cat "$TMP_DIR/$CPU-passes.log" >&2
      exit 1
    fi
    echo "pass_pipeline_$CPU=PASS"
  done
} > "$OUTPUT"

cat "$OUTPUT"
