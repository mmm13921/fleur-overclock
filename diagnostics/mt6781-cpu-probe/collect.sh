#!/system/bin/sh
# Read-only diagnostic collector for Redmi Note 11S 4G / MT6781.
# Intentionally does not write to sysfs, procfs controls, PMIC, CSRAM or SSPM.
OUT=/data/adb/MEYS-MT6781-DIAG
mkdir -p "$OUT"
REPORT="$OUT/report.txt"
exec > "$REPORT" 2>&1
echo "MEYS MT6781 CPU DIAGNOSTIC"
date 2>/dev/null
echo "===== IDENTITY ====="
for p in ro.product.device ro.product.model ro.board.platform ro.hardware ro.build.version.release ro.build.version.sdk ro.build.fingerprint ro.boot.hardware; do
  echo "$p=$(getprop "$p")"
done
echo "uname=$(uname -a)"
echo "===== CPU TOPOLOGY / CAPACITY ====="
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  [ -d "$c" ] || continue
  n=${c##*cpu}
  echo "-- cpu$n"
  for f in online cpu_capacity topology/cluster_id topology/core_id topology/physical_package_id cpufreq/cpuinfo_min_freq cpufreq/cpuinfo_max_freq cpufreq/scaling_min_freq cpufreq/scaling_max_freq cpufreq/scaling_cur_freq cpufreq/scaling_governor; do
    [ -r "$c/$f" ] && echo "$f=$(cat "$c/$f" 2>/dev/null)"
  done
done
echo "===== CPUFREQ POLICIES ====="
for p in /sys/devices/system/cpu/cpufreq/policy*; do
  [ -d "$p" ] || continue
  echo "-- $p"
  for f in affected_cpus related_cpus scaling_driver scaling_governor scaling_available_frequencies cpuinfo_min_freq cpuinfo_max_freq scaling_min_freq scaling_max_freq scaling_cur_freq; do
    [ -r "$p/$f" ] && echo "$f=$(cat "$p/$f" 2>/dev/null)"
  done
done
echo "===== MTK CPUFREQ PROCFS ====="
for p in /proc/cpufreq /proc/cpufreq/* /proc/cpufreq/*/*; do
  [ -f "$p" ] || continue
  echo "-- $p"
  case "$p" in *freq*|*volt*|*opp*|*dvfs*) cat "$p" 2>/dev/null;; esac
done
echo "===== EEM INTERFACES (READ ONLY) ====="
for p in /proc/eem /proc/eem/* /proc/eem/*/* /sys/kernel/debug/mtk_eem /sys/kernel/debug/mtk_eem/*; do
  [ -e "$p" ] || continue
  if [ -f "$p" ] && [ -r "$p" ]; then
    echo "-- $p"
    head -n 120 "$p" 2>/dev/null
  elif [ -d "$p" ]; then
    echo "-- DIR $p"
    ls -la "$p" 2>/dev/null
  fi
done
echo "===== SSPM / DVFS / HVFS NODES ====="
for root in /sys/devices/platform /sys/bus/platform/devices /sys/kernel/debug /proc; do
  [ -d "$root" ] || continue
  find "$root" -maxdepth 4 \( -iname '*sspm*' -o -iname '*hvfs*' -o -iname '*dvfs*' -o -iname '*eem*' -o -iname '*cpufreq*' \) -print 2>/dev/null | head -n 300
done
echo "===== IOMEM (ADDRESS MAP ONLY) ====="
[ -r /proc/iomem ] && cat /proc/iomem
echo "===== KALLSYMS RELEVANT SYMBOLS ====="
if [ -r /proc/kallsyms ]; then
  grep -Ei 'cpu_dvfs|cpufreq|eem|sspm|hvfs|dvfs|csram|opp' /proc/kallsyms | head -n 500
fi
echo "===== DEVICE TREE RELEVANT NODES ====="
DT=/proc/device-tree
if [ -d "$DT" ]; then
  find "$DT" -maxdepth 5 \( -iname '*cpu*' -o -iname '*dvfs*' -o -iname '*sspm*' -o -iname '*eem*' -o -iname '*hvfs*' \) -print 2>/dev/null | head -n 300
  for f in "$DT"/compatible "$DT"/model; do
    [ -r "$f" ] && { echo "-- $f"; tr '\000' ' ' < "$f"; echo; }
  done
fi
echo "===== THERMAL / POWER SNAPSHOT ====="
for z in /sys/class/thermal/thermal_zone*; do
  [ -d "$z" ] || continue
  echo "-- $z"
  for f in type temp mode policy; do [ -r "$z/$f" ] && echo "$f=$(cat "$z/$f" 2>/dev/null)"; done
done
echo "===== BOOT CONFIG FLAGS ====="
for f in /proc/cmdline /proc/version /proc/modules; do
  [ -r "$f" ] && { echo "-- $f"; cat "$f"; }
done
echo "===== DMESG FILTERED ====="
dmesg 2>/dev/null | grep -Ei 'mt6781|mtk|cpufreq|dvfs|sspm|eem|hvfs|csram|opp|pll|ppm|thermal|dram' | tail -n 2500
echo "===== END ====="
sync
cp "$REPORT" /sdcard/Download/MEYS-MT6781-DIAG-report.txt 2>/dev/null && echo "Copied to /sdcard/Download/MEYS-MT6781-DIAG-report.txt" >> "$OUT/service.log"
echo "Report: $REPORT"
