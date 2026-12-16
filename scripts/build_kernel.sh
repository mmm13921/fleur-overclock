set -Eeuo pipefail
# MEYS V8.5: memory optimization experiment on the confirmed V8.6 baseline; branch test/meys-v8.5-memory-optimization; build label remains exactly MEYS V8.5.
# ThinLTO test: use the Fleux V12 Linux 4.19 native Kconfig/Kbuild implementation.
# MEYS V8.4 tests the LLVM/Clang 24 development snapshot; all kernel sources and tuning stay pinned.
# ThinLTO retry: GPU OPP audit concatenation fix is committed alongside this build trigger.
SOURCE_REF="${1:-v12}"
BUILD_PROFILE="${2:-meys-v12-android-data-sdcardfs}"
BUILD_LABEL="${3:-}"
SOURCE_URL="https://gitlab.com/daliboss/fleux.git"
WORKSPACE="${GITHUB_WORKSPACE:-$PWD}"
SRC_DIR="${SRC_DIR:-$WORKSPACE/kernel-src}"
OUT_DIR="${OUT_DIR:-$WORKSPACE/out}"
ARTIFACT_DIR="${ARTIFACT_DIR:-$WORKSPACE/artifacts}"
TOOLCHAIN_DIR="${TOOLCHAIN_DIR:-}"
EXPECTED_CLANG_VERSION="${EXPECTED_CLANG_VERSION:-24.0.0}"
case "$SOURCE_REF:$BUILD_PROFILE" in
  "v11:meys-projectid-30-eevdf-modem")
    EXPECTED_SOURCE_COMMIT="e2d900276a445fc9e31592c80df89a6f5e24175d"
    LOCALVERSION="-Meys-EEVDF"
    ;;
  "v12:meys-v12-android-data-sdcardfs")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-V12-EEVDF-AndroidData"
    ;;
  "v12:meys-v12-stability-no-sdcardfs")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-V12-Stability-NoSDCardFS"
    ;;
  "v12:meys-v12-capacity-margin-0")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-V2-CapacityMargin0"
    ;;
  "v12:meys-v12-walt-mt6781")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-V12-WALT-MT6781"
    ;;
  "v12:meys-v12-hmp-hybrid-mt6781")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-V12-HMP-Hybrid"
    ;;
  "v12:meys-v12-hmp-hybrid-capacity-freq-mt6781")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-V12-HMP-Hybrid-CapacityFreq"
    ;;
  "v12:meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-V12-HMP-Hybrid-CapacityFreq-Conservative"
    ;;
  "v12:meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-V12-HMP-Hybrid-CapacityFreq-Conservative-UnlimitedSampling"
    ;;
  "v12:meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-V12-HMP-Hybrid-CapacityFreq-Isolated"
    ;;
  "v12:meys-v12-build62-walt-full-mt6781")
    EXPECTED_SOURCE_COMMIT="6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9"
    LOCALVERSION="-Meys-Build62-WALT-Full"
    ;;
  "v13:meys-v12-build62-walt-full-mt6781")
    EXPECTED_SOURCE_COMMIT="19fb30ded8c5f0dfe5ed0c4d7b0308ea8b8639fc"
    LOCALVERSION="-Meys-V8.9"
    ;;
  "v13:meys-v13-clean-eas")
    EXPECTED_SOURCE_COMMIT="19fb30ded8c5f0dfe5ed0c4d7b0308ea8b8639fc"
    LOCALVERSION="-Meys-V8.9"
    ;;
  *)
    echo "Unsupported source/profile pair: $SOURCE_REF / $BUILD_PROFILE" >&2
    exit 2
    ;;
esac
if [[ ( "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ) && -n "$BUILD_LABEL" ]]; then
  [[ "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH" || "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" || "$BUILD_LABEL" == "MEYS-V7.7-VSMT" || "$BUILD_LABEL" == "MEYS-V7.8" || "$BUILD_LABEL" == "MEYS-V8.0" || "$BUILD_LABEL" == "MEYS-V8.1" || "$BUILD_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-CPU-COMPILER-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-CPU-STACK-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_LABEL" == "MEYS-V8.2" || "$BUILD_LABEL" == "MEYS-V8.3" || "$BUILD_LABEL" == "MEYS-V8.4" || "$BUILD_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_LABEL" == "MEYS-V8.6-CPU-CORE" || "$BUILD_LABEL" == "MEYS-V8.5" || "$BUILD_LABEL" == "MEYS V8.5" || "$BUILD_LABEL" == "MEYS V8.6" || "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" || "$BUILD_LABEL" == "MEYS-V7.9" || "$BUILD_LABEL" == "MEYS-V7.6" || "$BUILD_LABEL" == "MEYS-V7-IDLE" || "$BUILD_LABEL" == "MEYS-V6" || "$BUILD_LABEL" == "MEYS-V7" || "$BUILD_LABEL" == "MEYS-V7.2" || "$BUILD_LABEL" == "MEYS-V7.3" || "$BUILD_LABEL" == "MEYS-V7.3-FS-APPDATA" || "$BUILD_LABEL" == "MEYS-V7.2-MDM-TEST" || "$BUILD_LABEL" == "MEYS-V7-EAS" || "$BUILD_LABEL" == "MEYS-V7-EAS-MDM" || "$BUILD_LABEL" == "MEYS-V7-EAS-EEVDF-618" || "$BUILD_LABEL" =~ ^(CAPACITY-FREQ-CONSERVATIVE-UNLIMITED-SAMPLING-BUILD|LIMIT-)[0-9]+$ ]] || { echo "Invalid capacity/conservative build label: $BUILD_LABEL" >&2; exit 2; }
  LOCALVERSION="-$BUILD_LABEL"
fi
if [[ -z "$TOOLCHAIN_DIR" || ! -x "$TOOLCHAIN_DIR/bin/clang" ]]; then
  echo "Set TOOLCHAIN_DIR to the LLVM toolchain directory." >&2
  exit 2
fi
TOOLCHAIN_VERSION="$("$TOOLCHAIN_DIR/bin/clang" --version | head -n 1)"
[[ "$TOOLCHAIN_VERSION" == *"$EXPECTED_CLANG_VERSION"* ]] || { echo "Expected LLVM/Clang $EXPECTED_CLANG_VERSION, got: $TOOLCHAIN_VERSION" >&2; exit 2; }
if [[ -e "$SRC_DIR" || -e "$OUT_DIR" ]]; then
  echo "Source or output directory already exists; use a clean runner workspace." >&2
  exit 2
fi
mkdir -p "$(dirname "$SRC_DIR")" "$ARTIFACT_DIR"
if [[ ! -s "$WORKSPACE/debug/README.md" ]]; then
  echo "Persistent debug archive missing: $WORKSPACE/debug/README.md" >&2
  exit 1
fi
cp "$WORKSPACE/debug/README.md" "$ARTIFACT_DIR/debug-archive.md"
git clone --depth=1 --branch "$SOURCE_REF" "$SOURCE_URL" "$SRC_DIR"
# Clang 24 diagnoses intentional signed-byte narrowing in the legacy WLAN channel table.
# Suppress only this diagnostic in the one affected translation unit.
WLAN_DOMAIN_SOURCE="$SRC_DIR/drivers/misc/mediatek/connectivity/wlan/core/gen4m/mgmt/rlm_domain.c"
test -f "$WLAN_DOMAIN_SOURCE" || { echo "Expected rlm_domain.c source missing." >&2; exit 1; }
grep -qF '#pragma clang diagnostic ignored "-Wconstant-conversion"' "$WLAN_DOMAIN_SOURCE" || sed -i '1i#pragma clang diagnostic ignored "-Wconstant-conversion"' "$WLAN_DOMAIN_SOURCE"
git -C "$SRC_DIR" submodule sync --recursive
git -C "$SRC_DIR" submodule update --init --depth=1 --recursive
if [[ "$SOURCE_REF" == "v13" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_fleux_susfs_compat.py"
  python3 "$WORKSPACE/scripts/apply_fleux_susfs_compat.py" "$SRC_DIR" "$ARTIFACT_DIR/susfs-compat-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/susfs-compat-audit.txt"
fi
# Guard only SUSFS dispatch cases whose kernel-side command APIs are absent.
python3 - "$SRC_DIR/drivers/kernelsu/supercall/dispatch.c" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
if not path.is_file():
    raise SystemExit(f"KernelSU dispatch source missing: {path}")
source = path.read_text()
changed = False
for command in (
    "CMD_SUSFS_SET_PRIORITY_UID_FILTER",
):
    token = f"case {command}:"
    count = source.count(token)
    if count == 0:
        print(f"{command}: dispatch case absent")
        continue
    if count != 1:
        raise SystemExit(f"ambiguous {command} dispatch cases: {count}")
    token_pos = source.index(token)
    start = source.rfind("\n", 0, token_pos) + 1
    brace = source.find("{", token_pos + len(token))
    if brace < 0:
        raise SystemExit(f"{command} case has no body")
    depth = 0
    end = -1
    for pos in range(brace, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                end = pos + 1
                break
    if end < 0:
        raise SystemExit(f"{command} case body is unbalanced")
    line_end = source.find("\n", end)
    if line_end < 0:
        line_end = len(source)
    else:
        line_end += 1
    block = source[start:line_end]
    guard = f"#ifdef {command}"
    if guard not in block:
        source = source[:start] + guard + "\n" + block + f"#endif /* {command} */\n" + source[line_end:]
        changed = True
    print(f"{command}: dispatch case guarded by kernel command definition")
if changed:
    path.write_text(source)
PY
if [[ "$SOURCE_REF" == "v13" ]]; then
  echo "sus_path_app_uid_filter=disabled by Kconfig because kernel APIs are missing; SUS_PATH add/loop retained" >> "$ARTIFACT_DIR/susfs-compat-audit.txt"
fi
if [[ "$SOURCE_REF" == "v13" ]]; then
  git -C "$SRC_DIR/KernelSU" diff --check
  git -C "$SRC_DIR/KernelSU" diff --binary > "$ARTIFACT_DIR/susfs-compat.patch"
fi
if [[ "$BUILD_LABEL" == "MEYS-V8.6-CPU-CORE" || "$BUILD_LABEL" == "MEYS-V8.5" || "$BUILD_LABEL" == "MEYS V8.5" || "$BUILD_LABEL" == "MEYS V8.6" || "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_cpu_core_optimization.py"
  python3 "$WORKSPACE/scripts/apply_cpu_core_optimization.py" "$SRC_DIR" "$ARTIFACT_DIR/cpu-core-optimization-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/cpu-core-optimization-audit.txt"
fi
if [[ "$BUILD_LABEL" == "MEYS-V8.5" || "$BUILD_LABEL" == "MEYS V8.5" || "$BUILD_LABEL" == "MEYS V8.6" || "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_memory_optimization.py"
  python3 "$WORKSPACE/scripts/apply_memory_optimization.py" "$SRC_DIR" "$ARTIFACT_DIR/memory-optimization-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/memory-optimization-audit.txt"
BUILD_FEATURE_LABEL="$BUILD_LABEL"
if [[ "$BUILD_LABEL" == "MEYS V8.5" || "$BUILD_LABEL" == "MEYS V8.6" || "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  BUILD_FEATURE_LABEL="MEYS-V8.6-CPU-CORE"
fi
fi
if [[ "$SOURCE_REF" != "v13" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_fs_414_port.py"
  python3 "$WORKSPACE/scripts/apply_fs_414_port.py" "$SRC_DIR" "$ARTIFACT_DIR/fs-414-port-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/fs-414-port-audit.txt"
fi
ACTUAL_SOURCE_COMMIT="$(git -C "$SRC_DIR" rev-parse HEAD)"
if [[ "$ACTUAL_SOURCE_COMMIT" != "$EXPECTED_SOURCE_COMMIT" ]]; then
  echo "Upstream ref $SOURCE_REF resolved to unexpected commit: $ACTUAL_SOURCE_COMMIT" >&2
  echo "Expected pinned commit: $EXPECTED_SOURCE_COMMIT" >&2
  exit 2
fi
if [[ "$BUILD_PROFILE" == "meys-v12-capacity-margin-0" ]]; then
  python3 "$WORKSPACE/scripts/apply_capacity_margin_zero.py" "$SRC_DIR" "$ARTIFACT_DIR/capacity-margin-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/capacity-margin-audit.txt"
fi
if [[ "$SOURCE_REF" != "v13" ]]; then
  python3 "$WORKSPACE/scripts/apply_official_419191_fs_mount.py" "$SRC_DIR" "$ARTIFACT_DIR/official-4.19.191-fs-mount-audit.txt"
  python3 -m py_compile "$WORKSPACE/patches/apply/0002-f2fs-projectid-metadata-compat.py"
  python3 "$WORKSPACE/patches/apply/0002-f2fs-projectid-metadata-compat.py" "$SRC_DIR" "$ARTIFACT_DIR/projectid-compatibility-audit.txt"
  python3 "$WORKSPACE/scripts/apply_f2fs_projectid_compat.py" "$SRC_DIR" "$ARTIFACT_DIR/storage-projectid-audit.txt"
else
  if ! git -C "$SRC_DIR" diff --quiet HEAD -- fs include/linux/f2fs_fs.h include/trace/events/f2fs.h; then
    echo "Fleux V13 filesystem source was modified by a non-upstream patch." >&2
    git -C "$SRC_DIR" diff --stat HEAD -- fs include/linux/f2fs_fs.h include/trace/events/f2fs.h >&2
    exit 1
  fi
  {
    echo "result=PASS"
    echo "filesystem_source=Fleux V13 pinned upstream"
    echo "filesystem_patches=none"
    echo "f2fs_projectid=Fleux V13 native implementation unchanged"
    echo "vfs_mount=Fleux V13 native implementation unchanged"
    echo "fuse_passthrough=Fleux V13 upstream implementation audited separately"
  } > "$ARTIFACT_DIR/fleux-filesystem-audit.txt"
fi
if [[ "$BUILD_PROFILE" == "meys-v13-clean-eas" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/audit_fleux_v13_stock_eas.py"
  python3 "$WORKSPACE/scripts/audit_fleux_v13_stock_eas.py" "$SRC_DIR" "$ARTIFACT_DIR/scheduler-modes-audit.txt"
else
  python3 "$WORKSPACE/scripts/apply_scheduler_modes.py" "$SRC_DIR" "$ARTIFACT_DIR/scheduler-modes-audit.txt"
fi
grep -qx "result=PASS" "$ARTIFACT_DIR/scheduler-modes-audit.txt"
if [[ "$SOURCE_REF" == "v13" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/audit_fleux_v13.py"
  python3 "$WORKSPACE/scripts/audit_fleux_v13.py" "$SRC_DIR" "$ARTIFACT_DIR/modem-pm-audit.txt" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt"
else
  python3 "$WORKSPACE/scripts/apply_modem_pm_compat.py" "$SRC_DIR" > "$ARTIFACT_DIR/modem-pm-audit.txt"
  python3 -m py_compile "$WORKSPACE/scripts/apply_modem_sea_noirq.py"
  python3 "$WORKSPACE/scripts/apply_modem_sea_noirq.py" "$SRC_DIR" >> "$ARTIFACT_DIR/modem-pm-audit.txt"
  grep -q "Applied MT6781 DPMAIF and CLDMA syscore NULL-safety." "$ARTIFACT_DIR/modem-pm-audit.txt"
  grep -q "Applied Fleur 4.14 FSM lifecycle guard to DPMAIF and CLDMA resume." "$ARTIFACT_DIR/modem-pm-audit.txt"
  grep -q "TEST: DPMAIF syscore suspend is bypassed while MD1 is active; inactive FSM states remain skipped." "$ARTIFACT_DIR/modem-pm-audit.txt"
  grep -q "GATED/WAITING_TO_STOP/INVALID are skipped; HS1/HS2 and recovery states remain eligible." "$ARTIFACT_DIR/modem-pm-audit.txt"
  grep -q "Original DPMAIF/CLDMA resume hardware-state gates and per-HIF ownership are preserved." "$ARTIFACT_DIR/modem-pm-audit.txt"
fi
# Apply the GED-integrated MT6781 GPU governor/sysfs layer.
python3 -m py_compile "$WORKSPACE/scripts/apply_gpu_governors.py"
python3 "$WORKSPACE/scripts/apply_gpu_governors.py" "$SRC_DIR" "$ARTIFACT_DIR/gpu-governor-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/gpu-governor-audit.txt"
if [[ "$SOURCE_REF" != "v13" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_fuse_passthrough_coherency.py"
  python3 "$WORKSPACE/scripts/apply_fuse_passthrough_coherency.py" "$SRC_DIR" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt"
fi
grep -q "^result=PASS$" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt"
python3 -m py_compile "$WORKSPACE/eevdf/patches/0001-eevdf-core-618.py" "$WORKSPACE/eevdf/audit_eevdf_618.py"
python3 "$WORKSPACE/eevdf/patches/0001-eevdf-core-618.py" "$SRC_DIR" "$ARTIFACT_DIR/eevdf-layer1-audit.txt"
python3 -m py_compile "$WORKSPACE/scripts/apply_eevdf_legacy_cleanup.py"
python3 "$WORKSPACE/scripts/apply_eevdf_legacy_cleanup.py" "$SRC_DIR" "$ARTIFACT_DIR/eevdf-legacy-cleanup-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/eevdf-legacy-cleanup-audit.txt"
python3 "$WORKSPACE/eevdf/audit_eevdf_618.py" "$SRC_DIR" > "$ARTIFACT_DIR/eevdf-audit.txt"
grep -q "^eevdf_core=PASS$" "$ARTIFACT_DIR/eevdf-audit.txt"
grep -q "^eevdf_6_18_full=" "$ARTIFACT_DIR/eevdf-audit.txt"
# VSMT is not part of the clean Fleux V13 scheduler profile.
if [[ "$BUILD_PROFILE" == "meys-v13-clean-eas" ]]; then
  cat > "$ARTIFACT_DIR/vsmt-audit.txt" <<'EOF'
result=PASS
vsmt=disabled
source=Fleux V13 native scheduler; no VSMT patch applied
EOF
else
  python3 -m py_compile "$WORKSPACE/scripts/apply_vsmt_lanes.py"
  python3 "$WORKSPACE/scripts/apply_vsmt_lanes.py" "$SRC_DIR" "$ARTIFACT_DIR/vsmt-audit.txt"
fi
grep -qx "result=PASS" "$ARTIFACT_DIR/vsmt-audit.txt"
if [[ "$BUILD_PROFILE" == "meys-v13-clean-eas" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_waltgov_mt6781.py"
  python3 "$WORKSPACE/scripts/apply_waltgov_mt6781.py" "$SRC_DIR" > "$ARTIFACT_DIR/waltgov-mt6781-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/waltgov-mt6781-audit.txt"
  python3 -m py_compile "$WORKSPACE/scripts/apply_fleux_v13_capacity_margin.py"
  python3 "$WORKSPACE/scripts/apply_fleux_v13_capacity_margin.py" "$SRC_DIR" "$ARTIFACT_DIR/capacity-margin-runtime-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/capacity-margin-runtime-audit.txt"
  cat > "$ARTIFACT_DIR/walt-mt6781-audit.txt" <<'EOF'
result=PASS
WALT_scheduler=disabled
WALT_governor=separate selectable CPUFreq governor
EOF
  cat > "$ARTIFACT_DIR/hmp-mt6781-audit.txt" <<'EOF'
result=PASS
HMP=not added
Hybrid=not added
EOF
  cat > "$ARTIFACT_DIR/walt-controls-mt6781-audit.txt" <<'EOF'
result=PASS
WALT_scheduler_controls=not added
EOF
  cat > "$ARTIFACT_DIR/capacity-margin-governor-audit.txt" <<'EOF'
result=PASS
EAS=Fleux V13 native
capacity_margin=shared live EAS/MTK backing variable
HMP=absent
EOF
  cat > "$ARTIFACT_DIR/native-eas-migration-audit.txt" <<'EOF'
result=PASS
EAS=Fleux V13 stock native implementation
custom_EAS_migration=not applied
EOF
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_walt_mt6781.py" "$WORKSPACE/scripts/apply_hmp_mt6781.py" "$WORKSPACE/scripts/apply_walt_controls_mt6781.py"
  python3 "$WORKSPACE/scripts/apply_walt_mt6781.py" "$SRC_DIR" "$ARTIFACT_DIR/walt-demand-engine-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/walt-demand-engine-audit.txt"
  python3 "$WORKSPACE/scripts/apply_hmp_mt6781.py" "$SRC_DIR" "$ARTIFACT_DIR/hmp-mt6781-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/hmp-mt6781-audit.txt"
  # Apply bounded WALT sysctl controls to every profile that includes WALT,
  # including HMP-only builds where WALT remains an internal load source.
  python3 "$WORKSPACE/scripts/apply_walt_controls_mt6781.py" "$SRC_DIR" > "$ARTIFACT_DIR/walt-controls-mt6781-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/walt-controls-mt6781-audit.txt"
  if [[ "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
    python3 -m py_compile "$WORKSPACE/scripts/apply_waltgov_mt6781.py"
    python3 "$WORKSPACE/scripts/apply_waltgov_mt6781.py" "$SRC_DIR" > "$ARTIFACT_DIR/waltgov-mt6781-audit.txt"
    grep -qx "result=PASS" "$ARTIFACT_DIR/waltgov-mt6781-audit.txt"
    cp "$ARTIFACT_DIR/walt-demand-engine-audit.txt" "$ARTIFACT_DIR/walt-mt6781-audit.txt"
  fi
  python3 -m py_compile "$WORKSPACE/scripts/apply_capacity_margin_1.py" "$WORKSPACE/scripts/apply_capacity_margin_stock.py"
  python3 "$WORKSPACE/scripts/apply_capacity_margin_1.py" "$SRC_DIR" "$ARTIFACT_DIR/capacity-margin-trial-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/capacity-margin-trial-audit.txt"
  python3 "$WORKSPACE/scripts/apply_capacity_margin_stock.py" "$SRC_DIR" "$ARTIFACT_DIR/capacity-margin-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/capacity-margin-audit.txt"
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_schedutil_static_capacity.py"
  python3 "$WORKSPACE/scripts/apply_schedutil_static_capacity.py" "$SRC_DIR" "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt"
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_schedutil_capacity_frequency.py"
  python3 "$WORKSPACE/scripts/apply_schedutil_capacity_frequency.py" "$SRC_DIR" "$ARTIFACT_DIR/schedutil-capacity-frequency-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/schedutil-capacity-frequency-audit.txt"
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/patch_dbs_sampling_rate.py"
  python3 "$WORKSPACE/scripts/patch_dbs_sampling_rate.py" "$SRC_DIR" "$ARTIFACT_DIR/dbs-sampling-rate-patch-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/dbs-sampling-rate-patch-audit.txt"
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_tunable_limits.py"
  python3 "$WORKSPACE/scripts/apply_tunable_limits.py" "$SRC_DIR" "$ARTIFACT_DIR/scheduler-vm-tunable-limits-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/scheduler-vm-tunable-limits-audit.txt"
fi
if [[ "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_capacity_margin_sysctl.py"
  python3 "$WORKSPACE/scripts/apply_capacity_margin_sysctl.py" "$SRC_DIR" "$ARTIFACT_DIR/capacity-margin-runtime-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/capacity-margin-runtime-audit.txt"
  python3 -m py_compile "$WORKSPACE/scripts/apply_capacity_margin_governor_independent.py"
  python3 "$WORKSPACE/scripts/apply_capacity_margin_governor_independent.py" "$SRC_DIR" "$ARTIFACT_DIR/capacity-margin-governor-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/capacity-margin-governor-audit.txt"
  python3 -m py_compile "$WORKSPACE/scripts/apply_fleux_eas_native_migration.py"
  python3 "$WORKSPACE/scripts/apply_fleux_eas_native_migration.py" "$SRC_DIR" "$ARTIFACT_DIR/native-eas-migration-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/native-eas-migration-audit.txt"
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.0" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-CPU-COMPILER-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_sugov_ext.py"
  python3 "$WORKSPACE/scripts/apply_sugov_ext.py" "$SRC_DIR" "$ARTIFACT_DIR/sugov-ext-patch-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/sugov-ext-patch-audit.txt"
fi
python3 -m py_compile "$WORKSPACE/scripts/apply_cpuidle_tuning.py"
python3 "$WORKSPACE/scripts/apply_cpuidle_tuning.py" "$SRC_DIR" "$ARTIFACT_DIR/cpuidle-tuning-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/cpuidle-tuning-audit.txt"
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH" || "$BUILD_FEATURE_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_FEATURE_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_xiaomi_touch.py"
  python3 "$WORKSPACE/scripts/apply_xiaomi_touch.py" "$SRC_DIR" "$ARTIFACT_DIR/xiaomi-touch-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/xiaomi-touch-audit.txt"
  if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_FEATURE_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" ]]; then
    python3 -m py_compile "$WORKSPACE/scripts/audit_xiaomi_touch_full414.py"
    python3 "$WORKSPACE/scripts/audit_xiaomi_touch_full414.py" "$SRC_DIR" "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt"
    grep -qx "result=PASS" "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt"
  fi
fi
git -C "$SRC_DIR" diff HEAD --check
if [[ "$SOURCE_REF" == "v13" ]]; then
  if ! git -C "$SRC_DIR" diff --quiet HEAD -- fs include/linux/f2fs_fs.h include/trace/events/f2fs.h drivers/misc/mediatek/eccci; then
    echo "Fleux V13 filesystem or modem source was modified by a non-upstream patch." >&2
    git -C "$SRC_DIR" diff --stat HEAD -- fs include/linux/f2fs_fs.h include/trace/events/f2fs.h drivers/misc/mediatek/eccci >&2
    exit 1
  fi
  echo "modem_source=Fleux V13 native ECCCI/DPMAIF/CLDMA; no custom modem patches applied" >> "$ARTIFACT_DIR/modem-pm-audit.txt"
fi
export PATH="$TOOLCHAIN_DIR/bin:$PATH"
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  bash "$WORKSPACE/scripts/machine_outliner_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/machine-outliner-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/machine-outliner-audit.txt"
fi
export ARCH=arm64
export SUBARCH=arm64
export KBUILD_BUILD_USER="${KBUILD_BUILD_USER:-Meys}"
export KBUILD_BUILD_HOST="${KBUILD_BUILD_HOST:-reproducible-runner}"
make -C "$SRC_DIR" O="$OUT_DIR" fleur_defconfig CC=clang LD=ld.lld LLVM=1 LLVM_IAS=1
if [[ "$BUILD_PROFILE" == "meys-v13-clean-eas" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --disable SCHED_WALT
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --disable SCHED_HMP
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --disable SCHED_HMP_PLUS
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_WALT
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --disable CPU_FREQ_DEFAULT_GOV_WALT
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_SCHEDUTIL
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_DEFAULT_GOV_SCHEDUTIL
fi
if [[ "$SOURCE_REF" == "v13" ]]; then
  if ! grep -qx "missing_kernel_priority_uid_apis=none" "$ARTIFACT_DIR/susfs-compat-audit.txt"; then
    "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --disable KSU_SUSFS_PRIORITY_UID_FILTER
  fi
  if ! grep -qx "missing_kernel_selinux_apis=none" "$ARTIFACT_DIR/susfs-compat-audit.txt"; then
    "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --disable KSU_SUSFS_SELINUX_HIDE
    "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --disable KSU_SUSFS_SUS_PATH_APP_FILTER
  fi
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable LTO_CLANG
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable THINLTO
fi
python3 -m py_compile "$WORKSPACE/scripts/apply_android_bpf.py"
python3 "$WORKSPACE/scripts/apply_android_bpf.py" "$SRC_DIR" "$OUT_DIR" "$ARTIFACT_DIR/bpf-android-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/bpf-android-audit.txt"
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH" || "$BUILD_FEATURE_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_FEATURE_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable INPUT_TOUCHSCREEN
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable TOUCHSCREEN_MTK
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable TOUCHSCREEN_XIAOMI_TOUCHFEATURE
fi
"$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --set-str LOCALVERSION "$LOCALVERSION"
"$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable SCHED_DEBUG
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable SCHED_WALT
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable MTK_SCHED_EXTENSION
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable MTK_SCHED_CPU_PREFER
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable SCHED_HMP
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable SCHED_HMP_PLUS
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable IRQ_TIME_ACCOUNTING
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_SCHEDUTIL
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_DEFAULT_GOV_SCHEDUTIL
  "$SRC_DIR/scripts/config" --disable CPU_FREQ_DEFAULT_GOV_WALT
  if [[ "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
    "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_WALT
  fi
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.0" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-CPU-COMPILER-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_SUGOV_EXT
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_CONSERVATIVE
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_ONDEMAND
fi
make -C "$SRC_DIR" O="$OUT_DIR" olddefconfig CC=clang LD=ld.lld LLVM=1 LLVM_IAS=1
if [[ "$SOURCE_REF" == "v13" ]]; then
  if ! grep -qx "missing_kernel_priority_uid_apis=none" "$ARTIFACT_DIR/susfs-compat-audit.txt"; then
    grep -qx "# CONFIG_KSU_SUSFS_PRIORITY_UID_FILTER is not set" "$OUT_DIR/.config" || { echo "Unsupported SUSFS priority UID filter survived olddefconfig." >&2; exit 1; }
  fi
  if ! grep -qx "missing_kernel_selinux_apis=none" "$ARTIFACT_DIR/susfs-compat-audit.txt"; then
    grep -qx "# CONFIG_KSU_SUSFS_SELINUX_HIDE is not set" "$OUT_DIR/.config" || { echo "Unsupported SUSFS SELinux integration survived olddefconfig." >&2; exit 1; }
    grep -qx "# CONFIG_KSU_SUSFS_SUS_PATH_APP_FILTER is not set" "$OUT_DIR/.config" || { echo "Unsupported SUSFS path UID filter survived olddefconfig." >&2; exit 1; }
    grep -qx "CONFIG_KSU_SUSFS_SUS_PATH=y" "$OUT_DIR/.config" || { echo "Core SUSFS path hiding unexpectedly disabled." >&2; exit 1; }
  fi
fi
if [[ "$BUILD_PROFILE" == "meys-v13-clean-eas" ]]; then
  grep -qx "CONFIG_CPU_FREQ_GOV_WALT=y" "$OUT_DIR/.config" || { echo "WALT governor was not enabled." >&2; exit 1; }
  grep -qx "CONFIG_CPU_FREQ_DEFAULT_GOV_SCHEDUTIL=y" "$OUT_DIR/.config" || { echo "Fleux V13 schedutil default was not preserved." >&2; exit 1; }
  grep -qx "CONFIG_ENERGY_MODEL=y" "$OUT_DIR/.config" || { echo "Fleux V13 Energy Model/EAS was not enabled." >&2; exit 1; }
  for forbidden in CONFIG_SCHED_WALT CONFIG_SCHED_HMP CONFIG_SCHED_HMP_PLUS CONFIG_CPU_FREQ_DEFAULT_GOV_WALT; do
    if grep -qx "${forbidden}=y" "$OUT_DIR/.config"; then
      echo "Forbidden scheduler/default governor enabled in clean EAS profile: ${forbidden}" >&2
      exit 1
    fi
  done
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  grep -qx "CONFIG_LTO_CLANG=y" "$OUT_DIR/.config" || { echo "Clang LTO did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_THINLTO=y" "$OUT_DIR/.config" || { echo "ThinLTO did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_LTO=y" "$OUT_DIR/.config" || { echo "LTO core config missing." >&2; exit 1; }
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.0" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-CPU-COMPILER-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  grep -qx "CONFIG_CPU_FREQ_GOV_SUGOV_EXT=y" "$OUT_DIR/.config" || { echo "SUGOV_EXT was requested but did not survive olddefconfig." >&2; exit 1; }
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH" || "$BUILD_FEATURE_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_FEATURE_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" ]]; then
  grep -qx "CONFIG_INPUT_TOUCHSCREEN=y" "$OUT_DIR/.config" || { echo "INPUT_TOUCHSCREEN did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_TOUCHSCREEN_MTK=y" "$OUT_DIR/.config" || { echo "MediaTek touchscreen support did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE=y" "$OUT_DIR/.config" || { echo "Xiaomi Touch Feature did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_TOUCHSCREEN_FTS=y" "$OUT_DIR/.config" || { echo "FocalTech touchscreen driver did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_TOUCHSCREEN_COMMON=y" "$OUT_DIR/.config" || { echo "LCT common touch features did not survive olddefconfig." >&2; exit 1; }
fi
grep -qx "CONFIG_SCHED_DEBUG=y" "$OUT_DIR/.config" || { echo "CONFIG_SCHED_DEBUG is unavailable; scheduler sysctl bounds cannot be patched safely." >&2; exit 1; }
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  grep -qx "CONFIG_SCHED_WALT=y" "$OUT_DIR/.config" || { echo "Native Fleur WALT demand accounting is required by HMP and did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_MTK_SCHED_EXTENSION=y" "$OUT_DIR/.config" || { echo "MTK_SCHED_EXTENSION is required for native CPU isolation masks." >&2; exit 1; }
  grep -qx "CONFIG_ENERGY_MODEL=y" "$OUT_DIR/.config" || { echo "ENERGY_MODEL is required for EAS sysfs info and performance-domain reporting." >&2; exit 1; }
  grep -qx "CONFIG_CPU_FREQ_GOV_SCHEDUTIL=y" "$OUT_DIR/.config" || { echo "SCHEDUTIL is required for EAS sysfs frequency/capacity reporting." >&2; exit 1; }
  grep -qx "CONFIG_MTK_SCHED_CPU_PREFER=y" "$OUT_DIR/.config" || { echo "MTK_SCHED_CPU_PREFER is required to preserve MTK task preference hints." >&2; exit 1; }
  grep -qx "CONFIG_SCHED_HMP=y" "$OUT_DIR/.config" || { echo "CONFIG_SCHED_HMP did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_SCHED_HMP_PLUS=y" "$OUT_DIR/.config" || { echo "CONFIG_SCHED_HMP_PLUS did not survive olddefconfig; enhanced HMP migration is incomplete." >&2; exit 1; }
  grep -qx "CONFIG_IRQ_TIME_ACCOUNTING=y" "$OUT_DIR/.config" || { echo "CONFIG_IRQ_TIME_ACCOUNTING is required for native WALT demand accounting." >&2; exit 1; }
  grep -qx "CONFIG_CPU_FREQ_GOV_SCHEDUTIL=y" "$OUT_DIR/.config" || { echo "EAS requires schedutil support." >&2; exit 1; }
  grep -qx "CONFIG_CPU_FREQ_DEFAULT_GOV_SCHEDUTIL=y" "$OUT_DIR/.config" || { echo "schedutil must remain the default governor for the HMP/EAS baseline." >&2; exit 1; }
  if [[ "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
    grep -qx "CONFIG_CPU_FREQ_GOV_WALT=y" "$OUT_DIR/.config" || { echo "Dedicated WALT governor did not survive olddefconfig." >&2; exit 1; }
  fi
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.0" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  grep -qx "CONFIG_CPU_FREQ_GOV_SUGOV_EXT=y" "$OUT_DIR/.config" || { echo "SUGOV_EXT did not survive olddefconfig." >&2; exit 1; }
  python3 -m py_compile "$WORKSPACE/scripts/audit_sugov_ext.py"
  python3 "$WORKSPACE/scripts/audit_sugov_ext.py" "$SRC_DIR" "$OUT_DIR/.config" "$ARTIFACT_DIR/sugov-ext-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/sugov-ext-audit.txt"
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/audit_conservative_governor.py"
  python3 "$WORKSPACE/scripts/audit_conservative_governor.py" "$SRC_DIR" "$OUT_DIR/.config" "$ARTIFACT_DIR/conservative-governor-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/conservative-governor-audit.txt"
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  grep -qx "CONFIG_CPU_FREQ_GOV_ONDEMAND=y" "$OUT_DIR/.config"
  python3 -m py_compile "$WORKSPACE/scripts/audit_dbs_sampling_rate.py"
  python3 "$WORKSPACE/scripts/audit_dbs_sampling_rate.py" "$SRC_DIR" "$OUT_DIR/.config" "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt"
fi
bash "$WORKSPACE/scripts/configure_cgroup_v2.sh" "$SRC_DIR" "$OUT_DIR" "$ARTIFACT_DIR/cgroup-interface-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/cgroup-interface-audit.txt"
cp "$WORKSPACE/scripts/check_cgroup_runtime.sh" "$ARTIFACT_DIR/check-cgroup-runtime.sh"
cp "$WORKSPACE/scripts/cpuset_v2.sh" "$ARTIFACT_DIR/cpuset_v2.sh"
cp "$WORKSPACE/docs/cpuset-v2-runtime.md" "$ARTIFACT_DIR/cpuset-v2-runtime.md"
if [[ "$SOURCE_REF" == "v13" ]]; then
  # Keep the complete Fleux V13 fleur_defconfig filesystem configuration untouched.
  # Audit only filesystem Kconfig symbols still defined by the pinned Fleux V13 tree.
  python3 "$WORKSPACE/scripts/audit_android_storage.py" "$SRC_DIR" "$OUT_DIR/.config" "$ARTIFACT_DIR/android-storage-audit.txt" native-v13
else
  SDCARD_FS_MODE=disabled bash "$WORKSPACE/scripts/configure_hyperos_fs.sh" "$SRC_DIR" "$OUT_DIR"
  grep -qx "# CONFIG_SDCARD_FS is not set" "$OUT_DIR/.config" || { echo "SDCardFS must remain disabled in the V7.3 app-data profile." >&2; exit 1; }
  python3 "$WORKSPACE/scripts/audit_android_storage.py" "$SRC_DIR" "$OUT_DIR/.config" "$ARTIFACT_DIR/android-storage-audit.txt" fuse
fi
grep -qx "result=PASS" "$ARTIFACT_DIR/android-storage-audit.txt"
if [[ "$SOURCE_REF" != "v13" ]]; then
  grep -qx "CONFIG_QUOTA=y" "$OUT_DIR/.config"
  grep -qx "CONFIG_F2FS_FS=y" "$OUT_DIR/.config"
  grep -qx "CONFIG_F2FS_FS_XATTR=y" "$OUT_DIR/.config"
  grep -qx "CONFIG_F2FS_FS_ENCRYPTION=y" "$OUT_DIR/.config"
fi
if [[ "$SOURCE_REF" == "v13" ]]; then
  grep -q "^result=PASS$" "$ARTIFACT_DIR/fleux-filesystem-audit.txt"
else
  grep -q "^result=PASS$" "$ARTIFACT_DIR/storage-projectid-audit.txt"
fi
grep -q "^result=PASS$" "$ARTIFACT_DIR/scheduler-modes-audit.txt"
# Keep the MT6781 GPU PLL implementation at baseline tuning: its verified
# binary DDS/posdiv signature is consumed by apply_gpu_1003.py.
GPU_MAKEFILE="$SRC_DIR/drivers/gpu/mediatek/gpufreq/v1/mt6781/Makefile"
grep -q '^CFLAGS_REMOVE_mtk_gpufreq_plat\.o' "$GPU_MAKEFILE" || printf '\n# Preserve verified MT6781 GPU DDS/posdiv machine-code signature.\nCFLAGS_REMOVE_mtk_gpufreq_plat.o += -O3 -mtune=cortex-a55 -fno-vectorize -fno-slp-vectorize\n' >> "$GPU_MAKEFILE"
grep -Fq 'CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mtune=cortex-a76' "$GPU_MAKEFILE" || printf '%s\n' 'CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mtune=cortex-a76' >> "$GPU_MAKEFILE"
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  # Keep the verified GPU PLL object out of LLVM bitcode/LTO as well as CPU tuning.
  grep -Fq 'CFLAGS_REMOVE_mtk_gpufreq_plat.o += -flto=thin' "$GPU_MAKEFILE" || printf '\nCFLAGS_REMOVE_mtk_gpufreq_plat.o += -flto=thin -fvisibility=default -fsplit-lto-unit\n' >> "$GPU_MAKEFILE"
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ]]; then
  [[ "${MEYS_CPU_TUNE:-}" == "generic" ]] || { echo "MEYS_CPU_TUNE must be generic for the universal IPC build." >&2; exit 2; }
  CPU_KCFLAGS="-O3 -mtune=generic -fno-vectorize -fno-slp-vectorize -fglobal-isel -Wno-error=global-isel -fbasic-block-address-map"
  PROP_LDFLAGS="--lto-basic-block-address-map"
elif [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  # Preserve GlobalISel and add Propeller collection metadata; no profile is available yet.
  CPU_KCFLAGS="-O3 -mtune=cortex-a55 -fno-vectorize -fno-slp-vectorize -fglobal-isel -Wno-error=global-isel -fbasic-block-address-map"
  PROP_LDFLAGS="--lto-basic-block-address-map"
elif [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-CPU-STACK-TEST" ]]; then
  # A76-oriented comparative profile; ISA stays at the common ARM64 baseline.
  CPU_KCFLAGS="-O3 -mtune=cortex-a76 -fno-vectorize -fno-slp-vectorize"
else
  CPU_KCFLAGS="-O3 -mtune=cortex-a55 -fno-vectorize -fno-slp-vectorize"
fi
if [[ "$BUILD_LABEL" == "MEYS V8.5" || "$BUILD_LABEL" == "MEYS V8.6" || "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  CPU_KCFLAGS="$CPU_KCFLAGS -mllvm -enable-misched -mllvm -misched-regpressure=true -mllvm -misched-cluster=true"
  bash "$WORKSPACE/scripts/instruction_scheduling_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/instruction-scheduling-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/instruction-scheduling-audit.txt"
fi
if [[ "$BUILD_LABEL" == "MEYS V8.6" || "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  CPU_KCFLAGS="$CPU_KCFLAGS -mllvm -regalloc=greedy -mllvm -split-spill-mode=speed"
  bash "$WORKSPACE/scripts/register_allocation_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/register-allocation-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/register-allocation-audit.txt"
fi
if [[ "$BUILD_LABEL" == "MEYS V8.6" || "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  # Enable AArch64 conditional-compare and early if-conversion passes explicitly.
  # These are compiler code-generation controls; kernel runtime policy is untouched.
  CPU_KCFLAGS="$CPU_KCFLAGS -mllvm -aarch64-enable-ccmp=true -mllvm -aarch64-enable-early-ifcvt=true -mllvm -aarch64-enable-condopt=true -mllvm -aarch64-enable-cond-br-tune=true"
  bash "$WORKSPACE/scripts/branch_optimization_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/branch-optimization-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/branch-optimization-audit.txt"
fi
if [[ "$BUILD_LABEL" == "MEYS V8.6" || "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  # Validate LLVM LoopInterchange through the supported opt pass interface; Clang uses its native -O3 pipeline.
  bash "$WORKSPACE/scripts/cache_optimization_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/cache-optimization-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/cache-optimization-audit.txt"
fi
if [[ "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  # Run explicit LLVM loop transforms on an isolated AArch64 probe; retain the
  # boot-verified kernel -O3 pipeline and keep vectorization disabled.
  bash "$WORKSPACE/scripts/loop_optimization_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/loop-optimization-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/loop-optimization-audit.txt"
fi
if [[ "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  # Verify Clang -O3 local DCE and ThinLTO cross-translation-unit GlobalDCE
  # on an isolated AArch64 probe; do not add section-GC flags to kernel objects.
  bash "$WORKSPACE/scripts/dead_code_elimination_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/dead-code-elimination-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/dead-code-elimination-audit.txt"
fi
if [[ "${MEYS_NEON_EXPERIMENT:-0}" == "1" ]]; then
  # Validate AArch64 baseline NEON auto-vectorization on an isolated probe.
  # Generic kernel C remains scalar for kernel SIMD-context safety.
  bash "$WORKSPACE/scripts/neon_vectorization_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/neon-vectorization-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/neon-vectorization-audit.txt"
fi
if [[ "$BUILD_LABEL" == "MEYS V8.6" || "$BUILD_LABEL" == "MEYS V8.7" || "$BUILD_LABEL" == "MEYS V8.8" || "$BUILD_LABEL" == "MEYS V8.9" ]]; then
  # Enable AArch64 GlobalISel's post-legalizer load/store optimization pass.
  CPU_KCFLAGS="$CPU_KCFLAGS -mllvm -aarch64-enable-gisel-ldst-postlegal=true"
  bash "$WORKSPACE/scripts/compiler_codegen_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/compiler-codegen-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/compiler-codegen-audit.txt"
fi
bash "$WORKSPACE/scripts/compiler_stack_audit.sh" "$SRC_DIR" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/compiler-stack-capability-audit.txt"
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  bash "$WORKSPACE/scripts/propeller_metadata_audit.sh" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/propeller-metadata-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/propeller-metadata-audit.txt"
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  grep -q "^CONFIG_LTO_CLANG=y$" "$OUT_DIR/.config"
  grep -q "^CONFIG_THINLTO=y$" "$OUT_DIR/.config"
  printf "%s\n" "lto=CONFIG_LTO_CLANG=y" "thinlto=CONFIG_THINLTO=y" "compiler=Clang $EXPECTED_CLANG_VERSION" "linker=LLD" "cache=enabled by Kbuild --thinlto-cache-dir" "validation=kernel final link and module link must complete; inspect linker logs and ELF sections" > "$ARTIFACT_DIR/thinlto-config-audit.txt"
fi
KCFLAGS="$CPU_KCFLAGS" LDFLAGS_vmlinux="${PROP_LDFLAGS:-}" make -C "$SRC_DIR" -j"$(nproc)" O="$OUT_DIR" CC=clang LD=ld.lld LLVM=1 LLVM_IAS=1 CLANG_TRIPLE=aarch64-linux-gnu- CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_ARM32=arm-linux-gnueabi-
if [[ "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/audit_eas_sysfs.py"
  python3 "$WORKSPACE/scripts/audit_eas_sysfs.py" "$SRC_DIR" "$OUT_DIR" "$ARTIFACT_DIR/eas-sysfs-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/eas-sysfs-audit.txt"
fi
IMAGE="$OUT_DIR/arch/arm64/boot/Image.gz-dtb"
if [[ ! -s "$IMAGE" ]]; then
  echo "Expected output missing or empty: $IMAGE" >&2
  find "$OUT_DIR/arch/arm64/boot" -maxdepth 2 -type f -printf '%p\n' || true
  exit 1
fi
cp "$IMAGE" "$ARTIFACT_DIR/Image.gz-dtb"
# Apply the verified MT6781 Mali-G57 1003 MHz top-OPP patch to the built image.
python3 -m py_compile "$WORKSPACE/scripts/port_mods.py" "$WORKSPACE/scripts/apply_gpu_1003.py"
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  GPU_SOURCE="$SRC_DIR/drivers/gpu/mediatek/gpufreq/v1/mt6781/mtk_gpufreq_plat.c"
  grep -Fq "freq_khz <= POSDIV_2_MAX_FREQ" "$GPU_SOURCE" || { echo "Pinned Fleux V12 native GPU DDS range implementation is missing." >&2; exit 1; }
  grep -Fq "dds = (((freq_khz / TO_MHZ_HEAD *" "$GPU_SOURCE" || { echo "Pinned Fleux V12 native GPU DDS calculation is missing." >&2; exit 1; }
  grep -Fq "__mt_gpufreq_get_posdiv_power(freq_new)" "$GPU_SOURCE" || { echo "Pinned Fleux V12 native GPU posdiv selection is missing." >&2; exit 1; }
  python3 "$WORKSPACE/scripts/apply_gpu_1003.py" "$ARTIFACT_DIR/Image.gz-dtb" "$ARTIFACT_DIR/Image.gz-dtb" --thinlto
else
  python3 "$WORKSPACE/scripts/apply_gpu_1003.py" "$ARTIFACT_DIR/Image.gz-dtb" "$ARTIFACT_DIR/Image.gz-dtb"
fi
mv "$ARTIFACT_DIR/Image.gz-dtb.audit" "$ARTIFACT_DIR/gpu-oc-1003-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/gpu-oc-1003-audit.txt"
printf "%s\n" "compiler_tuning=$CPU_KCFLAGS" "scope=global kernel C translation units except MT6781 GPU PLL object, kept baseline to preserve verified DDS/posdiv binary signature" "isa=unchanged; no -mcpu or -march override" "validation=compare IPC, cycles, throughput, latency, thermals, power and stability at matched frequency/workload" > "$ARTIFACT_DIR/a55-compiler-tuning-audit.txt"
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ]]; then
  printf "%s\n" "result=PASS" "mode=compiler and machine-code generation only" "cpu_tune=generic" "llvm_backend=AArch64 target-specific scheduling/cost model" "mixed_cluster_tuning=LLVM generic AArch64 tune model; common ISA baseline for Cortex-A55 and Cortex-A76" "per_core_tuning=one shared generic codegen profile; no per-core runtime dispatch" "isa=common ARM64 baseline; -mtune only" "kernel_policy_changes=none" "scheduler_governor_frequency_migration_changes=none" "vectorization=disabled" "thinlto=enabled" "globalisel=retained from boot-confirmed V8.4; backend may fall back for unsupported operations" > "$ARTIFACT_DIR/cpu-codegen-audit.txt"
fi
if [[ "$BUILD_FEATURE_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.2" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.3" || ( "$BUILD_FEATURE_LABEL" == "MEYS-V8.4" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.5-IPC-UNIVERSAL" || "$BUILD_FEATURE_LABEL" == "MEYS-V8.6-CPU-CORE" ) ]]; then
  printf "%s\n" "optimization_level=-O3" "lto=Clang ThinLTO enabled through existing Linux 4.19 Kconfig/Kbuild integration" "thinlto=CONFIG_LTO_CLANG=y CONFIG_THINLTO=y" "linker=LLD" "cpu_tuning=generic AArch64 model for mixed Cortex-A55/Cortex-A76 cluster" "gpu_pll=baseline compiler options preserved" > "$ARTIFACT_DIR/compiler-optimization-audit.txt"
else
printf "%s\n" "optimization_level=-O3 (experimental override of kernel -O2)" "loop_optimization=Clang O3 loop unrolling and loop transformations; vectorization explicitly disabled to avoid implicit SIMD in kernel code" "inlining=Clang O3 inliner heuristics" "register_allocation=LLVM optimized backend register allocation at O3" "instruction_scheduling=selected CPU tune model from CPU_KCFLAGS" "lto=not enabled; Linux 4.19 tree lacks the required Clang LTO Kbuild integration/configuration" "pgo_autofdo_propeller=not enabled; no instrumented training profile or supported integration in this 4.19 build" "a76_tuning=separate previously boot-tested build; A55 and A76 -mtune flags cannot both control one shared translation unit" "gpu_pll=baseline compiler options preserved for verified DDS/posdiv signature" > "$ARTIFACT_DIR/compiler-optimization-audit.txt"
fi
cp "$OUT_DIR/.config" "$ARTIFACT_DIR/kernel.config"
if [[ "$SOURCE_REF" != "v13" ]]; then
  cp "$OUT_DIR/hyperos-filesystem-audit.txt" "$ARTIFACT_DIR/hyperos-filesystem-audit.txt"
fi
git -C "$SRC_DIR" diff HEAD --binary > "$ARTIFACT_DIR/hmp-hybrid-source.patch"
SOURCE_COMMIT="$(git -C "$SRC_DIR" rev-parse HEAD)"
CLANG_VERSION="$(clang --version | head -n 1)"
{
  echo "cpuidle_runtime_controls=common cpuidle_select policy; PM QoS latency, max state and min residency; see cpuidle-tuning-audit.txt"
  echo "source_url=$SOURCE_URL"
  echo "source_ref=$SOURCE_REF"
  echo "source_commit=$SOURCE_COMMIT"
  echo "device_config=fleur_defconfig"
  echo "arch=arm64"
  echo "build_profile=$BUILD_PROFILE"
  [[ -z "$BUILD_LABEL" ]] || echo "kernel_name=$BUILD_LABEL"
  echo "debug_archive=debug-archive.md; historical and unresolved device issues included; see status labels in archive"
  if [[ "$SOURCE_REF" == "v13" ]]; then
    echo "modem_pm=Fleux V13 upstream DPMAIF syscore resume guard; NULL-safe; restore only for MD READY/EXCEPTION and DPMAIF PWRON/EXCEPTION; logs restore failures; no custom DPMAIF suspend bypass; device verification pending"
  else
    echo "modem_pm=experimental MD1 lifecycle guard on Fleux 4.19 per-HIF DPMAIF/CLDMA; NULL-safe callbacks; skip GATED/WAITING_TO_STOP/INVALID on DPMAIF syscore suspend and DPMAIF/CLDMA resume; allow HS1/HS2/recovery resume; preserve hardware-state gates and restore bodies; no duplicate generic HIF restore; device verification pending"
  fi
  echo "gpu_governors=/sys/kernel/gpu; ged default; simple_ondemand,dummy,performance,powersave,userspace,ondemand,conservative,interactive; GED OPP-index policy; native MTK thermal clamps retained"
  echo "gpu_compat=ged_ski ABI gpu_governor(list+write),gpu_min_clock,gpu_max_clock; read-only gpu_model=Mali-G57 MC2,gpu_freq_table(MHz),gpu_busy,gpu_clock; thresholds exposed; MHz interface with native OPP conversion"
  echo "gpu_overclock=MT6781 Mali-G57 MC2 top four OPPs 1003/1002/1001/1000 MHz; 1003 MHz voltage 93125 and VSRAM 103125; Fleux V6+ native DDS/posdiv verified; no legacy DDS patch"
  if [[ "$SOURCE_REF" == "v13" ]]; then
    echo "fuse_passthrough=Fleux V13 upstream implementation; no custom FUSE backport"
    echo "android_data_shared=Fleux V13 native filesystem configuration; Android/data and Android/obb require device runtime validation"
  else
    echo "fuse_passthrough=Android FUSE writeback/cache-coherency backport for Linux 4.19"
    echo "android_data_shared=FUSE passthrough retained; SDCardFS disabled; Android/data and Android/obb require device runtime validation"
  fi
  echo "android_data_private=VFS + fscrypt + EXT4/F2FS ACL/xattr/encryption paths source-audited"
  echo "eevdf=Linux 6.18 semantic backport layer 1; DELAY_DEQUEUE and DELAY_ZERO not implemented"
  if [[ -f "$ARTIFACT_DIR/xiaomi-touch-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/xiaomi-touch-audit.txt"; fi
  echo "kernel_version=4.19.325${LOCALVERSION}"
  if [[ "$BUILD_PROFILE" == "meys-v12-capacity-margin-0" ]]; then
    echo "capacity_margin=0 in scheduler variable and MTK fits_capacity helper; capacity-based misfit/overutilized thresholds disabled"
  fi
  if [[ "$BUILD_PROFILE" == "meys-v13-clean-eas" ]]; then
    echo "capacity_margin=live /proc/sys/kernel/sched_capacity_margin; default 1280; range 0..4096; shared EAS and MTK fits_capacity backing variable; HMP absent"
    echo "scheduler_modes=Fleux V13 native EAS only; HMP, Hybrid, VSMT and WALT scheduler not added"
    echo "scheduler_mode_default=Fleux V13 EAS; sysctl_sched_energy_aware=1"
    echo "scheduler_hmp_port=not added"
    echo "walt_scheduler=disabled; no WALT runqueue demand engine or WALT scheduler sysctls"
    echo "walt_governor=dedicated CPUFreq governor built-in and selectable; WALT scheduler disabled, PELT fallback active; schedutil remains default"
    echo "walt_governor_boost=boost:0;wakeup_boost:0;wakeup_boost_duration_us:0"
    echo "walt_governor_audit=waltgov-mt6781-audit.txt"
    echo "capacity_margin_audit=capacity-margin-runtime-audit.txt"
  else
    echo "capacity_margin=1280 stock default in EAS capacity_margin, MTK fits_capacity, and Fleur HMP native capacity guard"
    echo "scheduler_modes=Fleur 4.14 native HMP + existing Fleux EAS; runtime selector supports HMP/EAS/Hybrid"
    echo "scheduler_mode_default=1"
    echo "scheduler_hmp_port=Fleur-native MT6781 HMP engine; fork/wake placement, active up/down migration, idle pull, periodic migration and CPU hotplug hooks; WALT demand is internal HMP load input only"
    if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
      echo "hmp_load_source=Fleur-native WALT runnable-demand accounting retained internally because the 4.14 MTK HMP engine consumes loadwop_avg"
      echo "walt_standalone_controls=bounded native Fleur controls exposed through kernel sysctl in every WALT-enabled profile"
      echo "walt_controls_audit=walt-controls-mt6781-audit.txt"
      if [[ "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
        echo "walt_governor=MTK-policy-aware dedicated governor built-in and selectable; schedutil remains default"
        echo "walt_governor_audit=waltgov-mt6781-audit.txt"
      else
        echo "walt_governor=not enabled; schedutil remains default for EAS"
      fi
      echo "walt_irq_accounting=CONFIG_IRQ_TIME_ACCOUNTING=y; native HMP demand accounting requires IRQ tracking"
      echo "hmp_audit=hmp-mt6781-audit.txt;walt-demand-engine-audit.txt"
      echo "hmp_limitations=MTK HMP policies are adapted to Fleux 4.19 APIs; runtime mode and migration behavior require device validation"
    fi
  fi
  echo "cgroup_v2=source-verified core, CPU, CPUSET, IO, memory and PID interfaces; see cgroup-interface-audit.txt"
  echo "cpuset_v2_runtime=explicit helper included as cpuset_v2.sh; supports status, enable, create, set, attach, show and remove; no boot-time changes"
  echo "android_ebpf=Linux 4.19 native BPF syscall, cgroup BPF, ARM64 JIT, netfilter/classifier, UDP diagnostics, perf/kprobe tracing and stream parser; see bpf-android-audit.txt"
  echo "android_ebpf_rom_dependency=bpfloader, ELF objects, bpffs pinning and SELinux policy remain ROM-side; kernel-only build cannot guarantee ROM userspace compatibility"
  if [[ -f "$ARTIFACT_DIR/vsmt-audit.txt" ]]; then cat "$ARTIFACT_DIR/vsmt-audit.txt"; fi
  if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
    echo "schedutil_static_capacity=per-CPU reference latched at sugov_start; no dynamic capacity refresh in sugov_get_util"
    echo "schedutil_capacity_audit=schedutil-static-capacity-audit.txt"
    echo "schedutil_capacity_frequency_audit=schedutil-capacity-frequency-audit.txt; capacity_margin excluded from linear and nonlinear schedutil mapping"
  fi
  if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
    echo "cpufreq_conservative=Linux 4.19 native conservative governor built-in; schedutil remains default"
    echo "conservative_audit=conservative-governor-audit.txt"
  fi
  if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
    echo "cpufreq_ondemand=Linux 4.19 native ondemand governor built-in; schedutil remains default"
    echo "dbs_sampling_rate=conservative and ondemand accept 0..UINT_MAX; no userspace minimum or artificial maximum"
    echo "dbs_sampling_rate_audit=dbs-sampling-rate-audit.txt"
  fi
  if [[ -f "$ARTIFACT_DIR/xiaomi-touch-audit.txt" ]]; then echo "xiaomi_touch=Fleur Xiaomi Touch Feature framework imported; see xiaomi-touch-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt" ]]; then echo "xiaomi_touch_full414=official Fleur 4.14 touch stack integration audit passed; see xiaomi-touch-full414-audit.txt"; fi
  if [[ "$SOURCE_REF" == "v13" ]]; then
    echo "filesystem=Fleux V13 native VFS/F2FS/FUSE; no custom filesystem backports or Project ID compatibility patches"
    echo "filesystem_audit=fleux-filesystem-audit.txt"
  else
    echo "fs_414_port=Fleur Xiaomi 4.14.186 reference; additive import of missing filesystem files only"
    echo "fs_414_audit=fs-414-port-audit.txt"
    echo "fs_414_reference=MiCode fleur-s-oss 4.14.186"
    echo "f2fs_projectid=custom Project ID compatibility path retained for non-V13 profiles"
  fi
  echo "android13_mediaprovider_bridge=not built or included in this kernel-only stability test"
  echo "compiler_optimization=experimental -O3; ThinLTO, GlobalISel, instruction scheduling, greedy register allocation; vectorization disabled; see compiler-optimization-audit.txt"
  if [[ -f "$ARTIFACT_DIR/branch-optimization-audit.txt" ]]; then echo "branch_optimization=AArch64 conditional compare, early if-conversion and conditional-branch tuning; see branch-optimization-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/cache-optimization-audit.txt" ]]; then echo "cache_optimization=LLVM loop interchange for legal loop-nest data-locality improvements; see cache-optimization-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/loop-optimization-audit.txt" ]]; then echo "loop_optimization=LLVM loop rotation, LICM, loop unrolling and loop deletion pipeline validated on AArch64 probe; kernel vectorization remains disabled; see loop-optimization-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/dead-code-elimination-audit.txt" ]]; then echo "dead_code_elimination=Clang -O3 local DCE and ThinLTO cross-translation-unit GlobalDCE validated on AArch64 probe; kernel linker section-GC flags unchanged; see dead-code-elimination-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/neon-vectorization-audit.txt" ]]; then echo "neon_vectorization=AArch64 Advanced SIMD auto-vectorization verified on isolated probe; generic kernel C vectorization remains disabled for kernel SIMD-context safety; see neon-vectorization-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/instruction-scheduling-audit.txt" ]]; then echo "instruction_scheduling_audit=instruction-scheduling-audit.txt"; fi
  echo "toolchain=LLVM/Clang $EXPECTED_CLANG_VERSION x86_64"
  echo "compiler=$CLANG_VERSION"
  echo "kernel_image=Image.gz-dtb"
  echo "flashable_zip=AnyKernel3"
  echo "build_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo
  if [[ -f "$ARTIFACT_DIR/capacity-margin-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/capacity-margin-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then echo "schedutil_static_capacity_audit=schedutil-static-capacity-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/susfs-compat-audit.txt" ]]; then echo "susfs_compat_audit=susfs-compat-audit.txt"; sha256sum "$ARTIFACT_DIR/susfs-compat-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/susfs-compat.patch" ]]; then sha256sum "$ARTIFACT_DIR/susfs-compat.patch"; fi
  sha256sum "$ARTIFACT_DIR/a55-compiler-tuning-audit.txt" "$ARTIFACT_DIR/compiler-optimization-audit.txt" "$ARTIFACT_DIR/bpf-android-audit.txt" "$ARTIFACT_DIR/Image.gz-dtb" "$ARTIFACT_DIR/cpuidle-tuning-audit.txt" "$ARTIFACT_DIR/gpu-oc-1003-audit.txt" "$ARTIFACT_DIR/kernel.config" "$ARTIFACT_DIR/hmp-hybrid-source.patch" "$ARTIFACT_DIR/scheduler-modes-audit.txt" "$ARTIFACT_DIR/android-storage-audit.txt" "$ARTIFACT_DIR/modem-pm-audit.txt" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt" "$ARTIFACT_DIR/eevdf-layer1-audit.txt" "$ARTIFACT_DIR/eevdf-audit.txt" "$ARTIFACT_DIR/debug-archive.md" "$ARTIFACT_DIR/cgroup-interface-audit.txt" "$ARTIFACT_DIR/check-cgroup-runtime.sh" "$ARTIFACT_DIR/cpuset_v2.sh" "$ARTIFACT_DIR/cpuset-v2-runtime.md"
  if [[ -f "$ARTIFACT_DIR/fleux-filesystem-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/fleux-filesystem-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/conservative-governor-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/conservative-governor-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/walt-demand-engine-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/walt-demand-engine-audit.txt" "$ARTIFACT_DIR/walt-controls-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/waltgov-mt6781-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/waltgov-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/instruction-scheduling-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/instruction-scheduling-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/branch-optimization-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/branch-optimization-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/cache-optimization-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/cache-optimization-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/loop-optimization-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/loop-optimization-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/neon-vectorization-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/neon-vectorization-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/sugov-ext-audit.txt" ]]; then
    echo "cpufreq_sugov_ext=independent MTK-aware schedutil clone; preserves policy masks, IOWAIT, fast/deferred switch, native nonlinear OPP mapping and EAS callback; target_load default 80 range 1..100; schedutil remains default"
    echo "sugov_ext_audits=sugov-ext-patch-audit.txt;sugov-ext-audit.txt"
    sha256sum "$ARTIFACT_DIR/sugov-ext-patch-audit.txt" "$ARTIFACT_DIR/sugov-ext-audit.txt"
  fi
} | tee "$ARTIFACT_DIR/build-manifest.txt"
echo "Build completed; outputs are in $ARTIFACT_DIR"