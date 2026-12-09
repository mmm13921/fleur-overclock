#!/usr/bin/env bash
set -Eeuo pipefail

TOOLCHAIN_DIR="${1:?usage: dead_code_elimination_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: dead_code_elimination_audit.sh TOOLCHAIN_DIR OUTPUT}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
OBJDUMP="$TOOLCHAIN_DIR/bin/llvm-objdump"
test -x "$CLANG" || { echo "DCE audit: Clang missing: $CLANG" >&2; exit 1; }
test -x "$OBJDUMP" || { echo "DCE audit: llvm-objdump missing: $OBJDUMP" >&2; exit 1; }
echo "DCE audit: toolchain present"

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

int entry(int value)
{
    int unused_value = dead_local_function() + dead_local_data;
    (void)unused_value;
    return live_helper(value);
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

# Compile and link separately so any frontend, ThinLTO, or linker failure
# is visible in the Actions log. Do not enable section-GC linker flags.
"$CLANG" --target=aarch64-linux-gnu -O3 -mtune=generic \
  -fvisibility=hidden -fno-vectorize -fno-slp-vectorize -flto=thin \
  -c "$TMP_DIR/entry.c" -o "$TMP_DIR/entry.o"
echo "DCE audit: entry translation unit compiled"

"$CLANG" --target=aarch64-linux-gnu -O3 -mtune=generic \
  -fvisibility=hidden -fno-vectorize -fno-slp-vectorize -flto=thin \
  -c "$TMP_DIR/dead.c" -o "$TMP_DIR/dead.o"
echo "DCE audit: dead-symbol translation unit compiled"

"$CLANG" --target=aarch64-linux-gnu -O3 -mtune=generic -flto=thin \
  -fuse-ld=lld -nostdlib -Wl,-e,entry \
  "$TMP_DIR/entry.o" "$TMP_DIR/dead.o" -o "$TMP_DIR/dce-probe.elf"
echo "DCE audit: ThinLTO AArch64 link completed"

"$OBJDUMP" -f "$TMP_DIR/dce-probe.elf" > "$TMP_DIR/dce-file.txt"
grep -Eiq 'architecture:[[:space:]]*(aarch64|arm64)' "$TMP_DIR/dce-file.txt" || {
  echo "DCE audit: output is not an AArch64 ELF:" >&2
  cat "$TMP_DIR/dce-file.txt" >&2
  exit 1
}
"$OBJDUMP" -t "$TMP_DIR/dce-probe.elf" > "$TMP_DIR/dce-symbols.txt"
grep -Eq '[[:space:]]entry$' "$TMP_DIR/dce-symbols.txt" || {
  echo "DCE audit: live entry symbol missing:" >&2
  cat "$TMP_DIR/dce-symbols.txt" >&2
  exit 1
}
if grep -Eq 'dead_local_function|dead_local_data|dead_external_function|dead_external_data' "$TMP_DIR/dce-symbols.txt"; then
  echo "DCE audit: an unused symbol survived ThinLTO:" >&2
  cat "$TMP_DIR/dce-symbols.txt" >&2
  exit 1
fi
grep -Eq '[[:space:]]live_helper$' "$TMP_DIR/dce-symbols.txt" || {
  echo "DCE audit: required live helper was removed:" >&2
  cat "$TMP_DIR/dce-symbols.txt" >&2
  exit 1
}
echo "DCE audit: unused symbols removed; live symbols retained"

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
