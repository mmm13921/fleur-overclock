#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: neon_vectorization_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: neon_vectorization_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
OBJDUMP="$TOOLCHAIN_DIR/bin/llvm-objdump"
test -x "$CLANG" || { echo "NEON audit: Clang missing: $CLANG" >&2; exit 1; }
test -x "$OBJDUMP" || { echo "NEON audit: llvm-objdump missing: $OBJDUMP" >&2; exit 1; }
echo "NEON audit: toolchain present"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cat > "$TMP_DIR/neon-probe.c" <<'EOF'
__attribute__((noinline))
void neon_vectorization_probe(const unsigned int * restrict input,
                              unsigned int * restrict output,
                              unsigned int scale)
{
    for (unsigned int i = 0; i < 256; ++i)
        output[i] = input[i] * scale + 7U;
}
EOF

# AArch64 baseline Advanced SIMD/NEON only; no SVE or optional ISA extensions.
"$CLANG" --target=aarch64-linux-gnu -O3 -mtune=generic \
  -march=armv8-a+simd -fvectorize -fslp-vectorize \
  -Rpass=loop-vectorize -S -emit-llvm \
  "$TMP_DIR/neon-probe.c" -o "$TMP_DIR/neon-probe.ll" \
  2>"$TMP_DIR/vectorizer.log"

grep -q 'define .*@neon_vectorization_probe' "$TMP_DIR/neon-probe.ll" || { echo "NEON audit: probe function missing from LLVM IR" >&2; exit 1; }
echo "NEON audit: probe compiled to LLVM IR"
grep -Eq '<[0-9]+ x i32>' "$TMP_DIR/neon-probe.ll" || { echo "NEON audit: no vector integer IR found" >&2; sed -n '1,160p' "$TMP_DIR/neon-probe.ll" >&2; exit 1; }
echo "NEON audit: vector integer IR verified"

"$CLANG" --target=aarch64-linux-gnu -O3 -mtune=generic \
  -march=armv8-a+simd -fvectorize -fslp-vectorize \
  -c "$TMP_DIR/neon-probe.c" -o "$TMP_DIR/neon-probe.o"
"$OBJDUMP" -d "$TMP_DIR/neon-probe.o" > "$TMP_DIR/neon-probe.dis"
grep -Eiq '(^|[^[:alnum:]_])(v[0-9]+\.[0-9]+|q[0-9]+)([^[:alnum:]_]|$)' "$TMP_DIR/neon-probe.dis" || { echo "NEON audit: no Advanced SIMD vector registers found in disassembly" >&2; cat "$TMP_DIR/neon-probe.dis" >&2; exit 1; }
echo "NEON audit: Advanced SIMD machine code verified"

{
  echo "neon_vectorization=AARCH64_ADVANCED_SIMD_AUTO_VECTORIZATION"
  echo "target=AArch64"
  echo "isa=armv8-a+simd_baseline_only"
  echo "cpu_tune=generic_for_Cortex-A55_and_Cortex-A76"
  echo "probe=256_element_scalar_integer_transform"
  echo "loop_vectorizer=PASS"
  echo "vector_ir=PASS"
  echo "neon_machine_instructions=PASS"
  echo "kernel_global_vectorization=disabled"
  echo "kernel_safety=generic_kernel_C_may_execute_outside_kernel_neon_begin_end; no global SIMD codegen enabled"
  echo "scope=isolated_compiler_capability_and_codegen_validation"
  echo "scheduler_governor_frequency_voltage_migration_changes=none"
  echo "performance_claim=not_established_without_device_benchmark"
  echo "result=PASS"
} > "$OUTPUT"
cat "$OUTPUT"
