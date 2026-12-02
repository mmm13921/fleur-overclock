#!/usr/bin/env python3
"""Share the live EAS capacity margin with HMP and fall back to HMP when EAS is inactive."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_capacity_margin_governor_independent.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1]).resolve()
audit = Path(sys.argv[2])

def one_file(relative):
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"required scheduler source missing: {relative}")
    return path

def function_region(source, pattern, label):
    match = re.search(pattern, source, re.M)
    if not match:
        raise SystemExit(f"{label}: function not found")
    brace = source.find("{", match.end())
    if brace < 0:
        raise SystemExit(f"{label}: opening brace not found")
    depth = 0
    for pos in range(brace, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                return match.start(), pos + 1
    raise SystemExit(f"{label}: closing brace not found")

topology_path = one_file("kernel/sched/topology.c")
topology = topology_path.read_text()
if "gov != &schedutil_gov" not in topology or "Disabling EAS, schedutil is mandatory" not in topology:
    raise SystemExit("EAS schedutil safety gate missing or changed; refusing to alter fallback semantics")
cpufreq = one_file("drivers/cpufreq/cpufreq.c").read_text()
if "sched_cpufreq_governor_change(policy, old_gov);" not in cpufreq:
    raise SystemExit("existing cpufreq governor-change callback missing")
sugov = one_file("kernel/sched/cpufreq_schedutil.c").read_text()
if "void sched_cpufreq_governor_change(" not in sugov or "schedule_work(&rebuild_sd_work);" not in sugov:
    raise SystemExit("existing scheduler-domain rebuild work missing")

fair = one_file("kernel/sched/fair.c").read_text()
if "READ_ONCE(capacity_margin)" not in fair:
    raise SystemExit("EAS fits_capacity() is not using the live capacity margin")

hmp_c_path = one_file("kernel/sched/hmp.c")
hmp_c = hmp_c_path.read_text()
macro = re.compile(r"(?m)^[ \t]*#define[ \t]+HMP_CAPACITY_MARGIN[ \t]+1280[ \t]*$")
hmp_c, margin_count = macro.subn("#define HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)", hmp_c)
if margin_count != 1:
    raise SystemExit(f"expected one stock HMP_CAPACITY_MARGIN=1280, found {margin_count}")
hmp_c_path.write_text(hmp_c)

# Apply the same live margin to both migration directions. The original
# Fleur HMP code guarded big-CPU spare capacity, but its little-CPU
# down-migration affordability check ignored capacity_margin entirely.
old_slow_afford = (
    "#define hmp_task_slow_cpu_afford(L, se) " + "\\\n"
    "\t(L->acap > 0 && L->acap >= se_load(se))"
)
new_slow_afford = (
    "#define hmp_task_slow_cpu_afford(L, se) " + "\\\n"
    "\t((L->acap > 0) && " + "\\\n"
    "\t ((L->acap * SCHED_CAPACITY_SCALE) >= " + "\\\n"
    "\t  (se_load(se) * HMP_CAPACITY_MARGIN)))"
)
if hmp_c.count(old_slow_afford) != 1:
    raise SystemExit(
        "expected one HMP little-CPU affordability check without margin; "
        f"found {hmp_c.count(old_slow_afford)}"
    )
hmp_c = hmp_c.replace(old_slow_afford, new_slow_afford, 1)
hmp_c_path.write_text(hmp_c)

hmp_h_path = one_file("kernel/sched/hmp.h")
hmp_h = hmp_h_path.read_text()
if "#include <linux/jump_label.h>" not in hmp_h:
    anchor = "#include <linux/cpumask.h>\n"
    if hmp_h.count(anchor) != 1:
        raise SystemExit("HMP header include anchor missing or ambiguous")
    hmp_h = hmp_h.replace(anchor, anchor + "#include <linux/jump_label.h>\n", 1)
if "extern struct static_key_false sched_energy_present;" not in hmp_h:
    anchor = "extern unsigned int sysctl_sched_cpu_mode;\n"
    if hmp_h.count(anchor) != 1:
        raise SystemExit("MT6781 scheduler mode declaration missing")
    hmp_h = hmp_h.replace(anchor, anchor + "extern struct static_key_false sched_energy_present;\nextern unsigned int capacity_margin;\n", 1)
elif "extern unsigned int capacity_margin;" not in hmp_h:
    anchor = "extern struct static_key_false sched_energy_present;\n"
    hmp_h = hmp_h.replace(anchor, anchor + "extern unsigned int capacity_margin;\n", 1)

start, end = function_region(hmp_h, r"static\s+inline\s+bool\s+should_hmp\s*\(\s*int\s+cpu\s*\)", "should_hmp")
replacement = """static inline bool should_hmp(int cpu)
{
	if (!sched_smp_initialized || !sched_feat(SCHED_HMP))
		return false;
#ifdef CONFIG_MACH_MT6781
	if (READ_ONCE(sysctl_sched_cpu_mode) == 1)
		return !static_branch_unlikely(&sched_energy_present);
	if (READ_ONCE(sysctl_sched_cpu_mode) == 2 &&
	    READ_ONCE(sysctl_sched_energy_aware)) {
		struct rq *rq = cpu_rq(cpu);

		if (!static_branch_unlikely(&sched_energy_present))
			return true;
		return rq->rd && READ_ONCE(rq->rd->overutilized);
	}
#endif
	return true;
}"""
hmp_h = hmp_h[:start] + replacement + hmp_h[end:]
hmp_h_path.write_text(hmp_h)

if "#define HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)" not in hmp_c_path.read_text():
    raise SystemExit("HMP runtime margin readback failed")
if "se_load(se) * HMP_CAPACITY_MARGIN" not in hmp_c_path.read_text():
    raise SystemExit("HMP little-CPU migration margin readback failed")
if "static_branch_unlikely(&sched_energy_present)" not in hmp_h_path.read_text():
    raise SystemExit("HMP EAS-inactive fallback readback failed")
if "return !static_branch_unlikely(&sched_energy_present);" not in hmp_h_path.read_text():
    raise SystemExit("EAS-only mode fallback readback failed")
if "gov != &schedutil_gov" not in one_file("kernel/sched/topology.c").read_text():
    raise SystemExit("EAS governor gate was unexpectedly changed")
if "sched_cpufreq_governor_change(policy, old_gov);" not in one_file("drivers/cpufreq/cpufreq.c").read_text():
    raise SystemExit("cpufreq governor-switch callback was unexpectedly changed")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text("\n".join([
    "result=PASS",
    "sysctl=/proc/sys/kernel/sched_capacity_margin",
    "EAS_fits_capacity=READ_ONCE(capacity_margin)",
    "HMP_big_cpu_spare_capacity=READ_ONCE(capacity_margin)",
    "HMP_little_cpu_down_migration=capacity_margin_scaled",
    "HMP_both_migration_directions=shared_live_margin",
    "shared_margin=PASS",
    "EAS_mode=preserved when sched_energy_present is active",
    "non_schedutil_fallback=HMP when sched_energy_present is inactive",
    "governor_gate=preserved",
    "governor_switch_rebuild_callback=preserved",
    "frequency_control=selected CPUFreq governor only",
    "thermal_and_OPP_limits=unchanged",
    "no_cpufreq_polling_or_new_notifier=PASS",
]) + "\n")
print(audit.read_text(), end="")
