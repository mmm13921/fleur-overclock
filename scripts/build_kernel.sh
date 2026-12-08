set -Eeuo pipefail
# ThinLTO test: use the Fleux V12 Linux 4.19 native Kconfig/Kbuild implementation.
# MEYS V8.1 toolchain is pinned to kernel.org LLVM/Clang 23.1.7.
# ThinLTO retry: GPU OPP audit concatenation fix is committed alongside this build trigger.
SOURCE_REF="${1:-v12}"
BUILD_PROFILE="${2:-meys-v12-android-data-sdcardfs}"
BUILD_LABEL="${3:-}"
IS_THINLTO_BUILD=0
IS_PGO_COLLECT=0
if [[ "$BUILD_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-PGO-COLLECT" ]]; then
  IS_THINLTO_BUILD=1
fi
if [[ "$BUILD_LABEL" == "MEYS-V8.1-PGO-COLLECT" ]]; then
  IS_PGO_COLLECT=1
fi
SOURCE_URL="https://gitlab.com/daliboss/fleux.git"
WORKSPACE="${GITHUB_WORKSPACE:-$PWD}"
SRC_DIR="${SRC_DIR:-$WORKSPACE/kernel-src}"
OUT_DIR="${OUT_DIR:-$WORKSPACE/out}"
ARTIFACT_DIR="${ARTIFACT_DIR:-$WORKSPACE/artifacts}"
TOOLCHAIN_DIR="${TOOLCHAIN_DIR:-}"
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
  *)
    echo "Unsupported source/profile pair: $SOURCE_REF / $BUILD_PROFILE" >&2
    exit 2
    ;;
esac
if [[ ( "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ) && -n "$BUILD_LABEL" ]]; then
  [[ "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH" || "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" || "$BUILD_LABEL" == "MEYS-V7.7-VSMT" || "$BUILD_LABEL" == "MEYS-V7.8" || "$BUILD_LABEL" == "MEYS-V8.0" || "$BUILD_LABEL" == "MEYS-V8.1" || "$BUILD_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-CPU-COMPILER-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-CPU-STACK-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-PGO-COLLECT" || "$BUILD_LABEL" == "MEYS-V7.9" || "$BUILD_LABEL" == "MEYS-V7.6" || "$BUILD_LABEL" == "MEYS-V7-IDLE" || "$BUILD_LABEL" == "MEYS-V6" || "$BUILD_LABEL" == "MEYS-V7" || "$BUILD_LABEL" == "MEYS-V7.2" || "$BUILD_LABEL" == "MEYS-V7.3" || "$BUILD_LABEL" == "MEYS-V7.3-FS-APPDATA" || "$BUILD_LABEL" == "MEYS-V7.2-MDM-TEST" || "$BUILD_LABEL" == "MEYS-V7-EAS" || "$BUILD_LABEL" == "MEYS-V7-EAS-MDM" || "$BUILD_LABEL" == "MEYS-V7-EAS-EEVDF-618" || "$BUILD_LABEL" =~ ^(CAPACITY-FREQ-CONSERVATIVE-UNLIMITED-SAMPLING-BUILD|LIMIT-)[0-9]+$ ]] || { echo "Invalid capacity/conservative build label: $BUILD_LABEL" >&2; exit 2; }
  LOCALVERSION="-$BUILD_LABEL"
fi
if [[ -z "$TOOLCHAIN_DIR" || ! -x "$TOOLCHAIN_DIR/bin/clang" ]]; then
  echo "Set TOOLCHAIN_DIR to the extracted LLVM 23.1.7 directory." >&2
  exit 2
fi
TOOLCHAIN_VERSION="$("$TOOLCHAIN_DIR/bin/clang" --version | head -n 1)"
[[ "$TOOLCHAIN_VERSION" == *"23.1.7"* ]] || { echo "Expected LLVM/Clang 23.1.7, got: $TOOLCHAIN_VERSION" >&2; exit 2; }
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
git -C "$SRC_DIR" submodule sync --recursive
git -C "$SRC_DIR" submodule update --init --depth=1 --recursive
python3 -m py_compile "$WORKSPACE/scripts/apply_fs_414_port.py"
python3 "$WORKSPACE/scripts/apply_fs_414_port.py" "$SRC_DIR" "$ARTIFACT_DIR/fs-414-port-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/fs-414-port-audit.txt"
ACTUAL_SOURCE_COMMIT="$(git -C "$SRC_DIR" rev-parse HEAD)"
if [[ "$ACTUAL_SOURCE_COMMIT" != "$EXPECTED_SOURCE_COMMIT" ]]; then
  echo "Upstream ref $SOURCE_REF resolved to unexpected commit: $ACTUAL_SOURCE_COMMIT" >&2
  echo "Expected pinned commit: $EXPECTED_SOURCE_COMMIT" >&2
  exit 2
fi
if [[ "$IS_PGO_COLLECT" == "1" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_autofdo_clang.py"
  python3 "$WORKSPACE/scripts/apply_autofdo_clang.py" "$SRC_DIR" "$ARTIFACT_DIR/autofdo-pgo-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/autofdo-pgo-audit.txt"
fi
if [[ "$BUILD_PROFILE" == "meys-v12-capacity-margin-0" ]]; then
  python3 "$WORKSPACE/scripts/apply_capacity_margin_zero.py" "$SRC_DIR" "$ARTIFACT_DIR/capacity-margin-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/capacity-margin-audit.txt"
fi
python3 "$WORKSPACE/scripts/apply_official_419191_fs_mount.py" "$SRC_DIR" "$ARTIFACT_DIR/official-4.19.191-fs-mount-audit.txt"
python3 -m py_compile "$WORKSPACE/patches/apply/0002-f2fs-projectid-metadata-compat.py"
python3 "$WORKSPACE/patches/apply/0002-f2fs-projectid-metadata-compat.py" "$SRC_DIR" "$ARTIFACT_DIR/projectid-compatibility-audit.txt"
python3 "$WORKSPACE/scripts/apply_f2fs_projectid_compat.py" "$SRC_DIR" "$ARTIFACT_DIR/storage-projectid-audit.txt"
python3 "$WORKSPACE/scripts/apply_scheduler_modes.py" "$SRC_DIR" "$ARTIFACT_DIR/scheduler-modes-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/scheduler-modes-audit.txt"
python3 "$WORKSPACE/scripts/apply_modem_pm_compat.py" "$SRC_DIR" > "$ARTIFACT_DIR/modem-pm-audit.txt"
grep -q "Applied MT6781 DPMAIF and CLDMA syscore NULL-safety." "$ARTIFACT_DIR/modem-pm-audit.txt"
grep -q "Applied Fleur 4.14 FSM lifecycle guard to DPMAIF and CLDMA resume." "$ARTIFACT_DIR/modem-pm-audit.txt"
grep -q "TEST: DPMAIF syscore suspend is bypassed while MD1 is active; inactive FSM states remain skipped." "$ARTIFACT_DIR/modem-pm-audit.txt"
grep -q "GATED/WAITING_TO_STOP/INVALID are skipped; HS1/HS2 and recovery states remain eligible." "$ARTIFACT_DIR/modem-pm-audit.txt"
grep -q "Original DPMAIF/CLDMA resume hardware-state gates and per-HIF ownership are preserved." "$ARTIFACT_DIR/modem-pm-audit.txt"
# Apply the GED-integrated MT6781 GPU governor/sysfs layer.
python3 -m py_compile "$WORKSPACE/scripts/apply_gpu_governors.py"
python3 "$WORKSPACE/scripts/apply_gpu_governors.py" "$SRC_DIR" "$ARTIFACT_DIR/gpu-governor-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/gpu-governor-audit.txt"
python3 -m py_compile "$WORKSPACE/scripts/apply_fuse_passthrough_coherency.py"
python3 "$WORKSPACE/scripts/apply_fuse_passthrough_coherency.py" "$SRC_DIR" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt"
grep -q "^result=PASS$" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt"
python3 -m py_compile "$WORKSPACE/eevdf/patches/0001-eevdf-core-618.py" "$WORKSPACE/eevdf/audit_eevdf_618.py"
python3 "$WORKSPACE/eevdf/patches/0001-eevdf-core-618.py" "$SRC_DIR" "$ARTIFACT_DIR/eevdf-layer1-audit.txt"
python3 -m py_compile "$WORKSPACE/scripts/apply_eevdf_legacy_cleanup.py"
python3 "$WORKSPACE/scripts/apply_eevdf_legacy_cleanup.py" "$SRC_DIR" "$ARTIFACT_DIR/eevdf-legacy-cleanup-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/eevdf-legacy-cleanup-audit.txt"
python3 "$WORKSPACE/eevdf/audit_eevdf_618.py" "$SRC_DIR" > "$ARTIFACT_DIR/eevdf-audit.txt"
grep -q "^eevdf_core=PASS$" "$ARTIFACT_DIR/eevdf-audit.txt"
grep -q "^eevdf_6_18_full=" "$ARTIFACT_DIR/eevdf-audit.txt"
# Apply VSMT after EEVDF so lane ordering is integrated into the final EEVDF picker.
python3 -m py_compile "$WORKSPACE/scripts/apply_vsmt_lanes.py"
python3 "$WORKSPACE/scripts/apply_vsmt_lanes.py" "$SRC_DIR" "$ARTIFACT_DIR/vsmt-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/vsmt-audit.txt"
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
fi
if [[ "$BUILD_LABEL" == "MEYS-V8.0" || "$BUILD_LABEL" == "MEYS-V8.1" || "$BUILD_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-CPU-COMPILER-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-PGO-COLLECT" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_sugov_ext.py"
  python3 "$WORKSPACE/scripts/apply_sugov_ext.py" "$SRC_DIR" "$ARTIFACT_DIR/sugov-ext-patch-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/sugov-ext-patch-audit.txt"
fi
python3 -m py_compile "$WORKSPACE/scripts/apply_cpuidle_tuning.py"
python3 "$WORKSPACE/scripts/apply_cpuidle_tuning.py" "$SRC_DIR" "$ARTIFACT_DIR/cpuidle-tuning-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/cpuidle-tuning-audit.txt"
if [[ "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH" || "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" ]]; then
  python3 -m py_compile "$WORKSPACE/scripts/apply_xiaomi_touch.py"
  python3 "$WORKSPACE/scripts/apply_xiaomi_touch.py" "$SRC_DIR" "$ARTIFACT_DIR/xiaomi-touch-audit.txt"
  grep -qx "result=PASS" "$ARTIFACT_DIR/xiaomi-touch-audit.txt"
  if [[ "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" ]]; then
    python3 -m py_compile "$WORKSPACE/scripts/audit_xiaomi_touch_full414.py"
    python3 "$WORKSPACE/scripts/audit_xiaomi_touch_full414.py" "$SRC_DIR" "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt"
    grep -qx "result=PASS" "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt"
  fi
fi
git -C "$SRC_DIR" diff HEAD --check
export PATH="$TOOLCHAIN_DIR/bin:$PATH"
export ARCH=arm64
if [[ "$IS_PGO_COLLECT" == "1" ]]; then
  printf '%s\\n' 'int meys_pgo_probe(int x) { return x ? x + 1 : 0; }' > "$OUT_DIR/autofdo-clang-probe.c"
  "$TOOLCHAIN_DIR/bin/clang" -O2 -gmlt -fdebug-info-for-profiling -mllvm -enable-fs-discriminator=true -mllvm -improved-fs-discriminator=true -c "$OUT_DIR/autofdo-clang-probe.c" -o "$OUT_DIR/autofdo-clang-probe.o"
  test -s "$OUT_DIR/autofdo-clang-probe.o"
  echo "clang_profile_debug_flags=PASS" >> "$ARTIFACT_DIR/autofdo-pgo-audit.txt"
fi
export SUBARCH=arm64
export KBUILD_BUILD_USER="${KBUILD_BUILD_USER:-Meys}"
export KBUILD_BUILD_HOST="${KBUILD_BUILD_HOST:-reproducible-runner}"
make -C "$SRC_DIR" O="$OUT_DIR" fleur_defconfig CC=clang LD=ld.lld LLVM=1 LLVM_IAS=1
if [[ "$IS_THINLTO_BUILD" == "1" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable LTO_CLANG
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable THINLTO
fi
if [[ "$IS_PGO_COLLECT" == "1" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable AUTOFDO_CLANG
  CORESIGHT_KCONFIG="$SRC_DIR/drivers/hwtracing/coresight/Kconfig"
  if [[ -f "$CORESIGHT_KCONFIG" ]]; then
    for symbol in CORESIGHT CORESIGHT_LINK_AND_SINK_TMC CORESIGHT_SOURCE_ETM4X CORESIGHT_DYNAMIC_REPLICATOR; do
      if grep -Eq "^[[:space:]]*config[[:space:]]+$symbol([[:space:]]|$)" "$CORESIGHT_KCONFIG"; then
        "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable "$symbol"
      fi
    done
  fi
fi
python3 -m py_compile "$WORKSPACE/scripts/apply_android_bpf.py"
python3 "$WORKSPACE/scripts/apply_android_bpf.py" "$SRC_DIR" "$OUT_DIR" "$ARTIFACT_DIR/bpf-android-audit.txt"
grep -qx "result=PASS" "$ARTIFACT_DIR/bpf-android-audit.txt"
if [[ "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH" || "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" ]]; then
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
if [[ "$BUILD_LABEL" == "MEYS-V8.0" || "$BUILD_LABEL" == "MEYS-V8.1" || "$BUILD_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-CPU-COMPILER-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-PGO-COLLECT" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_SUGOV_EXT
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_CONSERVATIVE
fi
if [[ "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-conservative-unlimited-sampling-mt6781" || "$BUILD_PROFILE" == "meys-v12-hmp-hybrid-capacity-freq-isolated-mt6781" || "$BUILD_PROFILE" == "meys-v12-build62-walt-full-mt6781" ]]; then
  "$SRC_DIR/scripts/config" --file "$OUT_DIR/.config" --enable CPU_FREQ_GOV_ONDEMAND
fi
make -C "$SRC_DIR" O="$OUT_DIR" olddefconfig CC=clang LD=ld.lld LLVM=1 LLVM_IAS=1
if [[ "$IS_THINLTO_BUILD" == "1" ]]; then
  grep -qx "CONFIG_LTO_CLANG=y" "$OUT_DIR/.config" || { echo "Clang LTO did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_THINLTO=y" "$OUT_DIR/.config" || { echo "ThinLTO did not survive olddefconfig." >&2; exit 1; }
  grep -qx "CONFIG_LTO=y" "$OUT_DIR/.config" || { echo "LTO core config missing." >&2; exit 1; }
fi
if [[ "$IS_PGO_COLLECT" == "1" ]]; then
  grep -qx "CONFIG_AUTOFDO_CLANG=y" "$OUT_DIR/.config" || { echo "AutoFDO profile collection Kconfig did not survive olddefconfig." >&2; exit 1; }
  {
    echo "autofdo_config=CONFIG_AUTOFDO_CLANG=y"
    echo "thinlto_config=CONFIG_THINLTO=y"
    echo "lto_config=CONFIG_LTO_CLANG=y CONFIG_LTO=y"
    for symbol in CORESIGHT CORESIGHT_LINK_AND_SINK_TMC CORESIGHT_SOURCE_ETM4X CORESIGHT_DYNAMIC_REPLICATOR; do
      if grep -qx "CONFIG_${symbol}=y" "$OUT_DIR/.config"; then
        echo "CONFIG_${symbol}=y"
      else
        echo "CONFIG_${symbol}=not-enabled-or-unavailable"
      fi
    done
  } >> "$ARTIFACT_DIR/autofdo-pgo-audit.txt"
fi
if [[ "$BUILD_LABEL" == "MEYS-V8.0" || "$BUILD_LABEL" == "MEYS-V8.1" || "$BUILD_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-CPU-COMPILER-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-PGO-COLLECT" ]]; then
  grep -qx "CONFIG_CPU_FREQ_GOV_SUGOV_EXT=y" "$OUT_DIR/.config" || { echo "SUGOV_EXT was requested but did not survive olddefconfig." >&2; exit 1; }
fi
if [[ "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH" || "$BUILD_LABEL" == "MEYS-V7.6-XIAOMI-TOUCH-FULL414" || "$BUILD_LABEL" == "MEYS-V7.7-XIAOMI-TOUCH-FULL414" ]]; then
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
if [[ "$BUILD_LABEL" == "MEYS-V8.0" || "$BUILD_LABEL" == "MEYS-V8.1" || "$BUILD_LABEL" == "MEYS-V8.1-A55-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-THINLTO-TEST" || "$BUILD_LABEL" == "MEYS-V8.1-PGO-COLLECT" ]]; then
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
SDCARD_FS_MODE=disabled bash "$WORKSPACE/scripts/configure_hyperos_fs.sh" "$SRC_DIR" "$OUT_DIR"
grep -qx "# CONFIG_SDCARD_FS is not set" "$OUT_DIR/.config" || { echo "SDCardFS must remain disabled in the V7.3 app-data profile." >&2; exit 1; }
python3 "$WORKSPACE/scripts/audit_android_storage.py" "$SRC_DIR" "$OUT_DIR/.config" "$ARTIFACT_DIR/android-storage-audit.txt" fuse
grep -qx "result=PASS" "$ARTIFACT_DIR/android-storage-audit.txt"
grep -qx "CONFIG_QUOTA=y" "$OUT_DIR/.config"
grep -qx "CONFIG_F2FS_FS=y" "$OUT_DIR/.config"
grep -qx "CONFIG_F2FS_FS_XATTR=y" "$OUT_DIR/.config"
grep -qx "CONFIG_F2FS_FS_ENCRYPTION=y" "$OUT_DIR/.config"
grep -q "^result=PASS$" "$ARTIFACT_DIR/storage-projectid-audit.txt"
grep -q "^result=PASS$" "$ARTIFACT_DIR/scheduler-modes-audit.txt"
# Keep the MT6781 GPU PLL implementation at baseline tuning: its verified
# binary DDS/posdiv signature is consumed by apply_gpu_1003.py.
GPU_MAKEFILE="$SRC_DIR/drivers/gpu/mediatek/gpufreq/v1/mt6781/Makefile"
grep -q '^CFLAGS_REMOVE_mtk_gpufreq_plat\.o' "$GPU_MAKEFILE" || printf '\n# Preserve verified MT6781 GPU DDS/posdiv machine-code signature.\nCFLAGS_REMOVE_mtk_gpufreq_plat.o += -O3 -mtune=cortex-a55 -fno-vectorize -fno-slp-vectorize\n' >> "$GPU_MAKEFILE"
grep -Fq 'CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mtune=cortex-a76' "$GPU_MAKEFILE" || printf '%s\n' 'CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mtune=cortex-a76' >> "$GPU_MAKEFILE"
if [[ "$IS_THINLTO_BUILD" == "1" ]]; then
  # Keep the verified GPU PLL object out of LLVM bitcode/LTO as well as CPU tuning.
  grep -Fq 'CFLAGS_REMOVE_mtk_gpufreq_plat.o += -flto=thin' "$GPU_MAKEFILE" || printf '\nCFLAGS_REMOVE_mtk_gpufreq_plat.o += -flto=thin -fvisibility=default -fsplit-lto-unit\n' >> "$GPU_MAKEFILE"
fi
if [[ "$BUILD_LABEL" == "MEYS-V8.1-CPU-STACK-TEST" ]]; then
  # A76-oriented comparative profile; ISA stays at the common ARM64 baseline.
  CPU_KCFLAGS="-O3 -mtune=cortex-a76 -fno-vectorize -fno-slp-vectorize"
else
  CPU_KCFLAGS="-O3 -mtune=cortex-a55 -fno-vectorize -fno-slp-vectorize"
fi
bash "$WORKSPACE/scripts/compiler_stack_audit.sh" "$SRC_DIR" "$TOOLCHAIN_DIR" "$ARTIFACT_DIR/compiler-stack-capability-audit.txt"
if [[ "$IS_THINLTO_BUILD" == "1" ]]; then
  grep -q "^CONFIG_LTO_CLANG=y$" "$OUT_DIR/.config"
  grep -q "^CONFIG_THINLTO=y$" "$OUT_DIR/.config"
  printf "%s\\n" "lto=CONFIG_LTO_CLANG=y" "thinlto=CONFIG_THINLTO=y" "compiler=Clang 23.1.7" "linker=LLD" "cache=enabled by Kbuild --thinlto-cache-dir" "validation=kernel final link and module link must complete; inspect linker logs and ELF sections" > "$ARTIFACT_DIR/thinlto-config-audit.txt"
fi
KCFLAGS="$CPU_KCFLAGS" make -C "$SRC_DIR" -j"$(nproc)" O="$OUT_DIR" CC=clang LD=ld.lld LLVM=1 LLVM_IAS=1 CLANG_TRIPLE=aarch64-linux-gnu- CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_ARM32=arm-linux-gnueabi-
IMAGE="$OUT_DIR/arch/arm64/boot/Image.gz-dtb"
if [[ ! -s "$IMAGE" ]]; then
  echo "Expected output missing or empty: $IMAGE" >&2
  find "$OUT_DIR/arch/arm64/boot" -maxdepth 2 -type f -printf '%p\n' || true
  exit 1
fi
cp "$IMAGE" "$ARTIFACT_DIR/Image.gz-dtb"
if [[ "$IS_PGO_COLLECT" == "1" ]]; then
  test -s "$OUT_DIR/vmlinux" || { echo "Unstripped vmlinux is required for AutoFDO profile generation." >&2; exit 1; }
  "$TOOLCHAIN_DIR/bin/llvm-readelf" -S "$OUT_DIR/vmlinux" | grep -q "\\.debug_line" || { echo "vmlinux is missing DWARF line information needed for AutoFDO." >&2; exit 1; }
  cp "$OUT_DIR/vmlinux" "$ARTIFACT_DIR/vmlinux"
  echo "unstripped_vmlinux=preserved-with-debug-line-info" >> "$ARTIFACT_DIR/autofdo-pgo-audit.txt"
  echo "profile_input=none; collection build only; no PGO profile applied" >> "$ARTIFACT_DIR/autofdo-pgo-audit.txt"
fi
# Apply the verified MT6781 Mali-G57 1003 MHz top-OPP patch to the built image.
python3 -m py_compile "$WORKSPACE/scripts/port_mods.py" "$WORKSPACE/scripts/apply_gpu_1003.py"
if [[ "$IS_THINLTO_BUILD" == "1" ]]; then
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
if [[ "$IS_PGO_COLLECT" == "1" ]]; then
  printf "%s\\n" "optimization_level=-O3" "lto=Clang ThinLTO enabled" "pgo=Clang AutoFDO sample-profile collection stage" "profile_use=not applied; requires a valid device-collected perf/ETM profile" "profile_debug_info=-fdebug-info-for-profiling; filesystem discriminators enabled" "gpu_pll=excluded from AutoFDO object flags to preserve verified DDS/posdiv code" > "$ARTIFACT_DIR/compiler-optimization-audit.txt"
elif [[ "$IS_THINLTO_BUILD" == "1" ]]; then
  printf "%s\\n" "optimization_level=-O3" "lto=Clang ThinLTO enabled through existing Linux 4.19 Kconfig/Kbuild integration" "thinlto=CONFIG_LTO_CLANG=y CONFIG_THINLTO=y" "linker=LLD" "a76_tuning=preserved" "gpu_pll=baseline compiler options preserved" > "$ARTIFACT_DIR/compiler-optimization-audit.txt"
else
printf "%s\\n" "optimization_level=-O3 (experimental override of kernel -O2)" "loop_optimization=Clang O3 loop unrolling and loop transformations; vectorization explicitly disabled to avoid implicit SIMD in kernel code" "inlining=Clang O3 inliner heuristics" "register_allocation=LLVM optimized backend register allocation at O3" "instruction_scheduling=selected CPU tune model from CPU_KCFLAGS" "lto=not enabled; Linux 4.19 tree lacks the required Clang LTO Kbuild integration/configuration" "pgo_autofdo_propeller=not enabled; no instrumented training profile or supported integration in this 4.19 build" "a76_tuning=separate previously boot-tested build; A55 and A76 -mtune flags cannot both control one shared translation unit" "gpu_pll=baseline compiler options preserved for verified DDS/posdiv signature" > "$ARTIFACT_DIR/compiler-optimization-audit.txt"
fi
cp "$OUT_DIR/.config" "$ARTIFACT_DIR/kernel.config"
cp "$OUT_DIR/hyperos-filesystem-audit.txt" "$ARTIFACT_DIR/hyperos-filesystem-audit.txt"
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
  echo "modem_pm=experimental MD1 lifecycle guard on Fleux 4.19 per-HIF DPMAIF/CLDMA; NULL-safe callbacks; skip GATED/WAITING_TO_STOP/INVALID on DPMAIF syscore suspend and DPMAIF/CLDMA resume; allow HS1/HS2/recovery resume; preserve hardware-state gates and restore bodies; no duplicate generic HIF restore; device verification pending"
  echo "gpu_governors=/sys/kernel/gpu; ged default; simple_ondemand,dummy,performance,powersave,userspace,ondemand,conservative,interactive; GED OPP-index policy; native MTK thermal clamps retained"
  echo "gpu_compat=ged_ski ABI gpu_governor(list+write),gpu_min_clock,gpu_max_clock; read-only gpu_model=Mali-G57 MC2,gpu_freq_table(MHz),gpu_busy,gpu_clock; thresholds exposed; MHz interface with native OPP conversion"
  echo "gpu_overclock=MT6781 Mali-G57 MC2 top four OPPs 1003/1002/1001/1000 MHz; 1003 MHz voltage 93125 and VSRAM 103125; Fleux V6+ native DDS/posdiv verified; no legacy DDS patch"
  echo "fuse_passthrough=Android FUSE writeback/cache-coherency backport for Linux 4.19"
  echo "android_data_private=VFS + fscrypt + EXT4/F2FS ACL/xattr/encryption paths source-audited"
  echo "android_data_shared=FUSE passthrough retained; SDCardFS disabled; Android/data and Android/obb require device runtime validation"
  echo "eevdf=Linux 6.18 semantic backport layer 1; DELAY_DEQUEUE and DELAY_ZERO not implemented"
  if [[ -f "$ARTIFACT_DIR/xiaomi-touch-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/xiaomi-touch-audit.txt"; fi
  echo "kernel_version=4.19.325${LOCALVERSION}"
  if [[ "$BUILD_PROFILE" == "meys-v12-capacity-margin-0" ]]; then
    echo "capacity_margin=0 in scheduler variable and MTK fits_capacity helper; capacity-based misfit/overutilized thresholds disabled"
  fi
  echo "capacity_margin=1280 stock default in EAS capacity_margin, MTK fits_capacity, and Fleur HMP native capacity guard"
  echo "cgroup_v2=source-verified core, CPU, CPUSET, IO, memory and PID interfaces; see cgroup-interface-audit.txt"
  echo "cpuset_v2_runtime=explicit helper included as cpuset_v2.sh; supports status, enable, create, set, attach, show and remove; no boot-time changes"
  echo "scheduler_modes=Fleur 4.14 native HMP + existing Fleux EAS; runtime selector supports HMP/EAS/Hybrid"
  echo "android_ebpf=Linux 4.19 native BPF syscall, cgroup BPF, ARM64 JIT, netfilter/classifier, UDP diagnostics, perf/kprobe tracing and stream parser; see bpf-android-audit.txt"
  echo "android_ebpf_rom_dependency=bpfloader, ELF objects, bpffs pinning and SELinux policy remain ROM-side; kernel-only build cannot guarantee ROM userspace compatibility"
  if [[ -f "$ARTIFACT_DIR/vsmt-audit.txt" ]]; then cat "$ARTIFACT_DIR/vsmt-audit.txt"; fi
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
  echo "fs_414_port=Fleur Xiaomi 4.14.186 reference; additive import of missing filesystem files only; existing 4.19 VFS/F2FS/ext4 files preserved"
  echo "fs_414_audit=fs-414-port-audit.txt"
  echo "fs_414_reference=MiCode fleur-s-oss 4.14.186"
  echo "f2fs_projectid=unmodified Xiaomi sea-t-oss 4.19.191 native F2FS project-ID implementation"
  echo "f2fs_project_quota=real quota transfer and inode persistence; requires on-disk EXTRA_ATTR and PRJQUOTA"
  echo "android13_mediaprovider_bridge=not built or included in this kernel-only stability test"
  if [[ "$IS_PGO_COLLECT" == "1" ]]; then
    grep -q '^profile_input=none; collection build only; no PGO profile applied
  echo "toolchain=kernel.org LLVM/Clang 23.1.7 x86_64"
  echo "compiler=$CLANG_VERSION"
  echo "kernel_image=Image.gz-dtb"
  echo "flashable_zip=AnyKernel3"
  echo "build_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo
  if [[ -f "$ARTIFACT_DIR/capacity-margin-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/capacity-margin-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then echo "schedutil_static_capacity_audit=schedutil-static-capacity-audit.txt"; fi
  if [[ "$IS_PGO_COLLECT" == "1" ]]; then sha256sum "$ARTIFACT_DIR/autofdo-pgo-audit.txt" "$ARTIFACT_DIR/vmlinux"; fi
  sha256sum "$ARTIFACT_DIR/a55-compiler-tuning-audit.txt" "$ARTIFACT_DIR/compiler-optimization-audit.txt" "$ARTIFACT_DIR/bpf-android-audit.txt" "$ARTIFACT_DIR/Image.gz-dtb" "$ARTIFACT_DIR/cpuidle-tuning-audit.txt" "$ARTIFACT_DIR/gpu-oc-1003-audit.txt" "$ARTIFACT_DIR/kernel.config" "$ARTIFACT_DIR/hmp-hybrid-source.patch" "$ARTIFACT_DIR/storage-projectid-audit.txt" "$ARTIFACT_DIR/scheduler-modes-audit.txt" "$ARTIFACT_DIR/official-4.19.191-fs-mount-audit.txt" "$ARTIFACT_DIR/android-storage-audit.txt" "$ARTIFACT_DIR/modem-pm-audit.txt" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt" "$ARTIFACT_DIR/eevdf-layer1-audit.txt" "$ARTIFACT_DIR/eevdf-audit.txt" "$ARTIFACT_DIR/fs-414-port-audit.txt" "$ARTIFACT_DIR/debug-archive.md" "$ARTIFACT_DIR/cgroup-interface-audit.txt" "$ARTIFACT_DIR/check-cgroup-runtime.sh" "$ARTIFACT_DIR/cpuset_v2.sh" "$ARTIFACT_DIR/cpuset-v2-runtime.md"
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/conservative-governor-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/conservative-governor-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/walt-demand-engine-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/walt-demand-engine-audit.txt" "$ARTIFACT_DIR/walt-controls-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/waltgov-mt6781-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/waltgov-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/sugov-ext-audit.txt" ]]; then
    echo "cpufreq_sugov_ext=independent MTK-aware schedutil clone; preserves policy masks, IOWAIT, fast/deferred switch, native nonlinear OPP mapping and EAS callback; target_load default 80 range 1..100; schedutil remains default"
    echo "sugov_ext_audits=sugov-ext-patch-audit.txt;sugov-ext-audit.txt"
    sha256sum "$ARTIFACT_DIR/sugov-ext-patch-audit.txt" "$ARTIFACT_DIR/sugov-ext-audit.txt"
  fi
} | tee "$ARTIFACT_DIR/build-manifest.txt"
echo "Build completed; outputs are in $ARTIFACT_DIR"
 "$ARTIFACT_DIR/autofdo-pgo-audit.txt"
    echo "profile_collection=Clang AutoFDO; this image is not profile-optimized"
    echo "compiler_optimization=Clang ThinLTO + AutoFDO profile collection; no profile applied yet; see autofdo-pgo-audit.txt"
  else
    echo "compiler_optimization=experimental -O3; loop unrolling/inlining/register allocation; vectorization disabled; see compiler-optimization-audit.txt"
  fi
  echo "toolchain=kernel.org LLVM/Clang 23.1.7 x86_64"
  echo "compiler=$CLANG_VERSION"
  echo "kernel_image=Image.gz-dtb"
  echo "flashable_zip=AnyKernel3"
  echo "build_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo
  if [[ -f "$ARTIFACT_DIR/capacity-margin-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/capacity-margin-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then echo "schedutil_static_capacity_audit=schedutil-static-capacity-audit.txt"; fi
  if [[ "$IS_PGO_COLLECT" == "1" ]]; then sha256sum "$ARTIFACT_DIR/autofdo-pgo-audit.txt" "$ARTIFACT_DIR/vmlinux"; fi
  sha256sum "$ARTIFACT_DIR/a55-compiler-tuning-audit.txt" "$ARTIFACT_DIR/compiler-optimization-audit.txt" "$ARTIFACT_DIR/bpf-android-audit.txt" "$ARTIFACT_DIR/Image.gz-dtb" "$ARTIFACT_DIR/cpuidle-tuning-audit.txt" "$ARTIFACT_DIR/gpu-oc-1003-audit.txt" "$ARTIFACT_DIR/kernel.config" "$ARTIFACT_DIR/hmp-hybrid-source.patch" "$ARTIFACT_DIR/storage-projectid-audit.txt" "$ARTIFACT_DIR/scheduler-modes-audit.txt" "$ARTIFACT_DIR/official-4.19.191-fs-mount-audit.txt" "$ARTIFACT_DIR/android-storage-audit.txt" "$ARTIFACT_DIR/modem-pm-audit.txt" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt" "$ARTIFACT_DIR/eevdf-layer1-audit.txt" "$ARTIFACT_DIR/eevdf-audit.txt" "$ARTIFACT_DIR/fs-414-port-audit.txt" "$ARTIFACT_DIR/debug-archive.md" "$ARTIFACT_DIR/cgroup-interface-audit.txt" "$ARTIFACT_DIR/check-cgroup-runtime.sh" "$ARTIFACT_DIR/cpuset_v2.sh" "$ARTIFACT_DIR/cpuset-v2-runtime.md"
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/conservative-governor-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/conservative-governor-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/walt-demand-engine-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/walt-demand-engine-audit.txt" "$ARTIFACT_DIR/walt-controls-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/waltgov-mt6781-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/waltgov-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/sugov-ext-audit.txt" ]]; then
    echo "cpufreq_sugov_ext=independent MTK-aware schedutil clone; preserves policy masks, IOWAIT, fast/deferred switch, native nonlinear OPP mapping and EAS callback; target_load default 80 range 1..100; schedutil remains default"
    echo "sugov_ext_audits=sugov-ext-patch-audit.txt;sugov-ext-audit.txt"
    sha256sum "$ARTIFACT_DIR/sugov-ext-patch-audit.txt" "$ARTIFACT_DIR/sugov-ext-audit.txt"
  fi
} | tee "$ARTIFACT_DIR/build-manifest.txt"
echo "Build completed; outputs are in $ARTIFACT_DIR"
 "$ARTIFACT_DIR/autofdo-pgo-audit.txt"
    echo "profile_collection=Clang AutoFDO; this image is not profile-optimized"
    echo "compiler_optimization=Clang ThinLTO + AutoFDO profile collection; no profile applied yet; see autofdo-pgo-audit.txt"
  else
    echo "compiler_optimization=experimental -O3; loop unrolling/inlining/register allocation; vectorization disabled; see compiler-optimization-audit.txt"
  fi
  echo "toolchain=kernel.org LLVM/Clang 23.1.7 x86_64"
  echo "compiler=$CLANG_VERSION"
  echo "kernel_image=Image.gz-dtb"
  echo "flashable_zip=AnyKernel3"
  echo "build_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo
  if [[ -f "$ARTIFACT_DIR/capacity-margin-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/capacity-margin-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then echo "schedutil_static_capacity_audit=schedutil-static-capacity-audit.txt"; fi
  if [[ "$IS_PGO_COLLECT" == "1" ]]; then sha256sum "$ARTIFACT_DIR/autofdo-pgo-audit.txt" "$ARTIFACT_DIR/vmlinux"; fi
  sha256sum "$ARTIFACT_DIR/a55-compiler-tuning-audit.txt" "$ARTIFACT_DIR/compiler-optimization-audit.txt" "$ARTIFACT_DIR/bpf-android-audit.txt" "$ARTIFACT_DIR/Image.gz-dtb" "$ARTIFACT_DIR/cpuidle-tuning-audit.txt" "$ARTIFACT_DIR/gpu-oc-1003-audit.txt" "$ARTIFACT_DIR/kernel.config" "$ARTIFACT_DIR/hmp-hybrid-source.patch" "$ARTIFACT_DIR/storage-projectid-audit.txt" "$ARTIFACT_DIR/scheduler-modes-audit.txt" "$ARTIFACT_DIR/official-4.19.191-fs-mount-audit.txt" "$ARTIFACT_DIR/android-storage-audit.txt" "$ARTIFACT_DIR/modem-pm-audit.txt" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt" "$ARTIFACT_DIR/eevdf-layer1-audit.txt" "$ARTIFACT_DIR/eevdf-audit.txt" "$ARTIFACT_DIR/fs-414-port-audit.txt" "$ARTIFACT_DIR/debug-archive.md" "$ARTIFACT_DIR/cgroup-interface-audit.txt" "$ARTIFACT_DIR/check-cgroup-runtime.sh" "$ARTIFACT_DIR/cpuset_v2.sh" "$ARTIFACT_DIR/cpuset-v2-runtime.md"
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/conservative-governor-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/conservative-governor-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/walt-demand-engine-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/walt-demand-engine-audit.txt" "$ARTIFACT_DIR/walt-controls-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/waltgov-mt6781-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/waltgov-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/sugov-ext-audit.txt" ]]; then
    echo "cpufreq_sugov_ext=independent MTK-aware schedutil clone; preserves policy masks, IOWAIT, fast/deferred switch, native nonlinear OPP mapping and EAS callback; target_load default 80 range 1..100; schedutil remains default"
    echo "sugov_ext_audits=sugov-ext-patch-audit.txt;sugov-ext-audit.txt"
    sha256sum "$ARTIFACT_DIR/sugov-ext-patch-audit.txt" "$ARTIFACT_DIR/sugov-ext-audit.txt"
  fi
} | tee "$ARTIFACT_DIR/build-manifest.txt"
echo "Build completed; outputs are in $ARTIFACT_DIR"
 "$ARTIFACT_DIR/autofdo-pgo-audit.txt"
    echo "profile_collection=Clang AutoFDO; this image is not profile-optimized"
    echo "compiler_optimization=Clang ThinLTO + AutoFDO profile collection; no profile applied yet; see autofdo-pgo-audit.txt"
  else
    echo "compiler_optimization=experimental -O3; loop unrolling/inlining/register allocation; vectorization disabled; see compiler-optimization-audit.txt"
  fi
  echo "toolchain=kernel.org LLVM/Clang 23.1.7 x86_64"
  echo "compiler=$CLANG_VERSION"
  echo "kernel_image=Image.gz-dtb"
  echo "flashable_zip=AnyKernel3"
  echo "build_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo
  if [[ -f "$ARTIFACT_DIR/capacity-margin-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/capacity-margin-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then echo "schedutil_static_capacity_audit=schedutil-static-capacity-audit.txt"; fi
  if [[ "$IS_PGO_COLLECT" == "1" ]]; then sha256sum "$ARTIFACT_DIR/autofdo-pgo-audit.txt" "$ARTIFACT_DIR/vmlinux"; fi
  sha256sum "$ARTIFACT_DIR/a55-compiler-tuning-audit.txt" "$ARTIFACT_DIR/compiler-optimization-audit.txt" "$ARTIFACT_DIR/bpf-android-audit.txt" "$ARTIFACT_DIR/Image.gz-dtb" "$ARTIFACT_DIR/cpuidle-tuning-audit.txt" "$ARTIFACT_DIR/gpu-oc-1003-audit.txt" "$ARTIFACT_DIR/kernel.config" "$ARTIFACT_DIR/hmp-hybrid-source.patch" "$ARTIFACT_DIR/storage-projectid-audit.txt" "$ARTIFACT_DIR/scheduler-modes-audit.txt" "$ARTIFACT_DIR/official-4.19.191-fs-mount-audit.txt" "$ARTIFACT_DIR/android-storage-audit.txt" "$ARTIFACT_DIR/modem-pm-audit.txt" "$ARTIFACT_DIR/fuse-passthrough-cache-audit.txt" "$ARTIFACT_DIR/eevdf-layer1-audit.txt" "$ARTIFACT_DIR/eevdf-audit.txt" "$ARTIFACT_DIR/fs-414-port-audit.txt" "$ARTIFACT_DIR/debug-archive.md" "$ARTIFACT_DIR/cgroup-interface-audit.txt" "$ARTIFACT_DIR/check-cgroup-runtime.sh" "$ARTIFACT_DIR/cpuset_v2.sh" "$ARTIFACT_DIR/cpuset-v2-runtime.md"
  if [[ -f "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/schedutil-static-capacity-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/xiaomi-touch-full414-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/conservative-governor-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/conservative-governor-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/dbs-sampling-rate-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/walt-demand-engine-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/walt-demand-engine-audit.txt" "$ARTIFACT_DIR/walt-controls-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/waltgov-mt6781-audit.txt" ]]; then sha256sum "$ARTIFACT_DIR/waltgov-mt6781-audit.txt"; fi
  if [[ -f "$ARTIFACT_DIR/sugov-ext-audit.txt" ]]; then
    echo "cpufreq_sugov_ext=independent MTK-aware schedutil clone; preserves policy masks, IOWAIT, fast/deferred switch, native nonlinear OPP mapping and EAS callback; target_load default 80 range 1..100; schedutil remains default"
    echo "sugov_ext_audits=sugov-ext-patch-audit.txt;sugov-ext-audit.txt"
    sha256sum "$ARTIFACT_DIR/sugov-ext-patch-audit.txt" "$ARTIFACT_DIR/sugov-ext-audit.txt"
  fi
} | tee "$ARTIFACT_DIR/build-manifest.txt"
echo "Build completed; outputs are in $ARTIFACT_DIR"
