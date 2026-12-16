#!/usr/bin/env python3
"""Restore Fleux-native migration for EAS mode and remove the extra migration-mode sysctl."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_fleux_eas_native_migration.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1]).resolve()
audit = Path(sys.argv[2])

def replace_function(path, pattern, replacement, label):
    file_path = root / path
    source = file_path.read_text()
    match = re.search(pattern, source, re.M)
    if not match:
        raise SystemExit(f"{label}: function not found in {path}")
    brace = source.find("{", match.end())
    if brace < 0:
        raise SystemExit(f"{label}: opening brace missing")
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
        raise SystemExit(f"{label}: closing brace missing")
    file_path.write_text(source[:match.start()] + replacement + source[end:])


def replace_once(path, old, new, label):
    file_path = root / path
    source = file_path.read_text()
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count} in {path}")
    file_path.write_text(source.replace(old, new, 1))


hmp_h_path = root / "kernel/sched/hmp.h"
hmp_h = hmp_h_path.read_text()
hmp_h = hmp_h.replace("extern unsigned int sysctl_sched_migration_mode;\n", "")
hmp_h_path.write_text(hmp_h)

replace_function(
    "kernel/sched/hmp.h",
    r"static\s+inline\s+bool\s+should_hmp\s*\(\s*int\s+cpu\s*\)",
    """static inline bool should_hmp(int cpu)
{
	unsigned int mode;
	struct rq *rq;

	if (!sched_smp_initialized || !sched_feat(SCHED_HMP) ||
	    READ_ONCE(sysctl_sched_cpu_mode_transition))
		return false;
#ifdef CONFIG_MACH_MT6781
	mode = READ_ONCE(sysctl_sched_cpu_mode);
	if (mode == 0)
		return true;
	if (mode != 2 || !READ_ONCE(sysctl_sched_energy_aware))
		return false;

	rq = cpu_rq(cpu);
	return rq->rd && READ_ONCE(rq->rd->overutilized);
#else
	return true;
#endif
}""",
    "HMP placement mode gate",
)

replace_function(
    "kernel/sched/hmp.h",
    r"static\s+inline\s+bool\s+should_hmp_migrate\s*\(\s*int\s+cpu\s*\)",
    """static inline bool should_hmp_migrate(int cpu)
{
	unsigned int mode;
	struct rq *rq;

	if (!sched_smp_initialized || !sched_feat(SCHED_HMP) ||
	    READ_ONCE(sysctl_sched_cpu_mode_transition))
		return false;
#ifdef CONFIG_MACH_MT6781
	mode = READ_ONCE(sysctl_sched_cpu_mode);
	/* Mode 1 is native Fleux EAS migration: no HMP migration overlay. */
	if (mode == 0)
		return true;
	if (mode != 2 || !READ_ONCE(sysctl_sched_energy_aware))
		return false;

	rq = cpu_rq(cpu);
	return rq->rd && READ_ONCE(rq->rd->overutilized);
#else
	return true;
#endif
}""",
    "HMP migration mode gate",
)

# Serialize runtime policy transitions: neither HMP nor Hybrid hooks may
# overlap the EAS static-key/domain rebuild when users switch CPU modes.
topology_path = root / "kernel/sched/topology.c"
topology = topology_path.read_text()
mode_anchor = "unsigned int sysctl_sched_cpu_mode = 1;\n"
if "bool sysctl_sched_cpu_mode_transition;" not in topology:
    if topology.count(mode_anchor) != 1:
        raise SystemExit("CPU-mode transition state anchor missing or ambiguous")
    topology = topology.replace(
        mode_anchor,
        mode_anchor + "bool sysctl_sched_cpu_mode_transition;\n",
        1,
    )
    topology_path.write_text(topology)

if "extern bool sysctl_sched_cpu_mode_transition;" not in hmp_h_path.read_text():
    hmp_h = hmp_h_path.read_text()
    anchor = "extern unsigned int sysctl_sched_cpu_mode;\n"
    if hmp_h.count(anchor) != 1:
        raise SystemExit("CPU-mode transition extern anchor missing or ambiguous")
    hmp_h_path.write_text(hmp_h.replace(
        anchor, anchor + "extern bool sysctl_sched_cpu_mode_transition;\n", 1
    ))

replace_function(
    "kernel/sched/topology.c",
    r"int\s+sched_energy_aware_handler\s*\(",
    """int sched_energy_aware_handler(struct ctl_table *table, int write,
		void *buffer, size_t *lenp, loff_t *ppos)
{
	int ret, state;
	unsigned int requested;
	struct ctl_table tmp;

	if (!write)
		return proc_dointvec_minmax(table, write, buffer, lenp, ppos);
	if (!capable(CAP_SYS_ADMIN))
		return -EPERM;

	requested = READ_ONCE(sysctl_sched_energy_aware);
	tmp = *table;
	tmp.data = &requested;
	ret = proc_dointvec_minmax(&tmp, 1, buffer, lenp, ppos);
	if (ret)
		return ret;

	mutex_lock(&sched_energy_mutex);
	if (requested != READ_ONCE(sysctl_sched_energy_aware) ||
	    READ_ONCE(sysctl_sched_cpu_mode) != (requested ? 1U : 0U)) {
		WRITE_ONCE(sysctl_sched_cpu_mode_transition, true);
		WRITE_ONCE(sysctl_sched_energy_aware, requested);
		state = static_branch_unlikely(&sched_energy_present);
		if (state != requested) {
			sched_energy_update = 1;
			rebuild_sched_domains();
			sched_energy_update = 0;
		}
		WRITE_ONCE(sysctl_sched_cpu_mode, requested ? 1 : 0);
		WRITE_ONCE(sysctl_sched_cpu_mode_transition, false);
	}
	mutex_unlock(&sched_energy_mutex);
	return 0;
}""",
    "serialized sched_energy_aware handler",
)

replace_function(
    "kernel/sched/topology.c",
    r"int\s+sched_cpu_mode_handler\s*\(",
    """int sched_cpu_mode_handler(struct ctl_table *table, int write,
		void *buffer, size_t *lenp, loff_t *ppos)
{
	int ret, state;
	unsigned int requested_mode, enable_eas;
	struct ctl_table tmp;

	if (!write)
		return proc_dointvec_minmax(table, write, buffer, lenp, ppos);
	if (!capable(CAP_SYS_ADMIN))
		return -EPERM;

	requested_mode = READ_ONCE(sysctl_sched_cpu_mode);
	tmp = *table;
	tmp.data = &requested_mode;
	ret = proc_dointvec_minmax(&tmp, 1, buffer, lenp, ppos);
	if (ret)
		return ret;

	mutex_lock(&sched_energy_mutex);
	if (requested_mode != READ_ONCE(sysctl_sched_cpu_mode) ||
	    (requested_mode != 0) != READ_ONCE(sysctl_sched_energy_aware)) {
		/* Gate HMP first; publish the new mode only after EAS is ready. */
		WRITE_ONCE(sysctl_sched_cpu_mode_transition, true);
		enable_eas = requested_mode != 0;
		WRITE_ONCE(sysctl_sched_energy_aware, enable_eas);
		state = static_branch_unlikely(&sched_energy_present);
		if (state != enable_eas) {
			sched_energy_update = 1;
			rebuild_sched_domains();
			sched_energy_update = 0;
		}
		WRITE_ONCE(sysctl_sched_cpu_mode, requested_mode);
		WRITE_ONCE(sysctl_sched_cpu_mode_transition, false);
	}
	mutex_unlock(&sched_energy_mutex);
	return 0;
}""",
    "serialized sched_cpu_mode handler",
)

hmp_c_path = root / "kernel/sched/hmp.c"
hmp_c = hmp_c_path.read_text()
hmp_c, global_count = re.subn(
    r"(?m)^[ \t]*/\* 0: native EAS only; 1: overutilized HMP fallback\. \*/\n"
    r"[ \t]*unsigned int sysctl_sched_migration_mode = 1;\n",
    "",
    hmp_c,
)
if global_count != 1:
    raise SystemExit(f"expected one sched_migration_mode global, found {global_count}")
hmp_c_path.write_text(hmp_c)

sysctl_path = root / "kernel/sysctl.c"
sysctl = sysctl_path.read_text()
sysctl, decl_count = re.subn(
    r"(?m)^#ifdef CONFIG_SCHED_HMP\nextern unsigned int sysctl_sched_migration_mode;\n#endif\n\n",
    "",
    sysctl,
)
if decl_count != 1:
    raise SystemExit(f"expected one sched_migration_mode declaration, found {decl_count}")
sysctl, entry_count = re.subn(
    r"(?s)#ifdef CONFIG_SCHED_HMP\n[ \t]*\{\n"
    r"[ \t]*\.procname[ \t]*=[ \t]*\"sched_migration_mode\",.*?"
    r"[ \t]*\},\n#endif\n",
    "",
    sysctl,
)
if entry_count != 1:
    raise SystemExit(f"expected one sched_migration_mode sysctl entry, found {entry_count}")
sysctl_path.write_text(sysctl)

# Remove the extra 16 ms HMP timer which was added specifically to bypass
# Fleux's native EAS next_balance / load-balance cadence.
fair_path = root / "kernel/sched/fair.c"
fair = fair_path.read_text()
fair, timer_count = re.subn(
    r"(?s)#ifdef CONFIG_SCHED_HMP\n[ \t]*/\*\n"
    r"[ \t]*\* EAS deliberately suppresses generic load_balance\(\).*?"
    r"[ \t]*\n#endif\n(?=[ \t]*if \(time_after_eq\(jiffies, rq->next_balance\)\))",
    "",
    fair,
)
if timer_count != 1:
    raise SystemExit(f"expected one 16 ms EAS-mode HMP timer, found {timer_count}")
fair, online_count = re.subn(
    r"(?m)^[ \t]*WRITE_ONCE\(rq->hmp_next_balance, jiffies\);\n",
    "",
    fair,
)
if online_count != 1:
    raise SystemExit(f"expected one HMP next_balance initialization, found {online_count}")
fair_path.write_text(fair)

sched_h_path = root / "kernel/sched/sched.h"
sched_h = sched_h_path.read_text()
sched_h, field_count = re.subn(
    r"(?m)^[ \t]*unsigned long hmp_next_balance;\n",
    "",
    sched_h,
)
if field_count != 1:
    raise SystemExit(f"expected one hmp_next_balance rq field, found {field_count}")
sched_h_path.write_text(sched_h)

# Fix the MTK isolation checks without changing the generic EAS balancing
# cadence. Isolated CPUs must never be selected as balance executors.
replace_once(
    "kernel/sched/fair.c",
    "\tif (!cpumask_test_cpu(env->dst_cpu, env->cpus))\n\t\treturn 0;\n\n"
    "\t/*\n"
    "\t * In the newly idle case, we will allow all the CPUs\n"
    "\t * to do the newly idle load balance.\n"
    "\t */\n"
    "\tif (env->idle == CPU_NEWLY_IDLE)\n\t\treturn 1;",
    "\tif (!cpumask_test_cpu(env->dst_cpu, env->cpus))\n\t\treturn 0;\n\n"
    "#ifdef CONFIG_MTK_SCHED_EXTENSION\n"
    "\t/* An isolated CPU must never become a load-balance destination. */\n"
    "\tif (cpu_isolated(env->dst_cpu))\n\t\treturn 0;\n"
    "#endif\n\n"
    "\t/*\n"
    "\t * In the newly idle case, we will allow all the CPUs\n"
    "\t * to do the newly idle load balance.\n"
    "\t */\n"
    "\tif (env->idle == CPU_NEWLY_IDLE)\n\t\treturn 1;",
    "newly-idle isolated destination guard",
)

replace_once(
    "kernel/sched/fair.c",
    "\t\tif (!cpu_isolated(cpu))\n\t\t\tcontinue;",
    "\t\tif (cpu_isolated(cpu))\n\t\t\tcontinue;",
    "load-balance executor isolation filter",
)

# Isolated CPUs are unavailable capacity for EAS. Exclude them from both
# utilization and capacity totals; an entirely isolated performance domain
# must not be reported as overutilized.
replace_once(
    "kernel/sched/fair.c",
    "\tfor_each_cpu(i, perf_domain_span(pd)) {\n"
    "\t\tsum_util += cpu_util(i);\n"
    "\t\tsum_cap += capacity_of(i);\n"
    "\t}\n\n"
    "\t*overutilized = !fits_capacity(sum_util, sum_cap);",
    "\tfor_each_cpu(i, perf_domain_span(pd)) {\n"
    "\t\tif (cpu_isolated(i))\n"
    "\t\t\tcontinue;\n"
    "\t\tsum_util += cpu_util(i);\n"
    "\t\tsum_cap += capacity_of(i);\n"
    "\t}\n\n"
    "\tif (!sum_cap) {\n"
    "\t\t*overutilized = 0;\n"
    "\t\trcu_read_unlock();\n"
    "\t\treturn;\n"
    "\t}\n\n"
    "\t*overutilized = !fits_capacity(sum_util, sum_cap);",
    "EAS isolated performance-domain accounting",
)

# A child sched_group can represent an entire cluster. Testing only its first
# CPU incorrectly drops the whole cluster when that one CPU is isolated.
# Its capacity was already aggregated with per-CPU isolation filtering in
# the child domain, so include the group whenever any member remains usable.
replace_once(
    "kernel/sched/fair.c",
    "\t\t\tstruct sched_group_capacity *sgc = group->sgc;\n"
    "#ifdef CONFIG_MTK_SCHED_EXTENSION\n"
    "\t\t\tcpumask_t *cpus = sched_group_cpus(group);\n"
    "\t\t\t/* Revisit this later. This won't work for MT domain */\n"
    "\t\t\tif (!cpu_isolated(cpumask_first(cpus)))\n"
    "#endif\n"
    "\t\t\t\tcapacity += sgc->capacity;\n"
    "\t\t\tmin_capacity = min(sgc->min_capacity, min_capacity);\n"
    "\t\t\tmax_capacity = max(sgc->max_capacity, max_capacity);",
    "\t\t\tstruct sched_group_capacity *sgc = group->sgc;\n"
    "#ifdef CONFIG_MTK_SCHED_EXTENSION\n"
    "\t\t\tcpumask_t active_cpus;\n"
    "\t\t\tcpumask_andnot(&active_cpus, sched_group_span(group),\n"
    "\t\t\t\t       cpu_isolated_mask);\n"
    "\t\t\tif (!cpumask_empty(&active_cpus)) {\n"
    "#endif\n"
    "\t\t\t\tcapacity += sgc->capacity;\n"
    "\t\t\t\tmin_capacity = min(sgc->min_capacity, min_capacity);\n"
    "\t\t\t\tmax_capacity = max(sgc->max_capacity, max_capacity);\n"
    "#ifdef CONFIG_MTK_SCHED_EXTENSION\n"
    "\t\t\t}\n"
    "#endif",
    "nested scheduler-domain isolated capacity aggregation",
)

replace_once(
    "kernel/sched/fair.c",
    "\tsdg->sgc->capacity = capacity;\n"
    "\tsdg->sgc->min_capacity = min_capacity;\n"
    "\tsdg->sgc->max_capacity = max_capacity;",
    "\tif (min_capacity == ULONG_MAX)\n"
    "\t\tmin_capacity = 0;\n"
    "\tsdg->sgc->capacity = capacity;\n"
    "\tsdg->sgc->min_capacity = min_capacity;\n"
    "\tsdg->sgc->max_capacity = max_capacity;",
    "empty isolated scheduler-domain capacity guard",
)

# Readback: the user-facing migration-mode control is gone, and EAS/HMP now
# share a coherent isolation-aware scheduler-domain/load-balance model.
for path in ("kernel/sched/hmp.h", "kernel/sched/hmp.c", "kernel/sysctl.c"):
    if "sched_migration_mode" in (root / path).read_text():
        raise SystemExit(f"sched_migration_mode still present in {path}")
if "hmp_next_balance" in fair_path.read_text() or "hmp_next_balance" in sched_h_path.read_text():
    raise SystemExit("the custom 16 ms HMP migration timer/field was not fully removed")
if "load_balance(" not in fair_path.read_text():
    raise SystemExit("Fleux native load_balance path missing")
trigger = re.search(r"(?s)void\s+trigger_load_balance\s*\(\s*struct rq\s*\*rq\s*\).*?\n\}", fair_path.read_text())
if not trigger or "rq->next_balance" not in trigger.group(0):
    raise SystemExit("Fleux native trigger_load_balance cadence missing")
# EAS mode must use the untouched generic Fleux balancing entry point:
# no HMP timer, policy gate, or custom migration hook may be inserted into it.
trigger_match = re.search(
    r"(?s)void\s+trigger_load_balance\s*\(\s*struct rq\s*\*rq\s*\).*?\n\}",
    fair_path.read_text(),
)
if not trigger_match or "rq->next_balance" not in trigger_match.group(0):
    raise SystemExit("Fleux native trigger_load_balance implementation missing")
if any(token in trigger_match.group(0) for token in ("hmp_", "should_hmp", "sched_cpu_mode")):
    raise SystemExit("HMP or CPU-mode policy has leaked into Fleux trigger_load_balance")
if not re.search(r"(?m)^\s*unsigned int sysctl_sched_cpu_mode\s*=\s*1\s*;", topology_path.read_text()):
    raise SystemExit("EAS is not configured as the default CPU scheduler mode")
if not re.search(r"(?m)^\s*unsigned int sysctl_sched_energy_aware\s*=\s*1\s*;", topology_path.read_text()):
    raise SystemExit("Fleux EAS is not enabled by default")
if "static inline bool should_hmp_migrate(int cpu)" not in hmp_h_path.read_text():
    raise SystemExit("HMP migration policy helper missing")
if "Mode 1 is native Fleux EAS migration" not in hmp_h_path.read_text():
    raise SystemExit("Mode 1 native EAS policy readback failed")
if "READ_ONCE(sysctl_sched_migration_mode)" in hmp_h_path.read_text():
    raise SystemExit("obsolete migration-mode gate remains")
if "READ_ONCE(sysctl_sched_cpu_mode_transition)" not in hmp_h_path.read_text():
    raise SystemExit("HMP mode hooks are not gated during runtime mode transitions")

# HMP owns a separate two-cluster policy map; it must not rewrite Linux
# sched_domain topology or SD_LOAD_BALANCE flags.
hmp_h = hmp_h_path.read_text()
hmp_c = hmp_c_path.read_text()
if "hmp_arch_get_nr_clusters" not in hmp_h or "return 2;" not in hmp_h:
    raise SystemExit("MT6781 HMP must retain its two-cluster topology")
if "return cpu < 6 ? 0 : 1;" not in hmp_h:
    raise SystemExit("MT6781 HMP cluster map must remain CPUs 0-5 LITTLE / CPUs 6-7 BIG")
if "hmp_arch_get_cluster_cpus(&cpu_mask, id);" not in hmp_c or "hmp_cpu_mask_setup();" not in hmp_c:
    raise SystemExit("HMP cluster-domain initialization or CPU mapping is missing")
if "for_each_domain(target_cpu, sd)" not in hmp_c or "(sd->flags & SD_LOAD_BALANCE)" not in hmp_c:
    raise SystemExit("HMP active migration is not using the existing scheduler-domain load-balance hierarchy")
if re.search(r"sd->flags\s*=", hmp_c):
    raise SystemExit("HMP code unexpectedly mutates Linux sched_domain flags")
if "hmp_idle_pull(this_cpu)" not in fair_path.read_text():
    raise SystemExit("HMP idle-pull hook missing")
if "should_hmp_migrate(this_cpu)" not in fair_path.read_text():
    raise SystemExit("HMP idle-pull hook is not mode-gated")
if "should_hmp_migrate(this_rq->cpu)" not in fair_path.read_text():
    raise SystemExit("HMP periodic migration hook is not mode-gated")

topology = topology_path.read_text()
# Refresh fair.c after the source transformations before auditing the result.
fair = fair_path.read_text()
if "cpumask_andnot(&active_cpus, sched_group_span(group)," not in fair:
    raise SystemExit("scheduler-domain capacity still drops a whole cluster based on its first CPU")
if "if (min_capacity == ULONG_MAX)" not in fair:
    raise SystemExit("empty scheduler-domain capacity is not normalized")
if "bool sysctl_sched_cpu_mode_transition;" not in topology:
    raise SystemExit("scheduler mode transition state missing")
for handler in ("sched_energy_aware_handler", "sched_cpu_mode_handler"):
    if handler not in topology:
        raise SystemExit(f"{handler} missing after transition serialization")
if "WRITE_ONCE(sysctl_sched_cpu_mode_transition, true)" not in topology or "WRITE_ONCE(sysctl_sched_cpu_mode_transition, false)" not in topology:
    raise SystemExit("scheduler mode handlers do not bracket domain rebuilds with transition gate")

# Both names point at the same live backing variable, and the actual EAS
# capacity-fit test must read it dynamically.
fair = fair_path.read_text()
if "#ifdef CONFIG_MTK_SCHED_EXTENSION\n\t/* An isolated CPU must never become a load-balance destination. */" not in fair:
    raise SystemExit("newly-idle load balancing can still run on an isolated destination")
if "\t\tif (cpu_isolated(cpu))\n\t\t\tcontinue;" not in fair:
    raise SystemExit("isolated CPUs can still be selected as load-balance executors")
if "\t\tif (cpu_isolated(i))\n\t\t\tcontinue;" not in fair or "if (!sum_cap)" not in fair:
    raise SystemExit("EAS perf-domain utilization still counts isolated CPU capacity")
if "if (se->rel_deadline)" not in fair or "se->rel_deadline = 1;" not in fair:
    raise SystemExit("EEVDF relative deadline is not preserved across non-sleep migration")
if "update_entity_lag(cfs_rq, se);" not in fair or "detach_entity_cfs_rq(&p->se);" not in fair:
    raise SystemExit("EEVDF lag/PELT migration handoff is incomplete")
if "READ_ONCE(capacity_margin)" not in fair:
    raise SystemExit("EAS fits_capacity does not consume live capacity_margin")
sysctl = sysctl_path.read_text()
for name in ("sched_capacity_margin",):
    entry = re.search(
        rf"(?s)\.procname\s*=\s*\"{name}\".*?\.data\s*=\s*&capacity_margin",
        sysctl,
    )
    if not entry:
        raise SystemExit(f"{name} sysctl is not wired to capacity_margin")
if "READ_ONCE(capacity_margin)" not in hmp_c_path.read_text():
    raise SystemExit("HMP capacity checks are not using the live capacity margin")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text("\n".join([
    "result=PASS",
    "eas_migration=Fleux V12 native scheduler load balancing and next_balance cadence",
    "eas_mode_hmp_active_migration=disabled",
    "eas_mode_hmp_idle_pull=disabled_by_mode_gate",
    "eas_mode_hmp_16ms_override=removed",
    "sched_migration_mode_sysctl=removed",
    "sched_migration_mode_global=removed",
    "sched_cpu_mode=retained; 0:HMP, 1:EAS, 2:Hybrid",
    "hybrid_hmp_migration=retained_only_when_root_domain_overutilized",
    "mode_switch=serialized; HMP gated while EAS static-key/domain state is rebuilt",
    "hmp_topology=separate two-cluster map; CPUs 0-5 LITTLE, CPUs 6-7 BIG",
    "sched_domain=Fleux generic hierarchy retained; HMP reads SD_LOAD_BALANCE domains without changing flags",
    "vcore=left independent; no sched_vcore_enable implementation exists in this repository patch set",
    "native_load_balance=Fleux cadence retained; isolated balance executor selection corrected",
    "isolated_cpu_balance=excluded from idle balance executor selection",
    "eas_overutilization=isolated CPUs excluded from performance-domain util/capacity totals",
    "sched_domain_capacity=child group included when any non-isolated member remains; no first-CPU cluster drop",
    "eevdf_migration=lag and relative virtual deadline preserved across non-sleep migration",
    "capacity_sysctl=/proc/sys/kernel/sched_capacity_margin",
    "capacity_backing_variable=capacity_margin",
    "eas_fits_capacity_runtime_read=READ_ONCE",
    "hmp_capacity_runtime_read=READ_ONCE",
    "capacity_range=0..4096",
]) + "\n")
print(audit.read_text(), end="")
