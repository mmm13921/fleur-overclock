#!/system/bin/sh
# Read-only runtime check for MEYS V8.9: stock Fleux V13 EAS + selectable WALT governor.
set -u
PASS=0
WARN=0
FAIL=0
say() { printf '%s\n' "$*"; }
check_file() {
  label="$1"; path="$2"
  if [ -r "$path" ]; then
    value=$(cat "$path" 2>/dev/null | tr '\n' ' ')
    say "PASS | $label | $value"
    PASS=$((PASS + 1))
  else
    say "WARN | $label | missing: $path"
    WARN=$((WARN + 1))
  fi
}
say "=== MEYS V8.9 Fleux V13 EAS / WALT governor check (read-only) ==="
KREL=$(uname -r 2>/dev/null)
say "kernel_release=$KREL"
case "$KREL" in
  *4.19.325-Meys-V8.9*) say "PASS | expected MEYS V8.9 kernel"; PASS=$((PASS + 1));;
  *) say "WARN | kernel release does not match MEYS V8.9"; WARN=$((WARN + 1));;
esac

check_file sched_energy_aware /proc/sys/kernel/sched_energy_aware
check_file sched_capacity_margin /proc/sys/kernel/sched_capacity_margin
check_file EEVDF_base_slice /proc/sys/kernel/sched_base_slice
for n in sched_eevdf_place_lag sched_eevdf_place_deadline_initial sched_eevdf_place_rel_deadline sched_eevdf_run_to_parity sched_eevdf_preempt_short; do
  check_file "$n" "/proc/sys/kernel/$n"
done

for n in sched_cpu_mode sched_vsmt_ratio sched_vcore_enable; do
  p="/proc/sys/kernel/$n"
  if [ -e "$p" ]; then say "FAIL | removed scheduler selector unexpectedly exists | $n"; FAIL=$((FAIL + 1)); else say "PASS | removed scheduler selector absent | $n"; PASS=$((PASS + 1)); fi
done

say "=== CPUFreq policies ==="
FOUND_POLICY=0
for p in /sys/devices/system/cpu/cpufreq/policy*; do
  [ -d "$p" ] || continue
  FOUND_POLICY=1
  say "policy=$(basename "$p")"
  check_file "scaling_governor $(basename "$p")" "$p/scaling_governor"
  check_file "scaling_available_governors $(basename "$p")" "$p/scaling_available_governors"
  check_file "related_cpus $(basename "$p")" "$p/related_cpus"
  if [ -r "$p/scaling_available_governors" ]; then
    governors=$(cat "$p/scaling_available_governors" 2>/dev/null)
    case " $governors " in *" walt "*) say "PASS | WALT governor selectable | $(basename "$p")"; PASS=$((PASS + 1));;
      *) say "FAIL | WALT governor unavailable | $(basename "$p")"; FAIL=$((FAIL + 1));; esac
    case " $governors " in *" schedutil "*) say "PASS | schedutil fallback available | $(basename "$p")"; PASS=$((PASS + 1));;
      *) say "WARN | schedutil governor unavailable | $(basename "$p")"; WARN=$((WARN + 1));; esac
  fi
  if [ -d "$p/walt" ]; then
    check_file "walt hispeed_load $(basename "$p")" "$p/walt/hispeed_load"
    check_file "walt hispeed_freq $(basename "$p")" "$p/walt/hispeed_freq"
    check_file "walt boost $(basename "$p")" "$p/walt/boost"
    check_file "walt wakeup_boost $(basename "$p")" "$p/walt/wakeup_boost"
    check_file "walt wakeup_boost_duration_us $(basename "$p")" "$p/walt/wakeup_boost_duration_us"
    for pair in "hispeed_load:90" "hispeed_freq:0" "boost:0" "wakeup_boost:0" "wakeup_boost_duration_us:0"; do
      name=${pair%%:*}; expected=${pair#*:}; value=$(cat "$p/walt/$name" 2>/dev/null || echo missing)
      if [ "$value" = "$expected" ]; then say "PASS | $name default=$expected"; PASS=$((PASS + 1)); else say "WARN | $name expected=$expected got=$value"; WARN=$((WARN + 1)); fi
    done
  else
    say "WARN | WALT governor tunables directory missing for $(basename "$p")"
    WARN=$((WARN + 1))
  fi
done
if [ "$FOUND_POLICY" -eq 0 ]; then say "WARN | no CPUFreq policy directories found"; WARN=$((WARN + 1)); fi

say "=== Build config availability ==="
if [ -r /proc/config.gz ]; then
  CONFIG=$(zcat /proc/config.gz 2>/dev/null)
  for c in CONFIG_ENERGY_MODEL CONFIG_CPU_FREQ_GOV_WALT CONFIG_CPU_FREQ_GOV_SCHEDUTIL CONFIG_CPU_FREQ_DEFAULT_GOV_SCHEDUTIL; do
    if printf '%s\n' "$CONFIG" | grep -q "^$c=y$"; then say "PASS | $c=y"; PASS=$((PASS + 1)); else say "FAIL | $c not enabled"; FAIL=$((FAIL + 1)); fi
  done
  for c in CONFIG_SCHED_WALT CONFIG_SCHED_HMP CONFIG_SCHED_HMP_PLUS CONFIG_CPU_FREQ_DEFAULT_GOV_WALT; do
    if printf '%s\n' "$CONFIG" | grep -q "^$c=y$"; then say "FAIL | forbidden option enabled | $c"; FAIL=$((FAIL + 1)); else say "PASS | disabled | $c"; PASS=$((PASS + 1)); fi
  done
else
  say "WARN | /proc/config.gz unavailable; config checks skipped"
  WARN=$((WARN + 1))
fi
say "=== Summary ==="
say "PASS=$PASS WARN=$WARN FAIL=$FAIL"
say "Read-only: no sysctls, governors, CPU masks, thermal limits, or filesystem settings are changed."
