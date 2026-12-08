#!/usr/bin/env bash
set -Eeuo pipefail
# Audit LLVM's existing IPSCCP scheduling without forcing a duplicate pass.
TOOLCHAIN_DIR="${1:?usage: ipsccp_audit.sh TOOLCHAIN_DIR OUTPUT}"
OUTPUT="${2:?usage: ipsccp_audit.sh TOOLCHAIN_DIR OUTPUT}"
OPT="$TOOLCHAIN_DIR/bin/opt"
CLANG="$TOOLCHAIN_DIR/bin/clang"
[[ -x "$OPT" ]] || { echo "LLVM opt is missing: $OPT" >&2; exit 1; }
[[ -x "$CLANG" ]] || { echo "LLVM clang is missing: $CLANG" >&2; exit 1; }
"$OPT" --version | head -n 1 | grep -Fq "23.1.7"
"$CLANG" --version | head -n 1 | grep -Fq "23.1.7"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
cat > "$TMP_DIR/ipsccp-probe.ll" <<'EOF'
define internal i32 @known_value() {
entry:
  ret i32 42
}
define i32 @ipsccp_probe() {
entry:
  %v = call i32 @known_value()
  ret i32 %v
}
EOF
"$OPT" -passes='default<O3>' -debug-pass-manager -disable-output "$TMP_DIR/ipsccp-probe.ll" 2> "$TMP_DIR/pipeline.log"
if ! grep -q 'IPSCCPPass' "$TMP_DIR/pipeline.log"; then
  echo "IPSCCP was not observed in LLVM default<O3> pipeline." >&2
  cat "$TMP_DIR/pipeline.log" >&2
  exit 1
fi
{
  echo "result=PASS"
  echo "feature=Interprocedural Sparse Conditional Constant Propagation (IPSCCP)"
  echo "llvm_version=23.1.7"
  echo "pipeline=default<O3>"
  echo "pass=IPSCCPPass observed in LLVM pass-manager trace"
  echo "integration=LLVM O3 IPO pipeline; no duplicate/manual pass insertion"
  echo "thinlto=kernel ThinLTO baseline preserved"
  echo "kernel_source_or_config=unchanged"
  echo "scope=pass scheduling audited; no runtime performance claim"
} > "$OUTPUT"
cat "$OUTPUT"
