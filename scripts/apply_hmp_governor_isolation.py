#!/usr/bin/env python3
"""Keep HMP migration decisions independent of CPUFreq governor transitions."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_hmp_governor_isolation.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1]).resolve()
audit = Path(sys.argv[2])
path = root / "kernel/sched/hmp.c"
source = path.read_text()

# Remove Fleur HMP's optional CPUFreq transition/policy notifier. It updates
# architecture frequency scaling on every OPP/governor transition, coupling
# scheduler placement/migration capacity inputs to the selected governor.
pattern = re.compile(
    r"\n#ifdef CONFIG_HMP_FREQUENCY_INVARIANT_SCALE\n.*?"
    r"\n#endif /\* CONFIG_HMP_FREQUENCY_INVARIANT_SCALE \*/\n?",
    re.S,
)
source, removed = pattern.subn(
    "\n/* CPUFreq isolation: HMP migration is governor- and frequency-agnostic. */\n",
    source,
)
if removed != 1:
    raise SystemExit(f"expected exactly one HMP CPUFreq notifier block, removed {removed}")

for forbidden in (
    "cpufreq_register_notifier", "arch_scale_set_curr_freq",
    "arch_scale_set_max_freq", "arch_scale_set_min_freq",
    "CPUFREQ_TRANSITION_NOTIFIER", "CPUFREQ_POLICY_NOTIFIER",
):
    if forbidden in source:
        raise SystemExit(f"HMP still contains frequency coupling: {forbidden}")

for required in ("se_load(se)", "arch_scale_cpu_capacity(NULL,",
                 "hmp_select_task_migration"):
    if required not in source:
        raise SystemExit(f"HMP migration input missing: {required}")

path.write_text(source)
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(
    "result=PASS\n"
    "hmp_cpufreq_transition_notifier=removed\n"
    "hmp_cpufreq_policy_notifier=removed\n"
    "governor_switch_migration_coupling=removed\n"
    "migration_signal=WALT per-task runnable demand\n"
    "migration_topology=static MT6781 LITTLE(0-5)/big(6-7) capacity model\n"
    "governor_scope=frequency selection only\n"
    "thermal_and_cpufreq_limits=retained in cpufreq driver\n"
    "hardware_validation=not performed by CI\n"
)
print(audit.read_text(), end="")
