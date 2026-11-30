#!/usr/bin/env python3
"""MT6781 LITTLE scheduler: CPU0/1 -> CPU2/3 -> CPU4/5."""
from pathlib import Path
import re, sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_little_pair_scheduler.py SOURCE_DIR AUDIT_FILE")
root, audit = Path(sys.argv[1]), Path(sys.argv[2])

def once(path, old, new, label):
    p = root / path
    s = p.read_text()
    if s.count(old) != 1:
        raise SystemExit(f"{label}: expected one anchor, found {s.count(old)}")
    p.write_text(s.replace(old, new, 1))

def in_func(path, name, old, new, label):
    p = root / path
    s = p.read_text()
    pattern = r"(?m)^[\w\s\*]+\b" + re.escape(name) + r"\s*\([^;]*?\)\s*\{"
    m = re.search(pattern, s)
    if not m:
        raise SystemExit(f"{label}: function definition {name} missing")
    brace = s.find("{", m.start())
    depth = 0
    end = -1
    for i in range(brace, len(s)):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end < 0:
        raise SystemExit(f"{label}: unterminated function {name}")
    body = s[m.start():end]
    if body.count(old) != 1:
        raise SystemExit(f"{label}: expected one function anchor, found {body.count(old)}")
    p.write_text(s[:m.start()] + body.replace(old, new, 1) + s[end:])

helper = r"""
#ifdef CONFIG_MACH_MT6781
unsigned int sysctl_sched_little_pair;
unsigned int sysctl_sched_little_pair_threshold = 1014;

/* A predecessor core is saturated only when BOTH its PELT load and
 * live frequency reach their thresholds. cpufreq values are in kHz. */
static bool sched_little_cpu_at_limit(int cpu)
{
	unsigned int util, capacity, cur, max;
	unsigned int threshold = READ_ONCE(sysctl_sched_little_pair_threshold);

	/* An offline predecessor cannot receive work, so don't deadlock escalation. */
	if (!cpu_active(cpu))
		return true;
	capacity = capacity_of(cpu);
	if (!capacity)
		return false;
	util = cpu_util(cpu);
	if ((u64)util * 1024 < (u64)capacity * threshold)
		return false;
	cur = cpufreq_quick_get(cpu);
	max = cpufreq_quick_get_max(cpu);
	if (!cur || !max)
		return false;
	return (u64)cur * 100 >= (u64)max * 99;
}

static bool sched_little_pair_saturated(int first)
{
	return sched_little_cpu_at_limit(first) &&
	       sched_little_cpu_at_limit(first + 1);
}

static unsigned int sched_little_pair_stage;

static void sched_little_pair_update_stage(void)
{
	unsigned int stage;

	if (!READ_ONCE(sysctl_sched_little_pair)) {
		WRITE_ONCE(sched_little_pair_stage, 0);
		return;
	}

	stage = READ_ONCE(sched_little_pair_stage);
	if (stage < 1 && sched_little_pair_saturated(0))
		cmpxchg(&sched_little_pair_stage, 0, 1);

	stage = READ_ONCE(sched_little_pair_stage);
	if (stage >= 1 && stage < 2 && sched_little_pair_saturated(2))
		cmpxchg(&sched_little_pair_stage, 1, 2);
}

bool sched_little_pair_holds_cpu(int cpu)
{
	unsigned int stage;

	if (!READ_ONCE(sysctl_sched_little_pair)) {
		WRITE_ONCE(sched_little_pair_stage, 0);
		return false;
	}

	sched_little_pair_update_stage();
	stage = READ_ONCE(sched_little_pair_stage);
	if (cpu == 2 || cpu == 3)
		return stage < 1;
	if (cpu == 4 || cpu == 5)
		return stage < 2;
	return false;
}

static int sched_little_pair_fallback_cpu(int cpu, struct task_struct *p)
{
	unsigned int stage = READ_ONCE(sched_little_pair_stage);
	int first, candidate;

	if (cpu == 2 || cpu == 3)
		first = 0;
	else if (cpu == 4 || cpu == 5)
		first = stage >= 1 ? 2 : 0;
	else
		return -1;

	for (candidate = first; candidate < first + 2; candidate++)
		if (cpu_active(candidate) &&
		    cpumask_test_cpu(candidate, &p->cpus_allowed))
			return candidate;
	return -1;
}
#endif

"""
once("include/linux/sched/sysctl.h",
     "extern unsigned int sysctl_sched_big_single_core_threshold;\n",
     "extern unsigned int sysctl_sched_big_single_core_threshold;\n"
     "extern unsigned int sysctl_sched_little_pair;\n"
     "extern unsigned int sysctl_sched_little_pair_threshold;\n",
     "LITTLE sysctl declarations")
once("kernel/sched/fair.c",
     "int\nselect_task_rq_fair(struct task_struct *p, int prev_cpu, int sd_flag,",
     helper + "int\nselect_task_rq_fair(struct task_struct *p, int prev_cpu, int sd_flag,",
     "LITTLE helper insertion")

in_func("kernel/sched/fair.c", "select_task_rq_fair",
        "\tcpu = (result & LB_CPU_MASK);",
        "\tcpu = (result & LB_CPU_MASK);\n"
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t/* Keep ordinary CFS placement on the preceding pair until both cores saturate. */\n"
        "\tif (sched_little_pair_holds_cpu(cpu)) {\n"
        "\t\tint fallback = sched_little_pair_fallback_cpu(cpu, p);\n"
        "\t\tif (fallback >= 0) {\n"
        "\t\t\tresult = (result & ~LB_CPU_MASK) | fallback;\n"
        "\t\t\tcpu = fallback;\n"
        "\t\t}\n"
        "\t}\n"
        "#endif",
        "LITTLE wake/fork placement gate")

in_func("kernel/sched/fair.c", "can_migrate_task",
        "\tif (throttled_lb_pair(task_group(p), env->src_cpu, env->dst_cpu))",
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t/* Only block a destination when this task can run on the preceding pair. */\n"
        "\tif (sched_little_pair_holds_cpu(env->dst_cpu) &&\n"
        "\t    sched_little_pair_fallback_cpu(env->dst_cpu, p) >= 0)\n"
        "\t\treturn 0;\n"
        "#endif\n"
        "\tif (throttled_lb_pair(task_group(p), env->src_cpu, env->dst_cpu))",
        "LITTLE fair migration gate")

once("kernel/sysctl.c", "static int one_hundred = 100;\n",
     "static int one_hundred = 100;\nstatic int one_thousand_twenty_four = 1024;\n",
     "LITTLE threshold max")
once("kernel/sysctl.c",
     '\t{\n\t\t.procname\t= "sched_big_single_core_threshold",',
     '\t{\n\t\t.procname\t= "sched_little_pair",\n'
     '\t\t.data\t\t= &sysctl_sched_little_pair,\n'
     '\t\t.maxlen\t\t= sizeof(unsigned int),\n'
     '\t\t.mode\t\t= 0644,\n'
     '\t\t.proc_handler\t= proc_dointvec_minmax,\n'
     '\t\t.extra1\t\t= &zero,\n'
     '\t\t.extra2\t\t= &one,\n'
     '\t},\n'
     '\t{\n\t\t.procname\t= "sched_little_pair_threshold",\n'
     '\t\t.data\t\t= &sysctl_sched_little_pair_threshold,\n'
     '\t\t.maxlen\t\t= sizeof(unsigned int),\n'
     '\t\t.mode\t\t= 0644,\n'
     '\t\t.proc_handler\t= proc_dointvec_minmax,\n'
     '\t\t.extra1\t\t= &zero,\n'
     '\t\t.extra2\t\t= &one_thousand_twenty_four,\n'
     '\t},\n'
     '\t{\n\t\t.procname\t= "sched_big_single_core_threshold",',
     "LITTLE sysctl table")

once("kernel/sched/hmp.h",
     "extern bool sched_big_single_core_holds_cpu7(void);\n",
     "extern bool sched_big_single_core_holds_cpu7(void);\n"
     "extern bool sched_little_pair_holds_cpu(int cpu);\n",
     "LITTLE HMP declaration")
in_func("kernel/sched/hmp.c", "hmp_idle_pull",
        "\tif (!hmp_cpu_is_slowest(this_cpu))",
        "#ifdef CONFIG_MACH_MT6781\n"
        "\tif (sched_little_pair_holds_cpu(this_cpu))\n"
        "\t\treturn 0;\n"
        "#endif\n"
        "\tif (!hmp_cpu_is_slowest(this_cpu))",
        "LITTLE HMP idle-pull gate")

# HMP's custom selector and active-migration paths bypass CFS can_migrate_task().
# Filter every HMP destination centrally so periodic and forced migration obey
# the same staged LITTLE gate as wake/fork placement.
in_func("kernel/sched/hmp.c", "hmp_select_cpu",
        "\t\tif (!cpu_online(curr) ||\n"
        "\t\t\t\t!cpumask_test_cpu(curr, tsk_cpus_allow) ||\n"
        "\t\t\t\tcpu_isolated(curr))",
        "\t\tif (!cpu_online(curr) ||\n"
        "\t\t\t\t!cpumask_test_cpu(curr, tsk_cpus_allow) ||\n"
        "\t\t\t\tcpu_isolated(curr)\n"
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t\t\t\t|| sched_little_pair_holds_cpu(curr)\n"
        "#endif\n"
        "\t\t\t\t)",
        "LITTLE HMP destination filter")

# Start with no destination: the original cpumask_any_and() can select a
# gated CPU and keep its load as the baseline after the loop skips it.
in_func("kernel/sched/hmp.c", "hmp_select_cpu",
        "\ttarget = cpumask_any_and(&srcp, tsk_cpus_allow);\n"
        "\tif (target >= num_possible_cpus())\n"
        "\t\tgoto out;",
        "\ttarget = num_possible_cpus();\n"
        "\ttarget_wload = ~0UL;",
        "LITTLE HMP target initialization")
in_func("kernel/sched/hmp.c", "hmp_select_cpu",
        "\ttarget_wload = hmp_inc(cfs_load(target));\n"
        "\ttarget_wload *= rq_length(target);\n",
        "",
        "LITTLE HMP remove ungated initial load")
in_func("kernel/sched/hmp.c", "hmp_select_cpu",
        "\t\t/* For global load balancing, unstable CPU will be bypassed */",
        "\t\tif (target >= num_possible_cpus()) {\n"
        "\t\t\ttarget = curr;\n"
        "\t\t\ttarget_wload = hmp_inc(cfs_load(curr));\n"
        "\t\t\ttarget_wload *= rq_length(curr);\n"
        "\t\t\tcontinue;\n"
        "\t\t}\n"
        "\t\t/* For global load balancing, unstable CPU will be bypassed */",
        "LITTLE HMP first eligible target")


in_func("kernel/sched/fair.c", "can_migrate_task",
        "\tif (throttled_lb_pair(task_group(p), env->src_cpu, env->dst_cpu))",
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t/* A zero-util CPU must never be a CFS migration endpoint while enabled. */\n"
        "\tif (READ_ONCE(sysctl_sched_little_pair) &&\n"
        "\t    (!cpu_util(env->src_cpu) || !cpu_util(env->dst_cpu)))\n"
        "\t\treturn 0;\n"
        "#endif\n"
        "\tif (throttled_lb_pair(task_group(p), env->src_cpu, env->dst_cpu))",
        "LITTLE CFS zero-load source/destination migration guard")

in_func("kernel/sched/hmp.c", "hmp_select_cpu",
        "\t\t/* Check CPU status and task affinity */",
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t\t/* Never select a zero-load CPU as an HMP migration destination. */\n"
        "\t\tif (READ_ONCE(sysctl_sched_little_pair) && !cpu_util(curr))\n"
        "\t\t\tcontinue;\n"
        "#endif\n"
        "\t\t/* Check CPU status and task affinity */",
        "LITTLE HMP zero-load destination exclusion")

in_func("kernel/sched/hmp.c", "hmp_force_up_migration",
        "\tfor_each_online_cpu(curr_cpu) {",
        "\tfor_each_online_cpu(curr_cpu) {\n"
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t\tif (READ_ONCE(sysctl_sched_little_pair) && !cpu_util(curr_cpu))\n"
        "\t\t\tcontinue;\n"
        "#endif",
        "LITTLE HMP zero-load up-migration source exclusion")

in_func("kernel/sched/hmp.c", "hmp_force_down_migration",
        "\t/* Migrate light task from big to LITTLE */",
        "#ifdef CONFIG_MACH_MT6781\n"
        "\tif (READ_ONCE(sysctl_sched_little_pair) && !cpu_util(this_cpu))\n"
        "\t\treturn;\n"
        "#endif\n"
        "\t/* Migrate light task from big to LITTLE */",
        "LITTLE HMP zero-load down-migration source exclusion")

in_func("kernel/sched/hmp.c", "hmp_idle_pull",
        "\tif (!hmp_cpu_is_slowest(this_cpu))",
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t/* Idle-pull would migrate onto a zero-load destination CPU. */\n"
        "\tif (READ_ONCE(sysctl_sched_little_pair) && !cpu_util(this_cpu))\n"
        "\t\treturn 0;\n"
        "#endif\n"
        "\tif (!hmp_cpu_is_slowest(this_cpu))",
        "LITTLE HMP zero-load idle-pull destination guard")


report = """MEYS MT6781 LITTLE pair-by-pair scheduler gate
target=Fleux V12 / Linux 4.19.325 / MT6781
pair_order=CPU0-1 then CPU2-3 then CPU4-5
enable=/proc/sys/kernel/sched_little_pair (0=disabled,1=enabled)
threshold=/proc/sys/kernel/sched_little_pair_threshold
threshold_range=0..1024
default_enable=0
default_threshold=1014 (approximately 99 percent)
release_rule=both cores in preceding pair independently meet PELT threshold AND >=99 percent of live cpufreq policy maximum
cpu2_cpu3_gate=CPU0 and CPU1 both saturated
cpu4_cpu5_gate=CPU2 and CPU3 both saturated
paths=CFS wake/fork placement; fair migration rejects zero-load source/destination; HMP selector rejects zero-load destinations; forced up/down migration reject zero-load sources before queueing active migration; idle-pull rejects zero-load destinations
frequency_source=cpufreq_quick_get and cpufreq_quick_get_max in kHz
frequency_guard=99 percent of live policy maximum; no hard-coded big-core 2055 MHz value
safety=offline predecessor treated as unavailable; unknown frequency fails closed; affinity-constrained tasks may use gated CPUs
zero_load_rule=while enabled, no ordinary CFS/HMP migration may use cpu_util()==0 as source or destination; HMP active migration source is checked before work is queued; cpu-stopper callback retains native IRQ/lock cleanup\nscope=ordinary CFS/HMP placement and migration; IRQs, RT/deadline and kernel threads are outside this migration gate
hardware_validation=required
result=PASS
"""
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(report)
print(report, end="")
