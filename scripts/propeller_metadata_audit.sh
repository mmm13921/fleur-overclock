#!/usr/bin/env bash
set -Eeuo pipefail
TOOLCHAIN_DIR="${1:?toolchain directory required}"
OUT="${2:?output audit path required}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
LLD="$TOOLCHAIN_DIR/bin/ld.lld"
READELF="$TOOLCHAIN_DIR/bin/llvm-readelf"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
printf 'int propeller_probe(int x) { if (x > 7) return x * 3; return x + 9; }\n' > "$TMP/probe.c"
{
  echo "audit=propeller-metadata-stage"
  echo "clang_version=$("$CLANG" --version | head -n 1)"
  echo "target=aarch64-linux-gnu"
  if "$CLANG" --target=aarch64-linux-gnu -O2 -fbasic-block-address-map -c "$TMP/probe.c" -o "$TMP/probe.o" 2>"$TMP/clang.err"; then
    echo "basic_block_address_map_compile=PASS"
  else
    echo "basic_block_address_map_compile=FAIL"
    cat "$TMP/clang.err"
    exit 1
  fi
  if "$READELF" -S "$TMP/probe.o" | grep -q '\.llvm_bb_addr_map'; then
    echo "metadata_section=PASS"
  else
    echo "metadata_section=FAIL"
    "$READELF" -S "$TMP/probe.o"
    exit 1
  fi
  if "$LLD" --help 2>&1 | grep -q -- '--lto-basic-block-address-map'; then
    echo "lld_thinlto_metadata_option=PASS"
  else
    echo "lld_thinlto_metadata_option=FAIL"
    exit 1
  fi
  echo "kernel_build_mode=metadata_collection_only"
  echo "propeller_profile=NOT_PROVIDED"
  echo "optimized_profile_relink=NOT_ENABLED"
  echo "arm_spe_runtime_profile=NOT_AVAILABLE_ON_TARGET"
  echo "runtime_impact=metadata only; no profile-guided code layout change"
  echo "result=PASS"
} > "$OUT"
cat "$OUT"
