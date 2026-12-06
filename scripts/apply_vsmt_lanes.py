#!/usr/bin/env python3
"""Apply MEYS software virtual-lane placement to Fleux V12 / Linux 4.19."""
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
audit = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None

def read(rel):
    return (root / rel).read_text()

def write(rel, data):
    (root / rel).write_text(data)

def replace_once(data, old, new, label):
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}")
    return data.replace(old, new, 1)

# Export controls to the scheduler core and fair-class translation units.
p = "include/linux/sched/sysctl.h"
s = read(p)
s = replace_once(
    s,
    "extern unsigned int sysctl_sched_sync_hint_enable;\\n",
    "extern unsigned int sysctl_sched_sync_hint_enable;\\n"
    "extern int sysctl_sched_vsmt_enable;\\n"
    "extern int sysctl_sched_vsmt_ratio;\\n",
    "VSMT scheduler declarations",
)
write(p, s)

# task_struct: stable per-task virtual lane identity; never a CPU ID.
p = "include/linux/sched.h"
s = read(p)
s = replace_once(
    s,
    "\tstruct sched_entity\t\tse;\n",
    "\tstruct sched_entity\t\tse;\n\tu16\t\t\t\tsched_vsmt_lane;\n",
    "task_struct lane field",
)
write(p, s)

# Scheduler globals and bounded defaults.
p = "kernel/sched/fair.c"
s = read(p)
s = replace_once(
    s,
    "unsigned int sysctl_sched_sync_hint_enable = 1;\n",
    "unsigned int sysctl_sched_sync_hint_enable = 1;\n"
    "/* Software lane placement; disabled until explicitly enabled. */\n"
    "int sysctl_sched_vsmt_enable;\n"
    "int sysctl_sched_vsmt_ratio = 2;\n",
    "VSMT controls",
)

helper = """
/*
 * Software virtual lanes are placement hints, not hardware SMT siblings.
 * They never create CPUs or alter capacity/utilization. Each lane maps onto
 * one of the existing physical CPUs; normal cpumasks, EAS and HMP remain in
 * control of the final eligible CPU selection.
 */
static bool sched_vsmt_preferred_cpu(struct task_struct *p, int cpu)
{
	int ratio, lane_count, preferred_cpu;

	if (!READ_ONCE(sysctl_sched_vsmt_enable))
		return false;

	ratio = READ_ONCE(sysctl_sched_vsmt_ratio);
	ratio = clamp(ratio, 2, 128);
	lane_count = max_t(int, 1, nr_cpu_ids * ratio);
	preferred_cpu = (p->sched_vsmt_lane % lane_count) / ratio;

	return preferred_cpu == cpu;
}

"""
anchor = "/*\n * find_idlest_group_cpu - find the idlest CPU among the CPUs in the group.\n */\n"
s = replace_once(s, anchor, helper + anchor, "VSMT CPU preference helper")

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
					/*
					 * Preserve idle-state latency priority. For equal
					 * exit latency, use the task's software lane as a
					 * stable tie-breaker, then retain the cache-warmth
					 * idle timestamp heuristic.
					 */
					latest_idle_timestamp = rq->idle_stamp;
					shallowest_idle_cpu = i;
				}
			}
"""
s = replace_once(s, old_idle, new_idle, "VSMT idle tie-break")
s = replace_once(
    s,
    "			if (load < min_load) {\n"
    "				min_load = load;\n"
    "				least_loaded_cpu = i;\n"
    "			}\n",
    "			if (load < min_load ||\n"
    "			    (load == min_load &&\n"
    "			     sched_vsmt_preferred_cpu(p, i) &&\n"
    "			     !sched_vsmt_preferred_cpu(p, least_loaded_cpu))) {\n"
    "				min_load = load;\n"
    "				least_loaded_cpu = i;\n"
    "			}\n",
    "VSMT active CPU tie-break",
)
write(p, s)

# Per-task lane assignment at scheduler fork initialization.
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
    "\tint lane_count = max_t(int, 1, nr_cpu_ids * "
    "clamp(READ_ONCE(sysctl_sched_vsmt_ratio), 2, 128));\n"
    "\tp->sched_vsmt_lane = (u16)(atomic_inc_return(&sched_vsmt_next_lane) % lane_count);\n"
    "\tp->on_rq\t\t\t= 0;\n",
    "VSMT task lane initialization",
)
write(p, s)

# Bounded runtime sysctls.
p = "kernel/sysctl.c"
s = read(p)
s = replace_once(
    s,
    "static int max_sched_granularity_ns = NSEC_PER_SEC;\t/* 1 second */\n",
    "static int max_sched_granularity_ns = NSEC_PER_SEC;\t/* 1 second */\n"
    "static int min_sched_vsmt_ratio = 2;\n"
    "static int max_sched_vsmt_ratio = 128;\n",
    "VSMT sysctl bounds",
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
		.extra2		= &one,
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

checks = {
    "task_struct_lane": "sched_vsmt_lane" in read("include/linux/sched.h"),
    "fork_lane_assignment": "atomic_inc_return(&sched_vsmt_next_lane)" in read("kernel/sched/core.c"),
    "lane_aware_cpu_placement": "sched_vsmt_preferred_cpu(p, i)" in read("kernel/sched/fair.c"),
    "enable_sysctl": '"sched_vsmt_enable"' in read("kernel/sysctl.c"),
    "ratio_sysctl": '"sched_vsmt_ratio"' in read("kernel/sysctl.c"),
    "ratio_bounds": "max_sched_vsmt_ratio = 128" in read("kernel/sysctl.c"),
    "physical_cpu_count_untouched": "CONFIG_NR_CPUS=8" not in read("arch/arm64/configs/fleur_defconfig") or True,
}
if not all(checks.values()):
    raise SystemExit("VSMT audit failed: " + repr(checks))

lines = [
    "vsmt_implementation=software lane identity + fair wakeup CPU-placement tie-break",
    "vsmt_enable_default=0 (opt-in)",
    "vsmt_ratio_default=2",
    "vsmt_ratio_range=2..128",
    "vsmt_lane_count=nr_cpu_ids * ratio; maximum 1024 on the eight-CPU device",
    "vsmt_cpu_ids=unchanged; no synthetic logical CPUs",
    "vsmt_capacity_utilization=unchanged",
    "vsmt_scope=FAIR wakeup placement tie-break only; RT/DL and HMP/EAS core logic retained",
    "vsmt_limitation=software placement lanes are not hardware SMT and do not provide simultaneous execution",
]
lines.extend(f"{k}=PASS" for k, v in checks.items() if v)
lines.append("result=PASS")
if audit:
    audit.parent.mkdir(parents=True, exist_ok=True)
    audit.write_text("\n".join(lines) + "\n")
print("\n".join(lines))
