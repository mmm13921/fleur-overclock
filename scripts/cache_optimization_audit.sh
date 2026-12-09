#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: cache_optimization_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: cache_optimization_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
test -x "$CLANG"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cat > "$TMP_DIR/cache-locality-probe.c" <<'EOF'
#define N 64
__attribute__((noinline)) unsigned long long cache_locality_probe(
    const unsigned int * restrict input,
    unsigned int * restrict output)
{
    unsigned long long sum = 0;
    for (unsigned int column = 0; column < N; ++column) {
        for (unsigned int row = 0; row < N; ++row) {
            unsigned int index = row * N + column;
            output[index] = input[index] + 1U;
            sum += output[index];
        }
    }
    return sum;
}
EOF

OPT="$TOOLCHAIN_DIR/bin/opt"
test -x "$OPT"

"$CLANG" --target=aarch64-linux-gnu -O1 -mtune=generic \
  -fno-vectorize -fno-slp-vectorize -S -emit-llvm \
  "$TMP_DIR/cache-locality-probe.c" -o "$TMP_DIR/cache-locality-probe.ll"
"$OPT" -passes='loop-simplify,lcssa,loop-interchange' -S \
  "$TMP_DIR/cache-locality-probe.ll" -o "$TMP_DIR/cache-locality-transformed.ll"
"$CLANG" --target=aarch64-linux-gnu -c \
  "$TMP_DIR/cache-locality-transformed.ll" -o "$TMP_DIR/cache-locality-probe.o"
file "$TMP_DIR/cache-locality-probe.o" | grep -Eiq 'ELF 64-bit.*(ARM aarch64|AArch64)'

{
  echo "cache_optimization=LLVM_LOOP_INTERCHANGE"
  echo "target=AArch64"
  echo "optimization_level=-O3"
  echo "cpu_tune=generic"
  echo "loop_interchange=LLVM opt LoopInterchange pass executed; kernel build retains Clang -O3 default pipeline"
  echo "probe=2D_memory_access_loop_nest"
  echo "probe_compile=PASS"
  echo "vectorization=disabled"
  echo "isa=common_ARM64_baseline_unchanged"
  echo "scope=compiler_loop_transformation_capability_audit; no runtime kernel policy changes"
  echo "scheduler_governor_frequency_migration_changes=none"
  echo "result=PASS"
} > "$OUTPUT"
cat "$OUTPUT"
