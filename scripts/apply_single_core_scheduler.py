#!/usr/bin/env python3
"""Conservative MT6781 single-core-first scheduler gates for Fleux V12."""
from pathlib import Path
import re, sys
if len(sys.argv) != 3:
    raise SystemExit("usage: apply_single_core_scheduler.py SOURCE_DIR AUDIT_FILE")
root, audit = Path(sys.argv[1]), Path(sys.argv[2])

def once(path, old, new, label):
    p = root / path
    s = p.read_text()
    if s.count(old) != 1:
        raise SystemExit(f"{label}: expected one anchor, found {s.count(old)}")
    p.write_text(s.replace(old, new, 1))

def region(s, name):
    m = re.search(r"(?m)^[\w\s\*]+\b" + re.escape(name) + r"\s*\([^;]*?\)\s*\{", s)
    if not m:
        raise SystemExit(f"{name}: function not found")
    b = s.find("{", m.start())
    depth = 0
    for e in range(b, len(s)):
        if s[e] == "{": depth += 1
        elif s[e] == "}":
            depth -= 1
            if depth == 0: return m.start(), e + 1
    raise SystemExit(f"{name}: unterminated function")

def in_func(path, name, old, new, label):
    p = root / path
    s = p.read_text()
    a, b = region(s, name)
    body = s[a:b]
    if body.count(old) != 1:
        raise SystemExit(f"{label}: expected one function anchor, found {body.count(old)}")
    p.write_text(s[:a] + body.replace(old, new, 1) + s[b:])

once("include/linux/sched/sysctl.h",
     "extern unsigned int sysctl_sched_cstate_aware;\n",
     "extern unsigned int sysctl_sched_cstate_aware;\n"
     "#ifdef CONFIG_MACH_MT6781\nextern int sysctl_sched_single_mode;\n"
     "extern int sysctl_sched_single_threshold;\n"
     "void sched_single_core_reset_stages(void);\n"
     "bool sched_single_cpu_is_blocked(int cpu);\n#endif\n",
     "single-core public declarations")

fair = root / "kernel/sched/fair.c"
s = fair.read_text()
anchor = "const struct sched_class fair_sched_class;\n"
state = anchor + "\n#ifdef CONFIG_MACH_MT6781\nint sysctl_sched_single_mode;\nint sysctl_sched_single_threshold = 100;\n#endif\n"
if s.count(anchor) != 1: raise SystemExit("fair_sched_class anchor changed")
fair.write_text(s.replace(anchor, state, 1))

helpers = r"""
#ifdef CONFIG_MACH_MT6781
int sysctl_sched_single_mode;
int sysctl_sched_single_threshold = 100;
static int sched_big_single_core_stage;
static unsigned long sched_little_allowed_mask;

static unsigned long sched_single_norm_util(int cpu)
{
	unsigned long cap = capacity_of(cpu);
	return cap ? (u64)cpu_util(cpu) * 1024 / cap : 0;
}

static bool sched_single_at_threshold(int cpu)
{
	unsigned long cap = capacity_of(cpu);
	unsigned int threshold = READ_ONCE(sysctl_sched_single_threshold);
	if (!cpu_active(cpu))
		return true;
	if (!cap)
		return false;
	return (u64)cpu_util(cpu) * 100 >= (u64)cap * threshold;
}

static void sched_little_update_stage(void)
{
	unsigned long mask, candidate_util;
	int cpu, candidate;

	if (!READ_ONCE(sysctl_sched_single_mode)) {
		WRITE_ONCE(sched_little_allowed_mask, 0);
		return;
	}
	mask = READ_ONCE(sched_little_allowed_mask);
	if (!mask) {
		unsigned long best = 0;
		int first = -1;
		for (cpu = 0; cpu < 6; cpu++) {
			unsigned long util;
			if (!cpu_active(cpu))
				continue;
			util = sched_single_norm_util(cpu);
			if (first < 0 || util > best) {
				first = cpu;
				best = util;
			}
		}
		if (first < 0)
			return;
		cmpxchg(&sched_little_allowed_mask, 0UL, BIT(first));
		mask = READ_ONCE(sched_little_allowed_mask);
	}
	if (!mask || hweight_long(mask) >= 6)
		return;
	for (cpu = 0; cpu < 6; cpu++)
		if ((mask & BIT(cpu)) && !sched_single_at_threshold(cpu))
			return;

	candidate = -1;
	candidate_util = ULONG_MAX;
	for (cpu = 0; cpu < 6; cpu++) {
		unsigned long util;
		if (!cpu_active(cpu) || (mask & BIT(cpu)))
			continue;
		util = sched_single_norm_util(cpu);
		if (candidate < 0 || util < candidate_util) {
			candidate = cpu;
			candidate_util = util;
		}
	}
	if (candidate >= 0)
		cmpxchg(&sched_little_allowed_mask, mask, mask | BIT(candidate));
}

void sched_single_core_reset_stages(void)
{
	WRITE_ONCE(sched_big_single_core_stage, 0);
	WRITE_ONCE(sched_little_allowed_mask, 0);
}

/* Shared CFS/HMP eligibility gate; CPUs always remain online. */
bool sched_single_cpu_is_blocked(int cpu)
{
	if (!READ_ONCE(sysctl_sched_single_mode) || cpu < 0 ||
	    cpu >= 8 || !cpu_active(cpu))
		return false;
	if (cpu == 7) {
		if (!cpu_active(6) || READ_ONCE(sched_big_single_core_stage))
			return false;
		if (sched_single_at_threshold(6))
			cmpxchg(&sched_big_single_core_stage, 0, 1);
		return !READ_ONCE(sched_big_single_core_stage);
	}
	if (cpu < 6) {
		unsigned long mask;
		sched_little_update_stage();
		mask = READ_ONCE(sched_little_allowed_mask);
		return mask && !(mask & BIT(cpu));
	}
	return false;
}

static bool sched_single_has_eligible_cpu(struct task_struct *p)
{
	int cpu;
	for_each_cpu(cpu, &p->cpus_allowed)
		if (cpu_active(cpu) && !sched_single_cpu_is_blocked(cpu))
			return true;
	return false;
}

/* Prefer a busy eligible CPU in the same cluster, then the other cluster. */
static int sched_single_fallback_cpu(struct task_struct *p, int rejected)
{
	int pass, cpu, best;
	unsigned long best_util;
	int preferred = rejected < 6 ? 0 : 1;
	for (pass = 0; pass < 2; pass++) {
		best = -1;
		best_util = 0;
		for_each_cpu(cpu, &p->cpus_allowed) {
			int cluster = cpu < 6 ? 0 : 1;
			unsigned long util;
			if (cluster != (pass ? 1 - preferred : preferred) ||
			    !cpu_active(cpu) || sched_single_cpu_is_blocked(cpu))
				continue;
			util = sched_single_norm_util(cpu);
			if (best < 0 || util > best_util) {
				best = cpu;
				best_util = util;
			}
		}
		if (best >= 0)
			return best;
	}
	return -1; /* Keep original affinity if it has no eligible alternative. */
}
#endif

"""
# The globals are emitted once above; strip duplicate declarations from helper text.
helpers = helpers.replace("int sysctl_sched_single_mode;\nint sysctl_sched_single_threshold = 100;\n", "", 1)
once("kernel/sched/fair.c",
     "static inline int\nselect_task_rq_fair(struct task_struct *p, int prev_cpu, int sd_flag,",
     helpers + "static inline int\nselect_task_rq_fair(struct task_struct *p, int prev_cpu, int sd_flag,",
     "shared single-core helper insertion")

in_func("kernel/sched/fair.c", "select_task_rq_fair",
        "\tcpu = (result & LB_CPU_MASK);",
        "\tcpu = (result & LB_CPU_MASK);\n"
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t/* Sanitize the final EAS/HMP placement result. */\n"
        "\tif (sched_single_cpu_is_blocked(cpu)) {\n"
        "\t\tint fallback = sched_single_fallback_cpu(p, cpu);\n"
        "\t\tif (fallback >= 0) {\n"
        "\t\t\tresult = (result & ~LB_CPU_MASK) | fallback;\n"
        "\t\t\tcpu = fallback;\n"
        "\t\t}\n"
        "\t}\n#endif",
        "final CFS/EAS/HMP placement gate")

in_func("kernel/sched/fair.c", "can_migrate_task",
        "\tif (throttled_lb_pair(task_group(p), env->src_cpu, env->dst_cpu))",
        "#ifdef CONFIG_MACH_MT6781\n"
        "\tif (sched_single_cpu_is_blocked(env->dst_cpu) &&\n"
        "\t    sched_single_has_eligible_cpu(p))\n"
        "\t\treturn 0;\n#endif\n"
        "\tif (throttled_lb_pair(task_group(p), env->src_cpu, env->dst_cpu))",
        "fair migration destination gate")

once("kernel/sysctl.c", "static int one_hundred = 100;\n",
     "static int one_hundred = 100;\n"
     "#ifdef CONFIG_MACH_MT6781\n"
     "static int proc_sched_single_mode(struct ctl_table *table, int write,\n"
     "\t\t\t\t\t     void __user *buffer, size_t *lenp, loff_t *ppos)\n"
     "{\n"
     "\tint ret = proc_dointvec_minmax(table, write, buffer, lenp, ppos);\n"
     "\tif (!ret && write && !READ_ONCE(sysctl_sched_single_mode))\n"
     "\t\tsched_single_core_reset_stages();\n"
     "\treturn ret;\n"
     "}\n#endif\n",
     "single-core sysctl handler")
once("kernel/sysctl.c",
     "#if defined(CONFIG_ENERGY_MODEL) && defined(CONFIG_CPU_FREQ_GOV_SCHEDUTIL)\n"
     "\t{\n\t\t.procname\t= \"sched_energy_aware\",",
     "#ifdef CONFIG_MACH_MT6781\n"
     "\t{\n\t\t.procname\t= \"sched_single_mode\",\n"
     "\t\t.data\t\t= &sysctl_sched_single_mode,\n"
     "\t\t.maxlen\t\t= sizeof(int),\n\t\t.mode\t\t= 0644,\n"
     "\t\t.proc_handler\t= proc_sched_single_mode,\n"
     "\t\t.extra1\t\t= &zero,\n\t\t.extra2\t\t= &one,\n\t},\n"
     "\t{\n\t\t.procname\t= \"sched_single_threshold\",\n"
     "\t\t.data\t\t= &sysctl_sched_single_threshold,\n"
     "\t\t.maxlen\t\t= sizeof(int),\n"
     "\t\t.mode\t\t= 0644,\n"
     "\t\t.proc_handler\t= proc_dointvec_minmax,\n"
     "\t\t.extra1\t\t= &zero,\n\t\t.extra2\t\t= &one_hundred,\n\t},\n"
     "#endif\n"
     "#if defined(CONFIG_ENERGY_MODEL) && defined(CONFIG_CPU_FREQ_GOV_SCHEDUTIL)\n"
     "\t{\n\t\t.procname\t= \"sched_energy_aware\",",
     "single-core sysctl entries")

hmp_h = root / "kernel/sched/hmp.h"
hs = hmp_h.read_text()
ha = "extern bool sched_smp_initialized;\n"
if hs.count(ha) != 1: raise SystemExit("hmp.h shared declaration anchor changed")
hmp_h.write_text(hs.replace(ha, ha + "#ifdef CONFIG_MACH_MT6781\nextern bool sched_single_cpu_is_blocked(int cpu);\n#endif\n", 1))

in_func("kernel/sched/hmp.c", "hmp_select_cpu",
        "\tcpumask_and(&srcp, &srcp, mask);",
        "\tcpumask_and(&srcp, &srcp, mask);\n"
        "#ifdef CONFIG_MACH_MT6781\n"
        "\t/* Remove gated CPUs before HMP evaluates migration destinations. */\n"
        "\tfor_each_cpu(curr, &srcp)\n"
        "\t\tif (sched_single_cpu_is_blocked(curr))\n"
        "\t\t\tcpumask_clear_cpu(curr, &srcp);\n"
        "#endif",
        "HMP destination eligibility mask")
in_func("kernel/sched/hmp.c", "hmp_select_cpu",
        "\tfor_each_cpu(curr, mask) {",
        "\tfor_each_cpu(curr, &srcp) {",
        "HMP eligible destination iteration")
in_func("kernel/sched/hmp.c", "hmp_idle_pull",
        "\tif (!hmp_cpu_is_slowest(this_cpu))",
        "#ifdef CONFIG_MACH_MT6781\n"
        "\tif (sched_single_cpu_is_blocked(this_cpu))\n"
        "\t\treturn 0;\n#endif\n"
        "\tif (!hmp_cpu_is_slowest(this_cpu))",
        "HMP idle-pull gate")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text("""result=PASS
target=Fleux V12 Linux 4.19.325 MT6781
mode=/proc/sys/kernel/sched_single_mode (0=off,1=on), default=0
threshold=/proc/sys/kernel/sched_single_threshold (0..100), default=100
big=CPU6 first; CPU7 remains online and is filtered from CFS/HMP destinations until CPU6 normalized PELT reaches threshold; sticky admission
little=one busiest active CPU initially; admit exactly one more after all admitted LITTLE CPUs meet threshold; next CPU is least-loaded remaining active CPU using normalized PELT
integration=final CFS/EAS/HMP wake placement, fair migration destinations, HMP active-migration selector, HMP idle-pull
safety=all CPUs remain online; affinity preserved; no eligible CPU in task affinity means original affinity remains authoritative; no cpufreq or filesystem changes
cross_cluster_migration=preserved; fallback prefers eligible CPU in same cluster, then other cluster
reset=writing sched_single_mode=0 resets both stages
hardware_validation=required
""")
print(audit.read_text(), end="")
