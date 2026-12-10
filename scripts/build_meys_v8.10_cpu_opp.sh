#!/usr/bin/env bash
set -Eeuo pipefail
WORKSPACE="${GITHUB_WORKSPACE:-$PWD}"
TMP_BUILD="$(mktemp "${RUNNER_TEMP:-/tmp}/build-meys-v8.10.XXXXXX.sh")"
trap 'rm -f "$TMP_BUILD"' EXIT
cp "$WORKSPACE/scripts/build_kernel.sh" "$TMP_BUILD"
python3 - "$TMP_BUILD" "$WORKSPACE" <<'PY'
from pathlib import Path
import sys
path = Path(sys.argv[1])
workspace = sys.argv[2]
text = path.read_text()
text = text.replace("MEYS V8.9", "MEYS V8.10")
anchor = 'git clone --depth=1 --branch "$SOURCE_REF" "$SOURCE_URL" "$SRC_DIR"\n'
if text.count(anchor) != 1:
    raise SystemExit("could not locate the unique upstream source checkout point")
inject = anchor + '''if [[ "$BUILD_LABEL" == "MEYS V8.10" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_cpu_opp_2100.py"
  python3 "$WORKSPACE/scripts/apply_cpu_opp_2100.py" "$SRC_DIR" "$ARTIFACT_DIR/cpu-opp-2100-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/cpu-opp-2100-audit.txt"
fi
'''
path.write_text(text.replace(anchor, inject, 1))
PY
bash "$TMP_BUILD" "$@"
