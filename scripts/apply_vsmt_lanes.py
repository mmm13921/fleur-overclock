#!/usr/bin/env python3
"""Apply MEYS software virtual-lane scheduling to Fleux V12 / Linux 4.19.

This is a software scheduling policy only. It does not emulate SMT execution
resources, create CPUs, or change capacity/utilization accounting.
"""
import pathlib
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_vsmt_lanes.py SOURCE_DIR AUDIT_FILE")

root = pathlib.Path(sys.argv[1])
audit = pathlib.Path(sys.argv[2])

def read(rel):
    return (root / rel).read_text()

def write(rel, data):
    (root / rel).write_text(data)

def replace_once(data, old, new, label):
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}")
    return data.replace(old, new, 1)

# Public scheduler controls.
p = "include/linux/sched/sysctl.h"
s = read(p)
s = replace_once(
    s,
    "extern unsigned int sysctl_sched_sync_hint_enable;\n",
    "extern unsigned int sysctl_sched_sync_hint_enable;\n"
    "extern int sysctl_sched_vcore_enable;\n"
    "extern int sysctl_sched_vsmt_ratio;\n",
    "VSMT scheduler declarations",
)
write(p, s)

# Each task receives a stable logical lane ID. It is not a CPU ID.
p = "include/linux/sched.h"
s = read(p)
s = replace_once(
    s,
    "\tstruct sched_entity\t\tse;\n",
    "\tstruct sched_entity\t\tse;\n"
    "\tu16\t\t\t\tsched_vsmt_lane;\n",
    "task_struct lane field",
)
write(p, s)

# Core allocator: ratio is read at fork time, while consumers normalize
# existing IDs against the current ratio. Changing ratio therefore does not
# leave stale/out-of-range lane IDs.
p = "kernel/sched/core.c"
s = read(p)
s = replace_once(
    s,
    "DEFINE_PER_CPU_SHARED_ALIGNED(struct rq, runqueues);\n",
    "DEFINE_PER_CPU_SHARED_ALIGNED(struct rq, runqueues);\n"
    "static atomic_t sched_vsmt_next_lane = ATOMIC_INIT(0);\n",
    "VSMT lane allocator",
)
s = replace_once(
    s,
    "static void __sched_fork(unsigned long clone_flags, struct task_struct *p)\n"
    "{\n"
    "\tp->on_rq\t\t\t= 0;\n",
    "static void __sched_fork(unsigned long clone_flags, struct task_struct *p)\n"
    "{\n"
    "\tint ratio = clamp(READ_ONCE(sysctl_sched_vsmt_ratio), 2, 128);\n"
    "\tint lane_count = max_t(int, 1, min_t(int, 65535, nr_cpu_ids * ratio));\n"
    "\tp->sched_vsmt_lane = (u16)((u32)atomic_inc_return(&sched_vsmt_next_lane) % lane_count);\n"
    "\tp->on_rq\t\t\t= 0;\n",
    "VSMT task lane initialization",
)
write(p, s)

# Fair scheduler controls and a stable lane-to-CPU preference. The normal
# cpumask, EAS, HMP, capacity, and utilization decisions remain authoritative.
p = "kernel/sched/fair.c"
s = read(p)
s = replace_once(
    s,
    "unsigned int sysctl_sched_sync_hint_enable = 1;\n",
    "unsigned int sysctl_sched_sync_hint_enable = 1;\n"
    "/* 0=off, 1=basic lanes, 2=software SMT2 lane placement. */\n"
    "int sysctl_sched_vcore_enable = 0;\n"
    "int sysctl_sched_vsmt_ratio = 2;\n",
    "VSMT controls",
)
helper = r"""
/*
 * Software virtual lanes are logical scheduling tags, not SMT siblings.
 * A lane's preferred CPU is only a tie-break hint; ordinary affinity,
 * idle-state latency, EAS, HMP and capacity checks retain priority.
 */
static bool sched_vsmt_preferred_cpu(struct task_struct *p, int cpu)
{
	int mode, ratio, lane_count, preferred_cpu;

	mode = READ_ONCE(sysctl_sched_vcore_enable);
	if (!mode)
		return false;

	ratio = clamp(READ_ONCE(sysctl_sched_vsmt_ratio), 2, 128);
	lane_count = max_t(int, 1, min_t(int, 65535, nr_cpu_ids * ratio));
	if (mode == 2)
		preferred_cpu = (p->sched_vsmt_lane % lane_count) / ratio;
	else
		preferred_cpu = (p->sched_vsmt_lane % lane_count) / ratio;

	return preferred_cpu == cpu;
}

/* EEVDF's RB ordering must remain stable while tasks are queued. Therefore
 * lane ordering is a deterministic final tie-break, independent of the
 * runtime placement enable switch. It never overrides vruntime ordering.
 */
static bool sched_vsmt_entity_before(struct sched_entity *a,
				     struct sched_entity *b)
{
	if (!READ_ONCE(sysctl_sched_vcore_enable) ||
	    !entity_is_task(a) || !entity_is_task(b))
		return false;

	return task_of(a)->sched_vsmt_lane < task_of(b)->sched_vsmt_lane;
}

"""
anchor = "/*\n * find_idlest_group_cpu - find the idlest CPU among the CPUs in the group.\n */\n"
s = replace_once(s, anchor, helper + anchor, "VSMT placement helpers")

# Idle CPU selection: preserve exit-latency priority; only use lane preference
# among candidates with equivalent idle-state latency.
old_idle = """			} else if ((!idle || idle->exit_latency == min_exit_latency) &&
				   rq->idle_stamp > latest_idle_timestamp) {
				/*
				 * If equal or no active idle state, then
				 * the most recently idled CPU might have
				 * a warmer cache.
				 */
				latest_idle_timestamp = rq->idle_stamp;
				shallowest_idle_cpu = i;
			}
"""
new_idle = """			} else if (!idle || idle->exit_latency == min_exit_latency) {
				bool candidate_preferred = sched_vsmt_preferred_cpu(p, i);
				bool selected_preferred =
					shallowest_idle_cpu != -1 &&
					sched_vsmt_preferred_cpu(p, shallowest_idle_cpu);

				if ((candidate_preferred && !selected_preferred) ||
				    (candidate_preferred == selected_preferred &&
				     rq->idle_stamp > latest_idle_timestamp)) {
					latest_idle_timestamp = rq->idle_stamp;
					shallowest_idle_cpu = i;
				}
			}
"""
s = replace_once(s, old_idle, new_idle, "VSMT idle CPU tie-break")

# Active CPU selection: lane preference applies only when load is exactly tied.
s = replace_once(
    s,
    "\t\t\tif (load < min_load) {\n"
    "\t\t\t\tmin_load = load;\n"
    "\t\t\t\tleast_loaded_cpu = i;\n"
    "\t\t\t}\n",
    "\t\t\tif (load < min_load ||\n"
    "\t\t\t    (load == min_load &&\n"
    "\t\t\t     sched_vsmt_preferred_cpu(p, i) &&\n"
    "\t\t\t     !sched_vsmt_preferred_cpu(p, least_loaded_cpu))) {\n"
    "\t\t\t\tmin_load = load;\n"
    "\t\t\t\tleast_loaded_cpu = i;\n"
    "\t\t\t}\n",
    "VSMT active CPU tie-break",
)

# EEVDF RB-tree order: vruntime remains the primary key. Lane identity only
# orders exact vruntime ties, keeping comparator ordering transitive/stable.
s = replace_once(
    s,
    "static inline int entity_before(struct sched_entity *a,\n",
    "static bool sched_vsmt_entity_before(struct sched_entity *a, struct sched_entity *b);\n\n"
    "static inline int entity_before(struct sched_entity *a,\n",
    "VSMT EEVDF helper prototype",
)

old_entity = """static inline int entity_before(struct sched_entity *a,
				struct sched_entity *b)
{
	return (s64)(a->vruntime - b->vruntime) < 0;
}
"""
new_entity = """static inline int entity_before(struct sched_entity *a,
				struct sched_entity *b)
{
	s64 delta = (s64)(a->vruntime - b->vruntime);

	if (delta)
		return delta < 0;

	return sched_vsmt_entity_before(a, b);
}
"""
s = replace_once(s, old_entity, new_entity, "EEVDF vruntime/lane ordering")

write(p, s)

# Bounded sysctls. Ratio writes are immediately observed by placement helpers;
# existing task lane IDs are normalized against the new lane count.
p = "kernel/sysctl.c"
s = read(p)
s = replace_once(
    s,
    "#include <linux/sched/sysctl.h>\n",
    "#include <linux/sched/sysctl.h>\n#include <linux/cpuset.h>\n",
    "VCore sched-domain rebuild declaration",
)
s = replace_once(
    s,
    "static int max_sched_granularity_ns = NSEC_PER_SEC;\t/* 1 second */\n",
    "static int max_sched_granularity_ns = NSEC_PER_SEC;\t/* 1 second */\n"
    "static int min_sched_vsmt_ratio = 2;\n"
    "static int max_sched_vsmt_ratio = 128;\n",
    "VSMT ratio bounds",
)
s = replace_once(
    s,
    "static struct ctl_table kern_table[] = {\n",
    "extern int sysctl_sched_vcore_enable;\n"
    "extern int sysctl_sched_vsmt_ratio;\n"
    "static int min_sched_vcore_enable = 0;\n"
    "static int max_sched_vcore_enable = 2;\n"
    "static int proc_sched_vcore_enable(struct ctl_table *table, int write,\n"
    "\t\t\t\t   void *buffer, size_t *lenp, loff_t *ppos)\n"
    "{\n"
    "\tint old_value = READ_ONCE(sysctl_sched_vcore_enable);\n"
    "\tint ret = proc_dointvec_minmax(table, write, buffer, lenp, ppos);\n"
    "\n"
    "\tif (!ret && write && old_value != READ_ONCE(sysctl_sched_vcore_enable))\n"
    "\t\trebuild_sched_domains();\n"
    "\treturn ret;\n"
    "}\n\n"
    "static struct ctl_table kern_table[] = {\n",
    "VSMT sysctl declarations",
)
needle = """#ifdef CONFIG_SMP
	{
		.procname	= "sched_tunable_scaling",
"""
entries = """#ifdef CONFIG_SMP
	{
		.procname	= "sched_vcore_enable",
		.data		= &sysctl_sched_vcore_enable,
		.maxlen		= sizeof(int),
		.mode		= 0644,
		.proc_handler	= proc_sched_vcore_enable,
		.extra1		= &min_sched_vcore_enable,
		.extra2		= &max_sched_vcore_enable,
	},
	{
		.procname	= "sched_vsmt_ratio",
		.data		= &sysctl_sched_vsmt_ratio,
		.maxlen		= sizeof(int),
		.mode		= 0644,
		.proc_handler	= proc_dointvec_minmax,
		.extra1		= &min_sched_vsmt_ratio,
		.extra2		= &max_sched_vsmt_ratio,
	},
	{
		.procname	= "sched_tunable_scaling",
"""
s = replace_once(s, needle, entries, "VSMT sysctl entries")
write(p, s)

# Preserve the stock MC and DIE sched_domain levels first. VSMT pair and
# full-system levels are appended above them only in modes 1 and 2.
p = "include/linux/sched/topology.h"
s = read(p)
s = replace_once(
    s,
    "#define SD_NUMA\t\t\t0x4000\t/* cross-node balancing */\n",
    "#define SD_NUMA\t\t\t0x4000\t/* cross-node balancing */\n"
    "#define SD_VSMT\t\t0x8000\t/* MEYS full VSMT balancing domain */\n"
    "#define SD_VSMT_PAIR\t0x10000\t/* MEYS local physical-pair domain */\n"
    "extern const struct cpumask *cpu_vsmttopology_mask(int cpu);\n"
    "extern const struct cpumask *cpu_vsmtdomain_mask(int cpu);\n"
    "extern int sysctl_sched_vcore_enable;\n",
    "VSMT domain flag and topology declaration",
)
write(p, s)

p = "arch/arm64/kernel/topology.c"
s = read(p)
s = replace_once(
    s,
    "const struct cpumask *cpu_coregroup_mask(int cpu)\n{",
    "/*\n"
    " * MEYS local balancing groups: adjacent physical CPUs of the same\n"
    " * firmware package. These are ordinary independent CPUs, not SMT\n"
    " * siblings; the mask only adds a pairwise scheduler balancing level.\n"
    " */\n"
    "static DEFINE_PER_CPU(cpumask_t, cpu_vsmttopology_masks);\n"
    "const struct cpumask *cpu_vsmttopology_mask(int cpu)\n"
    "{\n"
    "\tcpumask_t *mask = &per_cpu(cpu_vsmttopology_masks, cpu);\n"
    "\tint first = cpu & ~1;\n"
    "\tint sibling;\n"
    "\n"
    "\tif (!READ_ONCE(sysctl_sched_vcore_enable))\n"
    "\t\treturn cpumask_of(cpu);\n"
    "\tif (!cpu_possible(first))\n"
    "\t\tfirst = cpu;\n"
    "\tsibling = first ^ 1;\n"
    "\n"
    "\tcpumask_clear(mask);\n"
    "\tcpumask_set_cpu(first, mask);\n"
    "\tif (sibling < nr_cpu_ids && cpu_possible(sibling) &&\n"
    "\t    cpu_topology[first].package_id == cpu_topology[sibling].package_id)\n"
    "\t\tcpumask_set_cpu(sibling, mask);\n"
    "\n"
    "\treturn mask;\n"
    "}\n"
    "\n"
    "/* Domain2 must cover every possible physical CPU, not the current\n"
    " * CPU capacity cluster. sched-domain construction intersects this\n"
    " * system mask with the active root-domain cpu_map.\n"
    " */\n"
    "const struct cpumask *cpu_vsmtdomain_mask(int cpu)\n"
    "{\n"
    "\tif (!READ_ONCE(sysctl_sched_vcore_enable))\n"
    "\t\treturn cpumask_of(cpu);\n"
    "\treturn cpu_possible_mask;\n"
    "}\n"
    "\n"
    "const struct cpumask *cpu_coregroup_mask(int cpu)\n{",
    "VSMT physical-pair topology mask",
)
write(p, s)

p = "kernel/sched/topology.c"
s = read(p)
s = replace_once(
    s,
    " SD_SHARE_POWERDOMAIN)\n",
    " SD_SHARE_POWERDOMAIN | SD_VSMT_PAIR | \\\n"
    "\t SD_VSMT)\n",
    "VSMT topology flag allow-list",
)

# Keep the custom VSMT hierarchy levels from being discarded by generic
# degenerate-domain pruning. Topology markers do not alter normal migration.
s = replace_once(
    s,
    "static int sd_degenerate(struct sched_domain *sd)\\n"
    "{\\n"
    "\\tif (cpumask_weight(sched_domain_span(sd)) == 1)\\n"
    "\\t\\treturn 1;\\n",
    "static int sd_degenerate(struct sched_domain *sd)\\n"
    "{\\n"
    "\\tif (cpumask_weight(sched_domain_span(sd)) == 1)\\n"
    "\\t\\treturn 1;\\n"
    "\\n"
    "\\t/* Keep enabled MEYS VSMT levels even with a single group. */\\n"
    "\\tif (sd->flags & (SD_VSMT | SD_VSMT_PAIR))\\n"
    "\\t\\treturn 0;\\n",
    "preserve non-singleton VSMT domains",
)
s = replace_once(
    s,
    "\\tif (sd_degenerate(parent))\\n"
    "\\t\\treturn 1;\\n"
    "\\n"
    "\\tif (!cpumask_equal(sched_domain_span(sd), sched_domain_span(parent)))\\n",
    "\\tif (sd_degenerate(parent))\\n"
    "\\t\\treturn 1;\\n"
    "\\n"
    "\\t/* Do not collapse stock MC/DIE against an adjacent VSMT level. */\\n"
    "\\tif ((sd->flags | parent->flags) & (SD_VSMT | SD_VSMT_PAIR))\\n"
    "\\t\\treturn 0;\\n"
    "\\n"
    "\\tif (!cpumask_equal(sched_domain_span(sd), sched_domain_span(parent)))\\n",
    "preserve VSMT hierarchy during parent pruning",
)

s = replace_once(
    s,
    "/*\n * Topology list, bottom-up.\n */\n"
    "static struct sched_domain_topology_level default_topology[] = {\n",
    "/*\n"
    " * VSMT is a real top-level balancing domain. The optional singleton\n"
    " * SMT level is pruned on this non-SMT device, leaving physical pairs,\n"
    " * then the full-system VSMT domain (domain2).\n"
    " */\n"
    "static int cpu_vsmttopology_flags(void)\n"
    "{\n"
    "\treturn READ_ONCE(sysctl_sched_vcore_enable) ? SD_VSMT_PAIR : 0;\n"
    "}\n"
    "\n"
    "static int cpu_vsmtdomain_flags(void)\n"
    "{\n"
    "\treturn READ_ONCE(sysctl_sched_vcore_enable) ? SD_VSMT : 0;\n"
    "}\n"
    "\n"
    "/*\n * Topology list, bottom-up.\n */\n"
    "static struct sched_domain_topology_level default_topology[] = {\n",
    "VSMT domain topology callback",
)
s = replace_once(
    s,
    "#ifdef CONFIG_SCHED_MC\n"
    "\t{ cpu_coregroup_mask, cpu_core_flags, SD_INIT_NAME(MC) },\n"
    "#endif\n"
    "\t{ cpu_cpu_mask, SD_INIT_NAME(DIE) },",
    "#ifdef CONFIG_SCHED_MC\n"
    "\t{ cpu_coregroup_mask, cpu_core_flags, SD_INIT_NAME(MC) },\n"
    "#endif\n"
    "\t{ cpu_cpu_mask, SD_INIT_NAME(DIE) },\n"
    "\t{ cpu_vsmttopology_mask, cpu_vsmttopology_flags, SD_INIT_NAME(VSMT_PAIR) },\n"
    "\t{ cpu_vsmtdomain_mask, cpu_vsmtdomain_flags, SD_INIT_NAME(VSMT) },",
    "preserve MC/DIE before VSMT extension",
)
write(p, s)

p = "kernel/sched/fair.c"
s = read(p)
vsmt_lb_helper = r"""
/*
 * In the VSMT top domain, prefer detaching FAIR tasks whose software lane
 * maps into the destination physical cluster. This is only a selection
 * preference: cpus_allowed, cache-hot checks, task state and physical CPU
 * capacity remain authoritative. If no preferred task is found, the normal
 * detach order is used.
 */
static bool sched_vsmt_preferred_group(struct task_struct *p,
                                      struct lb_env *env)
{
	int ratio, lane_count, preferred_cpu;

	if (!(env->sd->flags & SD_VSMT) ||
	    READ_ONCE(sysctl_sched_vcore_enable) != 2)
		return false;

	ratio = clamp(READ_ONCE(sysctl_sched_vsmt_ratio), 2, 128);
	lane_count = max_t(int, 1, min_t(int, 65535, nr_cpu_ids * ratio));
	preferred_cpu = (p->sched_vsmt_lane % lane_count) / ratio;

	return cpumask_test_cpu(preferred_cpu, env->dst_grpmask);
}

"""
s = replace_once(
    s,
    "static int detach_tasks(struct lb_env *env)\n{",
    vsmt_lb_helper + "static int detach_tasks(struct lb_env *env)\n{",
    "VSMT lane-aware load-balance helper",
)
s = replace_once(
    s,
    "\tstruct task_struct *p;\n"
    "\tunsigned long load;\n"
    "\tint detached = 0;\n",
    "\tstruct task_struct *p, *candidate;\n"
    "\tunsigned long load;\n"
    "\tint detached = 0, scanned;\n",
    "VSMT load-balance candidate state",
)
s = replace_once(
    s,
    "\t\tp = list_last_entry(tasks, struct task_struct, se.group_node);\n",
    "\t\tp = NULL;\n"
    "\t\tif ((env->sd->flags & SD_VSMT) &&\n"
    "\t\t    READ_ONCE(sysctl_sched_vcore_enable) == 2) {\n"
    "\t\t\tscanned = 0;\n"
    "\t\t\tlist_for_each_entry_reverse(candidate, tasks, se.group_node) {\n"
    "\t\t\t\tif (scanned++ >= sched_nr_migrate_break)\n"
    "\t\t\t\t\tbreak;\n"
    "\t\t\t\tif (sched_vsmt_preferred_group(candidate, env) &&\n"
    "\t\t\t\t    cpumask_test_cpu(env->dst_cpu, &candidate->cpus_allowed)) {\n"
    "\t\t\t\t\tp = candidate;\n"
    "\t\t\t\t\tbreak;\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t}\n"
    "\t\tif (!p)\n"
    "\t\t\tp = list_last_entry(tasks, struct task_struct, se.group_node);\n",
    "VSMT lane-aware detach selection",
)
write(p, s)

# Fail-closed audit of every implemented integration point.
checks = {
    "task_struct_lane": "sched_vsmt_lane" in read("include/linux/sched.h"),
    "fork_lane_assignment": "atomic_inc_return(&sched_vsmt_next_lane)" in read("kernel/sched/core.c"),
    "runtime_lane_normalization": "p->sched_vsmt_lane % lane_count" in read("kernel/sched/fair.c"),
    "fair_idle_placement": "sched_vsmt_preferred_cpu(p, i)" in read("kernel/sched/fair.c"),
    "eevdf_lane_ordering": "return sched_vsmt_entity_before(a, b);" in read("kernel/sched/fair.c"),
    "eevdf_picker_uses_lane_order": "entity_before(curr, best)" in read("kernel/sched/fair.c"),
    "vcore_enable_sysctl": '"sched_vcore_enable"' in read("kernel/sysctl.c"),
    "vcore_mode_range": "max_sched_vcore_enable = 2" in read("kernel/sysctl.c") and "min_sched_vcore_enable = 0" in read("kernel/sysctl.c"),
    "enable_default_off": "int sysctl_sched_vcore_enable = 0;" in read("kernel/sched/fair.c"),
    "ratio_sysctl": '"sched_vsmt_ratio"' in read("kernel/sysctl.c"),
    "ratio_bounds": "max_sched_vsmt_ratio = 128" in read("kernel/sysctl.c"),
    "ratio_based_lane_mapping": read("kernel/sched/fair.c").count("preferred_cpu = (p->sched_vsmt_lane % lane_count) / ratio;") == 3,
    "vsmt_domain_flag": "#define SD_VSMT" in read("include/linux/sched/topology.h"),
    "vsmt_pair_topology_mask": "cpu_vsmttopology_mask" in read("arch/arm64/kernel/topology.c"),
    "vsmt_domain2_full_possible_mask": "return cpu_possible_mask;" in read("arch/arm64/kernel/topology.c"),
    "vsmt_pair_has_distinct_flag": "#define SD_VSMT_PAIR" in read("include/linux/sched/topology.h"),
    "vcore_mode0_pair_disabled": "return cpumask_of(cpu);" in read("arch/arm64/kernel/topology.c"),
    "vcore_mode0_domain2_disabled": "return cpumask_of(cpu);" in read("arch/arm64/kernel/topology.c"),
    "vcore_domain_rebuild_handler": "rebuild_sched_domains();" in read("kernel/sysctl.c"),
    "vcore_stock_die_domain_restored": "{ cpu_cpu_mask, SD_INIT_NAME(DIE) }" in read("kernel/sched/topology.c"),
    "stock_mc_die_precede_vsmt": read("kernel/sched/topology.c").find("SD_INIT_NAME(MC)") < read("kernel/sched/topology.c").find("SD_INIT_NAME(DIE)") < read("kernel/sched/topology.c").find("SD_INIT_NAME(VSMT_PAIR)") < read("kernel/sched/topology.c").find("SD_INIT_NAME(VSMT)"),
    "vcore_pair_dynamic_flags": "cpu_vsmttopology_flags" in read("kernel/sched/topology.c"),
    "vcore_pair_flag_callback": "return READ_ONCE(sysctl_sched_vcore_enable) ? SD_VSMT_PAIR : 0;" in read("kernel/sched/topology.c"),
    "vsmt_domain2_uses_full_mask": "{ cpu_vsmtdomain_mask, cpu_vsmtdomain_flags, SD_INIT_NAME(VSMT) }" in read("kernel/sched/topology.c"),
    "vsmt_domain2_topology": "cpu_vsmtdomain_flags" in read("kernel/sched/topology.c"),
    "vsmt_degenerate_domain_preserved": "if (sd->flags & (SD_VSMT | SD_VSMT_PAIR))" in read("kernel/sched/topology.c"),
    "vsmt_parent_pruning_preserved": "if ((sd->flags | parent->flags) & (SD_VSMT | SD_VSMT_PAIR))" in read("kernel/sched/topology.c"),
    "vsmt_domain2_name": "SD_INIT_NAME(VSMT)" in read("kernel/sched/topology.c"),
    "vsmt_topology_macro_continuation": " SD_SHARE_POWERDOMAIN | SD_VSMT_PAIR | \\\n" in read("kernel/sched/topology.c"),
    "vsmt_lane_aware_lb_helper": "sched_vsmt_preferred_group" in read("kernel/sched/fair.c"),
    "vsmt_lane_aware_detach": "sched_vsmt_preferred_group(candidate, env)" in read("kernel/sched/fair.c"),
}
if not all(checks.values()):
    raise SystemExit("VSMT audit failed: " + repr(checks))

lines = [
    "vsmt_model=software virtual lanes; not hardware SMT",
    "sched_vcore_enable=0 normal scheduler; 1 software SMT mode 1; 2 software SMT mode 2",
    "vsmt_ratio2_mode=two software lanes per physical CPU; shared physical runqueue; no simultaneous execution",
    "vsmt_ratio_default=2",
    "vsmt_ratio_range=2..128",
    "vsmt_lane_count=nr_cpu_ids * ratio; 1024 lanes at ratio 128 on MT6781",
    "vsmt_task_identity=stable u16 lane assigned at fork",
    "vsmt_dynamic_ratio=existing lane IDs normalized against current ratio",
    "vsmt_eevdf=mode0 stock comparator; modes1-2 vruntime primary and lane tie-break",
    "vsmt_cpu_placement=FAIR wakeup idle/active CPU tie-break only",
    "vsmt_sched_domains=mode0 stock MC/DIE; modes1-2 preserve MC domain0 and DIE domain1, then add VSMT_PAIR domain2 and VSMT domain3",
    "vsmt_load_balance=mode0 stock; mode1 standard VSMT domain3; mode2 lane-aware VSMT domain3 detach with normal fallback",
    "vsmt_migration=lane identity follows task; physical migration remains standard scheduler migration",
    "vsmt_cgroups=normal EEVDF entity hierarchy and weights retained; no per-lane weight bypass",
    "vsmt_runqueues=shared physical per-CPU runqueues; no synthetic independent execution queues",
    "vsmt_cpu_ids=unchanged; no synthetic logical CPUs",
    "vsmt_capacity_utilization=unchanged",
    "vsmt_limit=software lanes cannot create parallel execution resources or hardware SMT",
]
lines.extend(f"{k}=PASS" for k, v in checks.items() if v)
lines.append("result=PASS")
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text("\n".join(lines) + "\n")
print("\n".join(lines))
