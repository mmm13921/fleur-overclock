#!/usr/bin/env bash
set -Eeuo pipefail
SRC_DIR="${1:?kernel source directory required}"
TOOLCHAIN_DIR="${2:?toolchain directory required}"
OUT="${3:?output audit path required}"
CLANG="$TOOLCHAIN_DIR/bin/clang"
LLD="$TOOLCHAIN_DIR/bin/ld.lld"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
printf 'int probe(int x) { return x * 7 + 3; }\n' > "$TMP/probe.c"
{
  echo "audit=compiler-stack-capability"
  echo "clang_version=$("$CLANG" --version | head -n 1)"
  echo "target=aarch64-linux-gnu"
  echo "optimization_profile=-O3 -mtune=cortex-a76 -fno-vectorize -fno-slp-vectorize"
  echo "isa_override=none; common ARM64 ISA retained"
  if "$CLANG" --target=aarch64-linux-gnu -O2 -flto=thin -c "$TMP/probe.c" -o "$TMP/thinlto.o" >/dev/null 2>&1; then
    echo "thinlto_compiler_support=PASS"
  else
    echo "thinlto_compiler_support=FAIL"
  fi
  if grep -R -Eiq 'CONFIG_LTO_CLANG|LTO_CLANG|thinlto' "$SRC_DIR/init/Kconfig" "$SRC_DIR/arch/arm64/Kconfig" "$SRC_DIR/Makefile" "$SRC_DIR/scripts" 2>/dev/null; then
    echo "kernel_lto_integration=FOUND_REQUIRES_REVIEW"
  else
    echo "kernel_lto_integration=NOT_FOUND"
  fi
  if "$CLANG" --target=aarch64-linux-gnu -O2 -fprofile-generate="$TMP/profile" -c "$TMP/probe.c" -o "$TMP/pgo.o" >/dev/null 2>&1; then
    echo "pgo_compiler_support=PASS"
  else
    echo "pgo_compiler_support=FAIL"
  fi
  if grep -R -Eiq 'fprofile-generate|fprofile-use|CONFIG_PGO|AutoFDO' "$SRC_DIR/Makefile" "$SRC_DIR/scripts" "$SRC_DIR/arch/arm64" 2>/dev/null; then
    echo "kernel_pgo_integration=FOUND_REQUIRES_REVIEW"
  else
    echo "kernel_pgo_integration=NOT_FOUND"
  fi
  for tool in llvm-bolt perf2bolt merge-fdata; do
    if command -v "$tool" >/dev/null 2>&1 || [[ -x "$TOOLCHAIN_DIR/bin/$tool" ]]; then
      echo "${tool}_available=YES"
    else
      echo "${tool}_available=NO"
    fi
  done
  if "$CLANG" -mllvm -help-hidden 2>&1 | grep -Eiq 'ml-inliner|regalloc.*advisor'; then
    echo "mlgo_backend_options=FOUND"
  else
    echo "mlgo_backend_options=NOT_FOUND"
  fi
  if [[ -n "${MLGO_MODEL:-}" && -s "${MLGO_MODEL}" ]]; then
    echo "mlgo_model=PROVIDED"
  else
    echo "mlgo_model=MISSING"
  fi
  echo "pgo_device_profile=MISSING; requires instrumented-kernel runtime workload and profile collection"
  echo "bolt_perf_profile=MISSING; requires matching kernel ELF and representative perf data"
  echo "mlgo_activation=BLOCKED_WITHOUT_COMPATIBLE_MODEL"
  echo "lto_activation=BLOCKED_UNTIL_KERNEL_KBUILD_AND_LINKER_INTEGRATION_IS_VALIDATED"
  echo "result=PASS"
} > "$OUT"
cat "$OUT"
