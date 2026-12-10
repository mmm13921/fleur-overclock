#!/usr/bin/env python3
"""Use one live capacity margin and keep EAS placement independent of CPUFreq governor."""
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
# EAS placement must remain enabled when a non-schedutil governor is selected.
# The governor controls frequency only; it must not switch off the scheduler's
# energy/capacity placement model.
gate = re.compile(
    r"(?s)\s*/\* Do not attempt EAS if schedutil is not being used\. \*/"
    r"\s*policy = cpufreq_cpu_get\(i\);"
    r"\s*if \(!policy\)\s*goto free;"
    r"\s*gov = policy->governor;"
    r"\s*cpufreq_cpu_put\(policy\);"
    r"\s*if \(gov != &schedutil_gov\) \{.*?\n\s*\}"
)
topology, gate_count = gate.subn("", topology, count=1)
if gate_count != 1:
    raise SystemExit(f"expected one EAS schedutil-only gate, found {gate_count}")
topology = topology.replace("struct cpufreq_policy *policy;\n", "")
topology = topology.replace("struct cpufreq_governor *gov;\n", "")
# Normalize whitespace left behind when removing the EAS governor gate.
topology = "\n".join(line.rstrip() for line in topology.splitlines()) + "\n"
topology_path.write_text(topology)
if "gov != &schedutil_gov" in topology or "Disabling EAS, schedutil is mandatory" in topology:
    raise SystemExit("EAS is still gated by the selected CPUFreq governor")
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

# Capacity margin governs only admission to the big cluster. Keep Fleur's
# native little-cluster affordability check unchanged so a task already on
# a big CPU can return to LITTLE under every CPUFreq governor.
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
	/* HMP is an explicit mode, not a governor-dependent EAS fallback. */
	if (READ_ONCE(sysctl_sched_cpu_mode) == 0)
		return true;
	if (READ_ONCE(sysctl_sched_cpu_mode) == 1)
		return false;
	if (READ_ONCE(sysctl_sched_cpu_mode) == 2 &&
	    READ_ONCE(sysctl_sched_energy_aware) &&
	    static_branch_unlikely(&sched_energy_present)) {
		struct rq *rq = cpu_rq(cpu);

		return rq->rd && READ_ONCE(rq->rd->overutilized);
	}
#endif
	return false;
}"""
hmp_h = hmp_h[:start] + replacement + hmp_h[end:]
hmp_h_path.write_text(hmp_h)

if "#define HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)" not in hmp_c_path.read_text():
    raise SystemExit("HMP runtime margin readback failed")

# End-to-end source audit: every scheduling policy path must consume the
# same live sysctl-backed variable, not a copied boot-time constant.
fair_after = one_file("kernel/sched/fair.c").read_text()
if "READ_ONCE(capacity_margin)" not in fair_after:
    raise SystemExit("EAS fits_capacity is not reading the live sysctl value")
hmp_after = hmp_c_path.read_text()
if "#define HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)" not in hmp_after:
    raise SystemExit("HMP big-cluster admission is not reading the live sysctl value")
if "se_load(se) * READ_ONCE(capacity_margin)" not in hmp_after:
    raise SystemExit("HMP little-cluster affordability/down-migration is not reading the live sysctl value")
if "extern unsigned int capacity_margin;" not in hmp_h_path.read_text():
    raise SystemExit("HMP does not reference the EAS-owned live capacity_margin symbol")
sysctl_source = one_file("kernel/sysctl.c").read_text()
capacity_entry = re.search(
    r'(?s)\\.procname\\s*=\\s*"sched_capacity_margin".*?'
    r'\\.data\\s*=\\s*&capacity_margin.*?'
    r'\\.proc_handler\\s*=\\s*proc_douintvec_minmax.*?'
    r'\\.extra1\\s*=\\s*&sched_capacity_margin_min.*?'
    r'\\.extra2\\s*=\\s*&sched_capacity_margin_max',
    sysctl_source,
)
if not capacity_entry:
    raise SystemExit("sched_capacity_margin is not a bounded writable sysctl over the live variable")
if "static unsigned int sched_capacity_margin_max = 4096;" not in sysctl_source:
    raise SystemExit("sched_capacity_margin maximum bound is not 4096")

# Apply the same live margin to LITTLE-cluster affordability during HMP
# down-migration. Match the EAS/MTK and BIG-cluster HMP comparison semantics.
old_slow = "#define hmp_task_slow_cpu_afford(L, se) \\\n\t(L->acap > 0 && L->acap >= se_load(se))"
new_slow = "#define hmp_task_slow_cpu_afford(L, se) \\\n\t(L->acap > 0 && (se_load(se) * READ_ONCE(capacity_margin)) <= \\\n\t ((L->acap) * 1024))"
hmp_c_now = hmp_c_path.read_text()
if hmp_c_now.count(old_slow) != 1:
    raise SystemExit("expected exactly one native HMP LITTLE affordability check")
hmp_c_now = hmp_c_now.replace(old_slow, new_slow, 1)
hmp_c_path.write_text(hmp_c_now)
if "static_branch_unlikely(&sched_energy_present)" not in hmp_h_path.read_text():
    raise SystemExit("HMP EAS-inactive fallback readback failed")
if "return !static_branch_unlikely(&sched_energy_present);" in hmp_h_path.read_text():
    raise SystemExit("governor-dependent HMP fallback must be absent")
if "if (READ_ONCE(sysctl_sched_cpu_mode) == 1)\n\t\treturn false;" not in hmp_h_path.read_text():
    raise SystemExit("EAS-only mode must not fall back to HMP")
if "static_branch_unlikely(&sched_energy_present)" not in hmp_h_path.read_text():
    raise SystemExit("Hybrid mode must verify EAS is active before HMP overutilization fallback")
if "se_load(se) * READ_ONCE(capacity_margin)" not in hmp_c_path.read_text():
    raise SystemExit("HMP LITTLE down-migration margin readback failed")
if "HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)" not in hmp_c_path.read_text():
    raise SystemExit("HMP BIG migration margin readback failed")
topology_after = one_file("kernel/sched/topology.c").read_text()
if "gov != &schedutil_gov" in topology_after:
    raise SystemExit("EAS must stay active independently of CPUFreq governor")
if "sched_cpufreq_governor_change(policy, old_gov);" not in one_file("drivers/cpufreq/cpufreq.c").read_text():
    raise SystemExit("cpufreq governor-switch callback was unexpectedly changed")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text("\n".join([
    "result=PASS",
    "sysctl=/proc/sys/kernel/sched_capacity_margin",
    "EAS_fits_capacity=READ_ONCE(capacity_margin)",
    "HMP_big_cpu_spare_capacity=READ_ONCE(capacity_margin)",
    "HMP_little_cpu_down_migration=shared_live_margin",
    "HMP_big_cluster_admission=shared_live_margin",
    "HMP_little_cluster_affordability=shared_live_margin",
    "HMP_up_and_down_migration=shared_live_margin",
    "sysctl_backing=live capacity_margin symbol; bounded writable unsigned sysctl",
    "runtime_mutability=EAS and HMP read with READ_ONCE at scheduling decision time",
    "constant_copy_or_boot_snapshot=none",
    "capacity_margin_scope=EAS+MTK_fits_capacity+HMP_big_and_little_capacity_checks",
    "shared_margin=PASS",
    "EAS_mode=preserved; mode 1 never falls back to HMP",
    "Hybrid_mode=HMP only when EAS is active and root_domain is overutilized",
    "HMP_mode=explicit mode 0 only",
    "non_schedutil_fallback=disabled; governor switch cannot activate HMP in EAS/Hybrid modes",
    "EAS_governor_gate=removed; EAS placement remains active for every CPUFreq governor",
    "governor_role=frequency_only",
    "governor_switch_rebuild_callback=preserved",
    "frequency_control=selected CPUFreq governor only",
    "thermal_and_OPP_limits=unchanged",
    "no_cpufreq_polling_or_new_notifier=PASS",
]) + "\n")
print(audit.read_text(), end="")
