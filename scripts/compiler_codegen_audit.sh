#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: compiler_codegen_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: compiler_codegen_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
test -x "$CLANG"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cat > "$TMP_DIR/load-store-probe.c" <<'EOF'
__attribute__((noinline)) unsigned long long load_store_probe(
    const unsigned int *input, unsigned int *output,
    unsigned int count, unsigned int bias)
{
    unsigned long long sum = 0;
    for (unsigned int i = 0; i < count; ++i) {
        unsigned int value = input[i];
        value = (value + bias) ^ (value >> 3);
        output[i] = value;
        sum += value;
    }
    return sum;
}
EOF

FLAGS=(-O3 -mtune=generic -fno-vectorize -fno-slp-vectorize
       -fglobal-isel -Wno-error=global-isel
       -mllvm -aarch64-enable-gisel-ldst-postlegal=true)
"$CLANG" --target=aarch64-linux-gnu "${FLAGS[@]}" -c \
  "$TMP_DIR/load-store-probe.c" -o "$TMP_DIR/load-store-probe.o"
file "$TMP_DIR/load-store-probe.o" | grep -Eiq 'ELF 64-bit.*(ARM aarch64|AArch64)'

{
  echo "compiler_codegen=AARCH64_GLOBALISEL_POSTLEGALIZER_LOAD_STORE_OPT"
  echo "pass_option=-mllvm -aarch64-enable-gisel-ldst-postlegal=true"
  echo "global_isel=enabled_for_probe; kernel retains existing GlobalISel configuration and fallback behavior"
  echo "target=AArch64"
  echo "optimization_level=-O3"
  echo "cpu_tune=generic"
  echo "vectorization=disabled"
  echo "isa=common_ARM64_baseline_unchanged"
  echo "probe=scalar_load_transform_store_loop"
  echo "probe_compile=PASS"
  echo "scope=compiler_backend_codegen_only"
  echo "runtime_scheduler_governor_frequency_migration_changes=none"
  echo "performance_claim=not_established_without_device_benchmark"
  echo "result=PASS"
} > "$OUTPUT"
cat "$OUTPUT"
