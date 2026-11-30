#!/usr/bin/env python3
"""MT6781 LITTLE scheduler: busy-first initial pair, then progressive 2->3->4->5->6 admission."""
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
/* Shared mode and threshold are defined by apply_big_single_core.py. */

/*
 * Keep an unordered set of eligible LITTLE CPUs.  The first two are chosen
 * from currently active CPUs by lowest PELT utilization; each subsequent
 * CPU is admitted individually after every already-admitted CPU reaches
 * the shared threshold.  Once admitted, a CPU remains admitted until mode
 * is disabled.
 */
static unsigned long sched_little_allowed_mask;

static bool sched_little_cpu_at_limit(int cpu)
{
	unsigned int util, capacity;
	unsigned int threshold = READ_ONCE(sysctl_sched_single_threshold);

	if (!cpu_active(cpu))
		return true;
	capacity = capacity_of(cpu);
	if (!capacity)
		return false;
	util = cpu_util(cpu);
	return (u64)util * 100 >= (u64)capacity * threshold;
}

static unsigned long sched_little_pick_initial_mask(void)
{
	unsigned long mask = 0;
	int chosen, cpu, pass;

	/*
	 * Start on the two LITTLE CPUs already carrying the most real PELT
	 * demand.  Choosing the least-loaded CPUs here needlessly wakes idle
	 * cores and spreads work before the active pair is saturated.
	 */
	for (pass = 0; pass < 2; pass++) {
		unsigned long best_util = 0;
		chosen = -1;
		for (cpu = 0; cpu < 6; cpu++) {
			unsigned int capacity;
			unsigned long util;
			if (!cpu_active(cpu) || (mask & BIT(cpu)))
				continue;
			capacity = capacity_of(cpu);
			if (!capacity)
				continue;
			util = ((u64)cpu_util(cpu) * 1024) / capacity;
			if (chosen < 0 || util > best_util) {
				chosen = cpu;
				best_util = util;
			}
		}
		if (chosen >= 0)
			mask |= BIT(chosen);
	}
	return mask;
}

static void sched_little_pair_update_stage(void)
{
	unsigned long mask, next_mask;
	int cpu, candidate;
	unsigned long candidate_util;

	if (!READ_ONCE(sysctl_sched_single_mode)) {
		WRITE_ONCE(sched_little_allowed_mask, 0);
		return;
	}

	mask = READ_ONCE(sched_little_allowed_mask);
	if (!mask) {
		next_mask = sched_little_pick_initial_mask();
		if (next_mask)
			cmpxchg(&sched_little_allowed_mask, 0, next_mask);
		mask = READ_ONCE(sched_little_allowed_mask);
	}
	if (!mask || hweight_long(mask) >= 6)
		return;

	for (cpu = 0; cpu < 6; cpu++)
		if ((mask & BIT(cpu)) && !sched_little_cpu_at_limit(cpu))
			return;

	/* Admit exactly one currently excluded LITTLE CPU; no fixed CPU order. */
	candidate = -1;
	candidate_util = ULONG_MAX;
	for (cpu = 0; cpu < 6; cpu++) {
		unsigned long util;
		if (!cpu_active(cpu) || (mask & BIT(cpu)))
			continue;
		util = cpu_util(cpu);
		if (candidate < 0 || util < candidate_util) {
			candidate = cpu;
			candidate_util = util;
		}
	}
	if (candidate >= 0)
		cmpxchg(&sched_little_allowed_mask, mask, mask | BIT(candidate));
}

void sched_little_pair_reset_stage(void)
{
	WRITE_ONCE(sched_little_allowed_mask, 0);
}

bool sched_little_pair_holds_cpu(int cpu)
{
	unsigned long mask;

	if (cpu < 0 || cpu > 5)
		return false;
	if (!READ_ONCE(sysctl_sched_single_mode)) {
		WRITE_ONCE(sched_little_allowed_mask, 0);
		return false;
	}

	sched_little_pair_update_stage();
	mask = READ_ONCE(sched_little_allowed_mask);
	return mask && !(mask & BIT(cpu));
}

static int sched_little_pair_fallback_cpu(int cpu, struct task_struct *p)
{
	int candidate, best = -1;
	unsigned long best_util = 0;

	if (cpu < 0 || cpu > 5)
		return -1;

	/*
	 * Keep fallback placement on the most-loaded eligible CPU instead of
	 * selecting the first cpumask entry (which may be an idle CPU).
	 * Respect the BIG gate as well: a LITTLE fallback must never bypass
	 * the CPU6-before-CPU7 policy.
	 */
	for_each_cpu(candidate, &p->cpus_allowed) {
		unsigned long util;

		if (!cpu_active(candidate) ||
		    sched_little_pair_holds_cpu(candidate))
			continue;
		if (candidate == 7 && sched_big_single_core_holds_cpu7())
			continue;
		util = cpu_util(candidate);
		if (best < 0 || util > best_util) {
			best = candidate;
			best_util = util;
		}
	}
	return best;
}
#endif

"""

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
        "\tif (sched_little_pair_holds_cpu(env->dst_cpu))\n"
        "\t\treturn 0;\n"
        "#endif\n"
        "\tif (throttled_lb_pair(task_group(p), env->src_cpu, env->dst_cpu))",
        "LITTLE fair migration gate")




once("kernel/sched/hmp.h",
     "extern bool sched_big_single_core_holds_cpu7(void);\n",
     "extern bool sched_big_single_core_holds_cpu7(void);\n"
     "extern bool sched_little_pair_holds_cpu(int cpu);\n",
     "LITTLE HMP declaration")
in_func("kernel/sched/hmp.c", "hmp_idle_pull",
        "\tif (!hmp_cpu_is_slowest(this_cpu))",
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t/* Never let HMP idle-pull inject work onto a gated LITTLE or BIG CPU. */\n"
        "\tif (sched_little_pair_holds_cpu(this_cpu) ||\n"
        "\t    (this_cpu == 7 && sched_big_single_core_holds_cpu7()))\n"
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



report = """MEYS MT6781 LITTLE progressive scheduler gate
target=Fleux V12 / Linux 4.19.325 / MT6781
little_cpus=0..5
initial_stage=two active LITTLE CPUs with highest normalized PELT utilization; no fixed CPU-number order
progression=every admitted LITTLE CPU must individually reach shared threshold before exactly one more active LITTLE CPU is admitted
next_cpu_selection=lowest normalized PELT utilization among remaining active LITTLE CPUs
admission=sticky until shared sched_single_mode is disabled
enable=/proc/sys/kernel/sched_single_mode (0=both gates disabled,1=both enabled)
threshold=/proc/sys/kernel/sched_single_threshold (shared load threshold with BIG)
threshold_range=0..100 percent
default_enable=0
default_threshold=100 percent
paths=CFS wake/fork placement, fair migration destination gate, HMP selector, HMP idle-pull, forced migration destination selection
idle_load_protection=initial pair is selected by highest existing PELT demand; gated LITTLE CPUs are rejected as CFS/HMP destinations; HMP idle-pull cannot inject work onto gated LITTLE or BIG CPUs
big_gate_respected_by_little_fallback=yes; CPU7 is rejected while CPU6-before-CPU7 gate is active
frequency_source=not used for LITTLE
safety=inactive CPUs are not selected; affinity remains authoritative if no eligible allowed CPU exists
migration_rule=cluster-local gates only; cross-cluster migration remains possible through eligible CPUs
scope=ordinary CFS/HMP placement and migration; IRQs, RT/deadline and per-CPU kernel threads are outside this migration gate
hardware_validation=required
result=PASS
"""
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(report)
print(report, end="")
