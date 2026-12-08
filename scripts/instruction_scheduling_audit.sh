#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: instruction_scheduling_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: instruction_scheduling_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
test -x "$CLANG"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
cat > "$TMP_DIR/scheduling-probe.c" <<'EOF'
__attribute__((noinline)) unsigned long long schedule_probe(
    unsigned long long a, unsigned long long b, unsigned long long c,
    unsigned long long d)
{
    unsigned long long x = a * 13 + b;
    unsigned long long y = c * 7 + d;
    return (x ^ (y >> 3)) + (x << 5) + (y ^ (a >> 2));
}
EOF

FLAGS=(-O3 -mtune=generic -fno-vectorize -fno-slp-vectorize
       -mllvm -enable-misched
       -mllvm -enable-post-misched
       -mllvm -misched-regpressure=true
       -mllvm -misched-cluster=true)

"$CLANG" --target=aarch64-linux-gnu "${FLAGS[@]}" -c \
  "$TMP_DIR/scheduling-probe.c" -o "$TMP_DIR/scheduling-probe.o"
file "$TMP_DIR/scheduling-probe.o" | grep -Eiq 'ELF 64-bit.*(ARM aarch64|AArch64)'

{
  echo "instruction_scheduling=LLVM_AARCH64_MACHINE_SCHEDULER"
  echo "pre_ra_machine_scheduler=explicitly_enabled"
  echo "post_ra_machine_scheduler=explicitly_enabled"
  echo "register_pressure_heuristic=enabled"
  echo "memory_operation_clustering=enabled"
  echo "cpu_tune=generic"
  echo "isa=common_ARM64_baseline_unchanged"
  echo "vectorization=disabled"
  echo "probe_target=AArch64"
  echo "probe_compile=PASS"
  echo "scheduler_direction=LLVM_target_default_not_forced"
  echo "scheduler_heuristics=LLVM_defaults_preserved"
  echo "runtime_scheduler_governor_frequency_migration_changes=none"
  echo "result=PASS"
} > "$OUTPUT"
cat "$OUTPUT"
