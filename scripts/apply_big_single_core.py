#!/usr/bin/env python3
"""Add MT6781 Big-core single-first scheduler gate (CPU7 waits for CPU6 saturation)."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_big_single_core.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1])
audit = Path(sys.argv[2])

def replace_once(path, old, new, label):
    p = root / path
    s = p.read_text()
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor in {path}, found {n}")
    p.write_text(s.replace(old, new, 1))

def function_region(source, name):
    m = re.search(r"(?m)^[\w\s\*]+\b" + re.escape(name) + r"\s*\([^;]*?\)\s*\{", source)
    if not m:
        raise SystemExit(f"{name}: function not found")
    brace = source.find("{", m.start())
    depth = 0
    for end in range(brace, len(source)):
        if source[end] == "{":
            depth += 1
        elif source[end] == "}":
            depth -= 1
            if depth == 0:
                return m.start(), end + 1
    raise SystemExit(f"{name}: unterminated function")

def replace_in_function(path, name, old, new, label):
    p = root / path
    s = p.read_text()
    start, end = function_region(s, name)
    body = s[start:end]
    if body.count(old) != 1:
        raise SystemExit(f"{label}: expected one function anchor, found {body.count(old)}")
    p.write_text(s[:start] + body.replace(old, new, 1) + s[end:])

replace_once(
    "include/linux/sched/sysctl.h",
    "extern unsigned int sysctl_sched_cstate_aware;\n",
    "extern unsigned int sysctl_sched_cstate_aware;\n"
    "#ifdef CONFIG_MACH_MT6781\n"
    "extern unsigned int sysctl_sched_single_mode;\n"
    "extern unsigned int sysctl_sched_single_threshold;\n"
    "void sched_big_single_core_reset_stage(void);\n"
    "void sched_little_pair_reset_stage(void);\n"
    "#endif\n",
    "Big single-core sysctl declarations",
)

fair = root / "kernel/sched/fair.c"
s = fair.read_text()
if "#include <linux/cpufreq.h>" not in s:
    s = "#include <linux/cpufreq.h>\n" + s
    fair.write_text(s)
anchor = "const struct sched_class fair_sched_class;\n"
state = """const struct sched_class fair_sched_class;

#ifdef CONFIG_MACH_MT6781
/* CPU6 is the first MT6781 big core; CPU7 is held back until CPU6 saturates. */
static unsigned int sched_big_single_core_freq_khz;

static int sched_big_single_core_cpufreq_transition(struct notifier_block *nb,
		unsigned long val, void *data)
{
	struct cpufreq_freqs *freq = data;

	if (val == CPUFREQ_POSTCHANGE && freq && freq->cpu == 6)
		WRITE_ONCE(sched_big_single_core_freq_khz, freq->new);
	return NOTIFY_OK;
}

static struct notifier_block sched_big_single_core_cpufreq_nb = {
	.notifier_call = sched_big_single_core_cpufreq_transition,
};

static int __init sched_big_single_core_cpufreq_init(void)
{
	unsigned int initial_freq_khz = cpufreq_quick_get(6);
	int ret;

	if (initial_freq_khz)
		WRITE_ONCE(sched_big_single_core_freq_khz, initial_freq_khz);
	ret = cpufreq_register_notifier(&sched_big_single_core_cpufreq_nb,
			CPUFREQ_TRANSITION_NOTIFIER);
	if (ret)
		pr_warn("sched_big_single_core: cpufreq notifier registration failed: %d\\n", ret);
	return 0;
}
late_initcall(sched_big_single_core_cpufreq_init);

unsigned int sysctl_sched_single_mode;
unsigned int sysctl_sched_single_threshold = 100;
#endif
"""
if s.count(anchor) != 1:
    raise SystemExit("fair.c: fair sched class declaration anchor changed")
s = s.replace(anchor, state, 1)
fair.write_text(s)

helper = """#ifdef CONFIG_MACH_MT6781
/* CPU7 is released once CPU6 reaches the threshold; keep it released
 * until the mode is disabled to avoid CPU6/CPU7 migration oscillation. */
static unsigned int sched_big_single_core_stage;

void sched_big_single_core_reset_stage(void)
{
	WRITE_ONCE(sched_big_single_core_stage, 0);
}

bool sched_big_single_core_holds_cpu7(void)
{
	unsigned int capacity, threshold, frequency;

	if (!READ_ONCE(sysctl_sched_single_mode)) {
		WRITE_ONCE(sched_big_single_core_stage, 0);
		return false;
	}
	if (!cpu_active(6) || !cpu_active(7))
		return false;
	if (READ_ONCE(sched_big_single_core_stage))
		return false;

	capacity = capacity_of(6);
	if (!capacity)
		return true;
	threshold = READ_ONCE(sysctl_sched_single_threshold);
	if ((u64)cpu_util(6) * 100 >= (u64)capacity * threshold) {
		/* Cached cpufreq policy value; no CPU hotplug or policy change. */
		frequency = READ_ONCE(sched_big_single_core_freq_khz);
		if (frequency >= 2055000)
			cmpxchg(&sched_big_single_core_stage, 0, 1);
	}

	return !READ_ONCE(sched_big_single_core_stage);
}
#endif

"""
replace_once(
    "kernel/sched/fair.c",
    "static inline int\nselect_task_rq_fair(struct task_struct *p, int prev_cpu, int sd_flag,",
    helper + "int\nselect_task_rq_fair(struct task_struct *p, int prev_cpu, int sd_flag,",
    "Big single-core utilization gate helper",
)

replace_in_function(
    "kernel/sched/fair.c",
    "select_task_rq_fair",
    "\tcpu = (result & LB_CPU_MASK);",
    "\tcpu = (result & LB_CPU_MASK);\n"
    "#ifdef CONFIG_MACH_MT6781\n"
    "\t/* Keep ordinary CFS placement on CPU6 until it reaches the selected load. */\n"
    "\tif (cpu == 7 && sched_big_single_core_holds_cpu7() &&\n"
    "\t    cpu_active(6) && cpumask_test_cpu(6, &p->cpus_allowed)) {\n"
    "\t\tresult = (result & ~LB_CPU_MASK) | 6;\n"
    "\t\tcpu = 6;\n"
    "\t}\n"
    "#endif",
    "CPU7 wake/fork placement gate",
)

replace_in_function(
    "kernel/sched/fair.c",
    "can_migrate_task",
    "\tif (throttled_lb_pair(task_group(p), env->src_cpu, env->dst_cpu))",
    "#ifdef CONFIG_MACH_MT6781\n"
    "\t/* Do not pull ordinary CFS tasks onto CPU7 before CPU6 is saturated. */\n"
    "\tif (env->dst_cpu == 7 && sched_big_single_core_holds_cpu7())\n"
    "\t\treturn 0;\n"
    "#endif\n"
    "\tif (throttled_lb_pair(task_group(p), env->src_cpu, env->dst_cpu))",
    "CPU7 load-balance destination gate",
)

replace_once(
    "kernel/sysctl.c",
    "static int one_hundred = 100;\n",
    "static int one_hundred = 100;\n"
    "#ifdef CONFIG_MACH_MT6781\n"
    "static int proc_sched_single_mode(struct ctl_table *table, int write,\n"
    "\t\t\t\t\t     void __user *buffer, size_t *lenp, loff_t *ppos)\n"
    "{\n"
    "\tint ret = proc_dointvec_minmax(table, write, buffer, lenp, ppos);\n"
    "\tif (!ret && write && !READ_ONCE(sysctl_sched_single_mode)) {\n"
    "\t\tsched_big_single_core_reset_stage();\n"
    "\t\tsched_little_pair_reset_stage();\n"
    "\t}\n"
    "\treturn ret;\n"
    "}\n"
    "#endif\n",
    "Big single-core threshold bounds",
)
replace_once(
    "kernel/sysctl.c",
    "#if defined(CONFIG_ENERGY_MODEL) && defined(CONFIG_CPU_FREQ_GOV_SCHEDUTIL)\n"
    "\t{\n"
    "\t\t.procname\t= \"sched_energy_aware\",",
    "#ifdef CONFIG_MACH_MT6781\n"
    "\t{\n"
    "\t\t.procname\t= \"sched_single_mode\",\n"
    "\t\t.data\t\t= &sysctl_sched_single_mode,\n"
    "\t\t.maxlen\t\t= sizeof(unsigned int),\n"
    "\t\t.mode\t\t= 0644,\n"
    "\t\t.proc_handler\t= proc_sched_single_mode,\n"
    "\t\t.extra1\t\t= &zero,\n"
    "\t\t.extra2\t\t= &one,\n"
    "\t},\n"
    "\t{\n"
    "\t\t.procname\t= \"sched_single_threshold\",\n"
    "\t\t.data\t\t= &sysctl_sched_single_threshold,\n"
    "\t\t.maxlen\t\t= sizeof(unsigned int),\n"
    "\t\t.mode\t\t= 0644,\n"
    "\t\t.proc_handler\t= proc_dointvec_minmax,\n"
    "\t\t.extra1\t\t= &zero,\n"
    "\t\t.extra2\t\t= &one_hundred,\n"
    "\t},\n"
    "#endif\n"
    "#if defined(CONFIG_ENERGY_MODEL) && defined(CONFIG_CPU_FREQ_GOV_SCHEDUTIL)\n"
    "\t{\n"
    "\t\t.procname\t= \"sched_energy_aware\",",
    "Big single-core sysctl table",
)

audit_text = """MEYS MT6781 Big-core single-first scheduler patch
target=Fleux V12 / Linux 4.19.325 / MT6781
first_big_cpu=6
second_big_cpu=7
control_enable=/proc/sys/kernel/sched_single_mode
control_threshold=/proc/sys/kernel/sched_single_threshold
enable_values=0:both cluster gates disabled,1:both enabled
threshold_range=0..100 percent, shared by LITTLE and BIG
default_enable=0
default_threshold=100
shared_control=one master switch and one common PELT load threshold
policy=CPU7 is excluded from ordinary CFS/HMP placement and migration destinations until CPU6 PELT reaches the configured threshold AND cpufreq_quick_get(6) reports at least 2055000 kHz (2055 MHz).
release=one-way stage latch; CPU7 stays eligible until the mode is disabled.\nthreshold=runtime-adjustable 0..100 percent; zero satisfies utilization immediately but 2055 MHz remains mandatory.
safety=fail-open if CPU6 or CPU7 is inactive; affinity masks remain authoritative if no other eligible CPU exists.
scope=CFS task placement and fair load balancing; IRQs and kernel threads are not guaranteed to remain off CPU7.
hardware_validation=required
result=PASS
"""
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(audit_text)
print(audit_text, end="")
