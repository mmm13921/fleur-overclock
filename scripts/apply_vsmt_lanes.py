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
    "extern int sysctl_sched_vsmt_enable;\n"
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
    "int sysctl_sched_vsmt_enable = 0;\n"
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

	mode = READ_ONCE(sysctl_sched_vsmt_enable);
	if (!mode)
		return false;

	ratio = clamp(READ_ONCE(sysctl_sched_vsmt_ratio), 2, 128);
	lane_count = max_t(int, 1, min_t(int, 65535, nr_cpu_ids * ratio));
	if (mode == 2)
		preferred_cpu = (p->sched_vsmt_lane % lane_count / 2) % nr_cpu_ids;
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
	if (!entity_is_task(a) || !entity_is_task(b))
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
    "static int max_sched_granularity_ns = NSEC_PER_SEC;\t/* 1 second */\n",
    "static int max_sched_granularity_ns = NSEC_PER_SEC;\t/* 1 second */\n"
    "static int min_sched_vsmt_ratio = 2;\n"
    "static int max_sched_vsmt_ratio = 128;\n"
    "static int max_sched_vsmt_enable = 2;\n",
    "VSMT ratio bounds",
)
s = replace_once(
    s,
    "static struct ctl_table kern_table[] = {\n",
    "extern int sysctl_sched_vsmt_enable;\n"
    "extern int sysctl_sched_vsmt_ratio;\n\n"
    "static struct ctl_table kern_table[] = {\n",
    "VSMT sysctl declarations",
)
needle = """#ifdef CONFIG_SMP
	{
		.procname	= "sched_tunable_scaling",
"""
entries = """#ifdef CONFIG_SMP
	{
		.procname	= "sched_vsmt_enable",
		.data		= &sysctl_sched_vsmt_enable,
		.maxlen		= sizeof(int),
		.mode		= 0644,
		.proc_handler	= proc_dointvec_minmax,
		.extra1		= &zero,
		.extra2		= &max_sched_vsmt_enable,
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

# Fail-closed audit of every implemented integration point.
checks = {
    "task_struct_lane": "sched_vsmt_lane" in read("include/linux/sched.h"),
    "fork_lane_assignment": "atomic_inc_return(&sched_vsmt_next_lane)" in read("kernel/sched/core.c"),
    "runtime_lane_normalization": "p->sched_vsmt_lane % lane_count" in read("kernel/sched/fair.c"),
    "fair_idle_placement": "sched_vsmt_preferred_cpu(p, i)" in read("kernel/sched/fair.c"),
    "eevdf_lane_ordering": "return sched_vsmt_entity_before(a, b);" in read("kernel/sched/fair.c"),
    "eevdf_picker_uses_lane_order": "entity_before(curr, best)" in read("kernel/sched/fair.c"),
    "enable_sysctl": '"sched_vsmt_enable"' in read("kernel/sysctl.c"),
    "enable_mode2_bound": "max_sched_vsmt_enable = 2" in read("kernel/sysctl.c"),
    "enable_default_off": "int sysctl_sched_vsmt_enable = 0;" in read("kernel/sched/fair.c"),
    "ratio_sysctl": '"sched_vsmt_ratio"' in read("kernel/sysctl.c"),
    "ratio_bounds": "max_sched_vsmt_ratio = 128" in read("kernel/sysctl.c"),
    "mode2_smt_lane_mapping": "preferred_cpu = (p->sched_vsmt_lane % lane_count / 2) % nr_cpu_ids;" in read("kernel/sched/fair.c"),
}
if not all(checks.values()):
    raise SystemExit("VSMT audit failed: " + repr(checks))

lines = [
    "vsmt_model=software virtual lanes; not hardware SMT",
    "vsmt_enable_default=0 (off); 1=basic lanes; 2=software SMT2 mode",
    "vsmt_ratio2_mode=two software lanes per physical CPU; shared physical runqueue; no simultaneous execution",
    "vsmt_ratio_default=2",
    "vsmt_ratio_range=2..128",
    "vsmt_lane_count=nr_cpu_ids * ratio; 1024 lanes at ratio 128 on MT6781",
    "vsmt_task_identity=stable u16 lane assigned at fork",
    "vsmt_dynamic_ratio=existing lane IDs normalized against current ratio",
    "vsmt_eevdf=vruntime primary key; lane deterministic tie-break on equal vruntime",
    "vsmt_cpu_placement=FAIR wakeup idle/active CPU tie-break only",
    "vsmt_migration=lane identity follows task; standard scheduler migration and balancing retained",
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
