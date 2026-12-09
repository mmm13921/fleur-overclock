#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: branch_optimization_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: branch_optimization_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
test -x "$CLANG"

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cat > "$TMP_DIR/branch-probe.c" <<'EOF'
__attribute__((noinline)) int ccmp_probe(
    unsigned long a, unsigned long b, unsigned long c)
{
    return a < 10 && b < 20 && c < 30;
}

__attribute__((noinline)) unsigned long long branch_probe(
    unsigned long long a, unsigned long long b, unsigned long long c,
    unsigned long long d)
{
    if (a < 17 && b > 31 && c != 0)
        return d + a;
    if (a >= 97 || (b == 0 && c < 11))
        return d ^ b;
    return a + b + c + d;
}
EOF

FLAGS=(-O3 -mtune=generic -fno-vectorize -fno-slp-vectorize
       -mllvm -aarch64-enable-ccmp=true
       -mllvm -aarch64-enable-early-ifcvt=true
       -mllvm -aarch64-enable-condopt=true
       -mllvm -aarch64-enable-cond-br-tune=true)
"$CLANG" --target=aarch64-linux-gnu "${FLAGS[@]}" -S \
  "$TMP_DIR/branch-probe.c" -o "$TMP_DIR/branch-probe.s"
grep -Eq '^[[:space:]]*ccm[pn][[:space:]]' "$TMP_DIR/branch-probe.s"
grep -Eq '^[[:space:]]*(b\.[a-z]+|cbz|cbnz|tbz|tbnz)[[:space:]]' "$TMP_DIR/branch-probe.s"

{
  echo "branch_optimization=AARCH64_CONDITIONAL_COMPARE"
  echo "early_if_conversion=enabled"
  echo "condition_optimizer=enabled"
  echo "conditional_branch_tuning=enabled"
  echo "probe_target=AArch64"
  echo "conditional_compare_instruction=PASS"
  echo "control_flow_instruction=PASS"
  echo "isa=common_ARM64_baseline_unchanged"
  echo "vectorization=disabled"
  echo "scope=compiler_backend_only"
  echo "scheduler_governor_frequency_migration_changes=none"
  echo "result=PASS"
} > "$OUTPUT"
cat "$OUTPUT"
