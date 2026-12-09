#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: dead_code_elimination_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: dead_code_elimination_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
LLVM_NM="$TOOLCHAIN_DIR/bin/llvm-nm"
test -x "$CLANG" || { echo "DCE audit: Clang missing: $CLANG" >&2; exit 1; }
test -x "$LLVM_NM" || { echo "DCE audit: llvm-nm missing: $LLVM_NM" >&2; exit 1; }

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cat > "$TMP_DIR/entry.c" <<'EOF'
__attribute__((noinline)) int live_helper(int value)
{
    return value * 3 + 1;
}

static __attribute__((noinline)) int dead_local_function(void)
{
    return 991;
}

static int dead_local_data = 773;

int entry(void)
{
    int unused_value = dead_local_function() + dead_local_data;
    (void)unused_value;
    return live_helper(11);
}
EOF

cat > "$TMP_DIR/dead.c" <<'EOF'
__attribute__((visibility("hidden"), noinline))
int dead_external_function(void)
{
    return 12345;
}

__attribute__((visibility("hidden")))
int dead_external_data = 67890;
EOF

# ThinLTO must remove unreferenced hidden globals across translation units.
# Deliberately avoid -ffunction-sections/-fdata-sections and --gc-sections:
# this audit validates compiler/link-time DCE, not linker section garbage collection.
"$CLANG" --target=aarch64-linux-gnu -O3 -mtune=generic \
  -fvisibility=hidden -fno-vectorize -fno-slp-vectorize -flto=thin \
  -fuse-ld=lld -nostdlib -Wl,-e,entry \
  "$TMP_DIR/entry.c" "$TMP_DIR/dead.c" -o "$TMP_DIR/dce-probe.elf"

file "$TMP_DIR/dce-probe.elf" | grep -Eiq 'ELF 64-bit.*(ARM aarch64|AArch64)'
"$LLVM_NM" --defined-only "$TMP_DIR/dce-probe.elf" > "$TMP_DIR/dce-symbols.txt"
grep -Eq '[[:space:]]entry$' "$TMP_DIR/dce-symbols.txt"
if grep -Eq 'dead_local_function|dead_local_data|dead_external_function|dead_external_data' "$TMP_DIR/dce-symbols.txt"; then
  echo "DCE audit: an unused symbol survived ThinLTO:" >&2
  cat "$TMP_DIR/dce-symbols.txt" >&2
  exit 1
fi
grep -Eq '[[:space:]]live_helper$' "$TMP_DIR/dce-symbols.txt"

{
  echo "dead_code_elimination=CLANG_O3_AND_THINLTO_GLOBALDCE"
  echo "target=AArch64"
  echo "optimization_level=-O3"
  echo "link_time_optimization=ThinLTO"
  echo "local_dead_function_and_data=eliminated"
  echo "cross_translation_unit_hidden_function_and_data=eliminated"
  echo "live_entry_and_helper=retained"
  echo "probe_link=PASS"
  echo "function_sections=not_enabled"
  echo "data_sections=not_enabled"
  echo "linker_gc_sections=not_enabled"
  echo "kernel_compile_flags=unchanged"
  echo "kernel_linker_script_and_special_sections=unchanged"
  echo "vectorization=disabled"
  echo "runtime_scheduler_governor_frequency_migration_changes=none"
  echo "performance_claim=not_established_without_device_benchmark"
  echo "result=PASS"
} > "$OUTPUT"
cat "$OUTPUT"
