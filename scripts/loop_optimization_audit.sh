#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: loop_optimization_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: loop_optimization_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
OPT="$TOOLCHAIN_DIR/bin/opt"
test -x "$CLANG"
test -x "$OPT"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cat > "$TMP_DIR/loop-probe.c" <<'EOF'
__attribute__((noinline)) unsigned int loop_transform_probe(
    const unsigned int * restrict input,
    unsigned int * restrict output,
    unsigned int scale)
{
    unsigned int checksum = 0;
    for (unsigned int i = 0; i < 64; ++i) {
        unsigned int value = input[i];
        value = value * scale + (i & 7U);
        output[i] = value;
        checksum ^= value;
    }
    return checksum;
}
EOF

# Preserve a canonical loop in the input IR so the explicit loop pipeline,
# rather than front-end full unrolling or SIMD vectorization, is what is tested.
"$CLANG" --target=aarch64-linux-gnu -O1 -mtune=generic \
  -fno-unroll-loops -fno-vectorize -fno-slp-vectorize \
  -S -emit-llvm "$TMP_DIR/loop-probe.c" -o "$TMP_DIR/loop-probe.ll"
grep -q 'br i1' "$TMP_DIR/loop-probe.ll"

# LICM needs MemorySSA. Run it through LLVM's loop-mssa adaptor instead of
# invoking the ordinary loop pass manager without MemorySSA.
PASSES='loop-simplify,lcssa,loop-rotate,loop-mssa(licm),loop-unroll,loop-deletion'
"$OPT" -passes="$PASSES" \
  -S "$TMP_DIR/loop-probe.ll" -o "$TMP_DIR/loop-optimized.ll"
grep -q 'define .*@loop_transform_probe' "$TMP_DIR/loop-optimized.ll"
"$CLANG" --target=aarch64-linux-gnu -O3 -fno-vectorize -fno-slp-vectorize \
  -c "$TMP_DIR/loop-optimized.ll" -o "$TMP_DIR/loop-probe.o"
file "$TMP_DIR/loop-probe.o" | grep -Eiq 'ELF 64-bit.*(ARM aarch64|AArch64)'

{
  echo "loop_optimization=LLVM_LOOP_ROTATE_LICM_UNROLL_DELETE"
  echo "passes=$PASSES"
  echo "target=AArch64"
  echo "probe=64_iteration_scalar_load_transform_store_loop"
  echo "front_end_loop_unrolling=disabled_for_probe_input"
  echo "licm_memoryssa=enabled_via_loop_mssa_adaptor"
  echo "explicit_loop_pipeline=PASS"
  echo "probe_compile=PASS"
  echo "vectorization=disabled"
  echo "isa=common_ARM64_baseline_unchanged"
  echo "kernel_integration=existing_Clang_O3_loop_optimization_pipeline_retained; no new global unroll threshold"
  echo "scope=compiler_loop_transformation_validation_only"
  echo "scheduler_governor_frequency_migration_changes=none"
  echo "performance_claim=not_established_without_device_benchmark"
  echo "result=PASS"
} > "$OUTPUT"
cat "$OUTPUT"
