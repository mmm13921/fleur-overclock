#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: register_allocation_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: register_allocation_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
test -x "$CLANG"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
cat > "$TMP_DIR/register-pressure.c" <<'EOF'
__attribute__((noinline)) unsigned long long register_pressure_probe(
    unsigned long long a, unsigned long long b, unsigned long long c,
    unsigned long long d, unsigned long long e, unsigned long long f,
    unsigned long long g, unsigned long long h)
{
    unsigned long long v0 = a * 3 + b;
    unsigned long long v1 = c * 5 + d;
    unsigned long long v2 = e * 7 + f;
    unsigned long long v3 = g * 11 + h;
    unsigned long long v4 = (v0 ^ (v1 >> 3)) + (v2 << 2);
    unsigned long long v5 = (v2 ^ (v3 >> 5)) + (v0 << 4);
    unsigned long long v6 = (v4 * 13) ^ (v5 + v1);
    return v6 + v3 + v4 + v5;
}
EOF

FLAGS=(-O3 -mtune=generic -fno-vectorize -fno-slp-vectorize
       -mllvm -regalloc=greedy
       -mllvm -split-spill-mode=speed)
"$CLANG" --target=aarch64-linux-gnu "${FLAGS[@]}" -c \
  "$TMP_DIR/register-pressure.c" -o "$TMP_DIR/register-pressure.o"
file "$TMP_DIR/register-pressure.o" | grep -Eiq 'ELF 64-bit.*(ARM aarch64|AArch64)'

{
  echo "register_allocation=LLVM_GREEDY"
  echo "spill_splitting=speed"
  echo "optimization_level=-O3"
  echo "cpu_tune=generic"
  echo "isa=common_ARM64_baseline_unchanged"
  echo "vectorization=disabled"
  echo "register_pressure_probe=AArch64"
  echo "probe_compile=PASS"
  echo "allocator_scope=compiler_backend_only"
  echo "runtime_scheduler_governor_frequency_migration_changes=none"
  echo "result=PASS"
} > "$OUTPUT"
cat "$OUTPUT"
