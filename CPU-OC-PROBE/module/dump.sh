#!/system/bin/sh
OUT="${1:-/sdcard/MT6781_CPUOC_PROBE/report.txt}"
mkdir -p "${OUT%/*}"
exec > "$OUT" 2>&1
echo "MT6781 CPU OC PROBE v0.1.0"
echo "MODE=READ_ONLY"
echo "DATE=$(date 2>/dev/null)"
echo
section() { echo; echo "===== $* ====="; }
readfile() { [ -r "$1" ] && { echo "--- $1"; cat "$1" 2>/dev/null; }; }
section "DEVICE AND KERNEL"
echo "uname=$(uname -a)"
for p in ro.product.device ro.product.model ro.board.platform ro.hardware ro.build.version.release ro.build.version.sdk ro.boot.hardware; do
  echo "$p=$(getprop "$p")"
done
readfile /proc/version
readfile /proc/cpuinfo
readfile /proc/meminfo
section "CPU TOPOLOGY"
for c in /sys/devices/system/cpu/cpu[0-9]*; do
  [ -d "$c" ] || continue
  n=${c##*cpu}
  echo "CPU$n"
  for f in online topology/cluster_id topology/core_id topology/physical_package_id cpu_capacity cpufreq/cpuinfo_min_freq cpufreq/cpuinfo_max_freq; do
    [ -r "$c/$f" ] && echo "  $f=$(cat "$c/$f" 2>/dev/null)"
  done
done
section "CPUFREQ POLICIES"
for p in /sys/devices/system/cpu/cpufreq/policy*; do
  [ -d "$p" ] || continue
  echo "--- $p"
  for f in related_cpus affected_cpus scaling_driver scaling_governor scaling_available_governors scaling_min_freq scaling_max_freq cpuinfo_min_freq cpuinfo_max_freq cpuinfo_transition_latency scaling_available_frequencies stats/time_in_state; do
    [ -r "$p/$f" ] && { echo "[$f]"; cat "$p/$f" 2>/dev/null; }
  done
done
section "MEDIATEK CPUFREQ PROCFS"
for f in /proc/cpufreq/MT_CPU_DVFS_L/cpufreq_freq /proc/cpufreq/MT_CPU_DVFS_L/cpufreq_volt /proc/cpufreq/MT_CPU_DVFS_L/cpufreq_oppidx /proc/cpufreq/MT_CPU_DVFS_LL/cpufreq_freq /proc/cpufreq/MT_CPU_DVFS_LL/cpufreq_volt /proc/cpufreq/MT_CPU_DVFS_LL/cpufreq_oppidx /proc/cpufreq/MT_CPU_DVFS_B/cpufreq_freq /proc/cpufreq/MT_CPU_DVFS_B/cpufreq_volt; do
  readfile "$f"
done
section "EEM INTERFACES"
for d in /proc/eem/* /sys/kernel/debug/mtk_eem/*; do
  [ -e "$d" ] || continue
  echo "--- $d"
  for f in "$d"/eem_status "$d"/eem_cur_volt "$d"/eem_volt "$d"/eem_offset "$d"/eem_setmargin "$d"/detector "$d"/status; do
    [ -r "$f" ] && { echo "[$f]"; cat "$f" 2>/dev/null; }
  done
done
section "POWER / SSPM / HVFS INTERFACES"
for d in /proc/sspm /proc/mtk_sspm /sys/kernel/debug/sspm /sys/kernel/debug/cpuhvfs /proc/cpuhvfs /sys/kernel/debug/mtk_cpufreq; do
  [ -e "$d" ] && { echo "FOUND $d"; ls -la "$d" 2>/dev/null; }
done
for f in /sys/kernel/debug/clk/clk_summary /sys/kernel/debug/mtk_power_gs; do readfile "$f"; done
section "THERMAL"
for z in /sys/class/thermal/thermal_zone*; do
  [ -d "$z" ] || continue
  echo "$z type=$(cat "$z/type" 2>/dev/null) temp=$(cat "$z/temp" 2>/dev/null)"
done
section "DEVICE TREE COMPATIBLE"
readfile /proc/device-tree/compatible
section "KERNEL SYMBOL PRESENCE (ADDRESSES REDACTED)"
if [ -r /proc/kallsyms ]; then
  for s in cpu_dvfs cpuhvfs sspm eem; do
    n=$(grep -c "[[:space:]]$s" /proc/kallsyms 2>/dev/null)
    echo "$s symbol_matches=$n"
  done
  echo "kptr_restrict=$(cat /proc/sys/kernel/kptr_restrict 2>/dev/null)"
else
  echo "kallsyms unavailable"
fi
section "RELEVANT KERNEL LOGS"
dmesg 2>/dev/null | grep -iE 'mtk.?cpufreq|cpuhvfs|sspm|eem|dvfs|opp|pll|mt6781|thermal|ppm' | tail -n 250
section "IMPORTANT LIMITATION"
echo "This report does not read physical CSRAM or modify any OPP."
echo "No frequency, voltage, EEM margin, PPM, SSPM, PLL or thermal setting was written."
echo "CSRAM layout and SSPM table format must be verified before a separate kernel probe or OC module is built."
echo "END"
