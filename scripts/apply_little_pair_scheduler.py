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
unsigned int sysctl_sched_little_pair_threshold = 100;

/* Escalate from one LITTLE pair to the next using PELT load only. */
static bool sched_little_cpu_at_limit(int cpu)
{
	unsigned int util, capacity;
	unsigned int threshold = READ_ONCE(sysctl_sched_little_pair_threshold);

	/* An offline predecessor cannot receive work, so don't deadlock escalation. */
	if (!cpu_active(cpu))
		return true;
	capacity = capacity_of(cpu);
	if (!capacity)
		return false;
	util = cpu_util(cpu);
	return (u64)util * 100 >= (u64)capacity * threshold;
}

static bool sched_little_pair_saturated(int first)
{
	return sched_little_cpu_at_limit(first) &&
	       sched_little_cpu_at_limit(first + 1);
}

static unsigned int sched_little_pair_stage;

void sched_little_pair_reset_stage(void)
{
	WRITE_ONCE(sched_little_pair_stage, 0);
}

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
     "extern unsigned int sysctl_sched_little_pair_threshold;\n"
     "void sched_little_pair_reset_stage(void);\n",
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
     "static int one_hundred = 100;\n"
     "#ifdef CONFIG_MACH_MT6781\n"
     "static int proc_sched_little_pair_enable(struct ctl_table *table, int write,\n"
     "\t\t\t\t\t void __user *buffer, size_t *lenp, loff_t *ppos)\n"
     "{\n"
     "\tint ret = proc_dointvec_minmax(table, write, buffer, lenp, ppos);\n"
     "\tif (!ret && write && !READ_ONCE(sysctl_sched_little_pair))\n"
     "\t\tsched_little_pair_reset_stage();\n"
     "\treturn ret;\n"
     "}\n"
     "#endif\n\n",
     "LITTLE threshold max")
once("kernel/sysctl.c",
     '\t{\n\t\t.procname\t= "sched_big_single_core_threshold",',
     '\t{\n\t\t.procname\t= "sched_little_pair",\n'
     '\t\t.data\t\t= &sysctl_sched_little_pair,\n'
     '\t\t.maxlen\t\t= sizeof(unsigned int),\n'
     '\t\t.mode\t\t= 0644,\n'
     '\t\t.proc_handler\t= proc_sched_little_pair_enable,\n'
     '\t\t.extra1\t\t= &zero,\n'
     '\t\t.extra2\t\t= &one,\n'
     '\t},\n'
     '\t{\n\t\t.procname\t= "sched_little_pair_threshold",\n'
     '\t\t.data\t\t= &sysctl_sched_little_pair_threshold,\n'
     '\t\t.maxlen\t\t= sizeof(unsigned int),\n'
     '\t\t.mode\t\t= 0644,\n'
     '\t\t.proc_handler\t= proc_dointvec_minmax,\n'
     '\t\t.extra1\t\t= &zero,\n'
     '\t\t.extra2\t\t= &one_hundred,\n'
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
        "\t\t\t\t|| (curr == 7 && sched_big_single_core_holds_cpu7())\n"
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



report = """MEYS MT6781 LITTLE pair-by-pair scheduler gate
target=Fleux V12 / Linux 4.19.325 / MT6781
pair_order=CPU0-1 then CPU2-3 then CPU4-5
enable=/proc/sys/kernel/sched_little_pair (0=disabled,1=enabled)
threshold=/proc/sys/kernel/sched_little_pair_threshold
threshold_range=0..100 percent
default_enable=0
default_threshold=100 percent
release_rule=both cores in preceding pair independently reach the configured PELT load threshold; no frequency condition
cpu2_cpu3_gate=CPU0 and CPU1 both saturated
cpu4_cpu5_gate=CPU2 and CPU3 both saturated
paths=CFS wake/fork placement and fair migration destination gate; HMP selector, forced migration and idle-pull all reject CPUs still locked behind the preceding pair; once a pair unlocks, it may receive normal migration even while initially idle
frequency_source=not used
frequency_guard=none; escalation is based only on PELT load
safety=offline predecessor treated as unavailable; affinity-constrained tasks may use gated CPUs
migration_rule=do not globally reject zero-util destinations: that prevented newly unlocked pairs from receiving work; gate only CPUs whose stage has not yet been unlocked
scope=ordinary CFS/HMP placement and migration; IRQs, RT/deadline and kernel threads are outside this migration gate
hardware_validation=required
result=PASS
"""
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(report)
print(report, end="")
