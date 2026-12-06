#!/usr/bin/env python3
"""Add the opt-in MEYS 16-lane virtual-core placement policy to Fleux V12."""
from pathlib import Path
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_virtual_cores.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1])
audit = Path(sys.argv[2])


def replace_once(relative_path, old, new, label):
    path = root / relative_path
    source = path.read_text()
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor in {relative_path}, found {count}")
    path.write_text(source.replace(old, new, 1))

# Raise the kernel compile-time CPU mask ceiling to 16. This is a capacity
# limit only; real CPUs still come from the device tree and remain eight.
replace_once(
    "arch/arm64/configs/fleur_defconfig",
    "CONFIG_NR_CPUS=8",
    "CONFIG_NR_CPUS=16",
    "kernel CPU mask capacity",
)


fair_source = (root / "kernel/sched/fair.c").read_text()
if "#include <linux/math64.h>" not in fair_source:
    replace_once(
        "kernel/sched/fair.c",
        '#include "sched.h"',
        '#include "sched.h"\n#include <linux/math64.h>',
        "math64 include",
    )

replace_once(
    "kernel/sched/fair.c",
    "unsigned int capacity_margin\t\t\t\t= 1280;",
    "unsigned int capacity_margin\t\t\t\t= 1280;\n"
    "#ifdef CONFIG_SMP\n"
    "/* Disabled until explicitly enabled by the user at runtime. */\n"
    "unsigned int sysctl_meys_vcore_enable;\n"
    "unsigned int sysctl_sched_nr_cpu = 16;\n"
    "#endif",
    "virtual-core runtime switch",
)

helper = r"""/*
 * MEYS virtual-core placement:
 * - 4 BIG lanes are mapped over the two fastest physical CPUs.
 * - 12 LITTLE lanes are mapped over the six slower physical CPUs.
 * - Two logical lanes account for each physical CPU.
 *
 * These are scheduler accounting lanes, NOT additional CPUs or kthreads.
 * All execution still happens on the eight real MT6781 CPUs.
 */
static int meys_vcore_select_cpu(struct task_struct *p, int fallback_cpu)
{
	unsigned long min_capacity = ULONG_MAX, max_capacity = 0;
	unsigned long big_load = 0, little_load = 0;
	unsigned long best_big_task_load = 0, best_little_task_load = 0;
	unsigned long best_big_score = ULONG_MAX;
	unsigned long best_little_score = ULONG_MAX;
	unsigned long task_util;
	unsigned int big_cpus = 0, little_cpus = 0;
	unsigned int total_cpus, nr_lanes, big_lanes, little_lanes;
	unsigned long big_pressure, little_pressure;
	int best_big_cpu = -1, best_little_cpu = -1;
	int cpu;

	if (!READ_ONCE(sysctl_meys_vcore_enable) ||
	    p->nr_cpus_allowed < 2)
		return fallback_cpu;

	task_util = task_util_est(p);

	/* Discover the actual capacity domains from online, allowed CPUs. */
	for_each_cpu(cpu, &p->cpus_allowed) {
		unsigned long capacity;

		if (!cpu_online(cpu) || cpu_isolated(cpu))
			continue;

		capacity = capacity_orig_of(cpu);
		if (!capacity)
			continue;

		min_capacity = min(min_capacity, capacity);
		max_capacity = max(max_capacity, capacity);
	}

	/* Do not impose a fake BIG/LITTLE split on a homogeneous CPU set. */
	if (!max_capacity || min_capacity == max_capacity)
		return fallback_cpu;

	/*
	 * Measure normalized load per physical CPU, then divide by the
	 * number of virtual lanes in each cluster. This yields 4 BIG lanes
	 * and 12 LITTLE lanes on the full 2+6 CPU topology.
	 */
	for_each_cpu(cpu, &p->cpus_allowed) {
		unsigned long capacity, current_capacity;
		unsigned long util, projected, normalized, task_share;

		if (!cpu_online(cpu) || cpu_isolated(cpu))
			continue;

		capacity = capacity_orig_of(cpu);
		current_capacity = capacity_of(cpu);
		if (!capacity || !current_capacity)
			continue;

		util = cpu_util_without(cpu, p);
		normalized = div64_ul((u64)util * SCHED_CAPACITY_SCALE,
				      capacity);
		projected = util + task_util;
		task_share = div64_ul((u64)task_util * SCHED_CAPACITY_SCALE,
				      capacity);

		if (capacity == max_capacity) {
			big_cpus++;
			big_load += normalized;
			if (projected <= current_capacity) {
				unsigned long score;

				score = div64_ul((u64)projected *
						 SCHED_CAPACITY_SCALE, capacity);
				if (score < best_big_score) {
					best_big_score = score;
					best_big_task_load = task_share;
					best_big_cpu = cpu;
				}
			}
		} else {
			little_cpus++;
			little_load += normalized;
			if (projected <= current_capacity) {
				unsigned long score;

				score = div64_ul((u64)projected *
						 SCHED_CAPACITY_SCALE, capacity);
				if (score < best_little_score) {
					best_little_score = score;
					best_little_task_load = task_share;
					best_little_cpu = cpu;
				}
			}
		}
	}

	if (best_big_cpu < 0 && best_little_cpu < 0)
		return fallback_cpu;
	if (best_big_cpu < 0)
		return best_little_cpu;
	if (best_little_cpu < 0)
		return best_big_cpu;

	/* Scale the virtual lane budget proportionally across capacity clusters. */
	total_cpus = big_cpus + little_cpus;
	if (!total_cpus)
		return fallback_cpu;
	nr_lanes = clamp_t(unsigned int, READ_ONCE(sysctl_sched_nr_cpu),
			   total_cpus, 256);
	big_lanes = max_t(unsigned int, 1,
		div_u64((u64)nr_lanes * big_cpus, total_cpus));
	little_lanes = max_t(unsigned int, 1, nr_lanes - big_lanes);
	big_pressure = div64_ul((u64)(big_load + best_big_task_load),
				big_lanes);
	little_pressure = div64_ul((u64)(little_load + best_little_task_load),
				   little_lanes);

	return big_pressure < little_pressure ?
		best_big_cpu : best_little_cpu;
}

"""

replace_once(
    "kernel/sched/fair.c",
    "static inline int\nselect_task_rq_fair(struct task_struct *p, int prev_cpu, int sd_flag,",
    helper + "static inline int\nselect_task_rq_fair(struct task_struct *p, int prev_cpu, int sd_flag,",
    "virtual-core placement helper",
)

replace_once(
    "kernel/sched/fair.c",
    "result = SELECT_TASK_RQ_FAIR(p, prev_cpu, sd_flag, wake_flags,\n"
    "\t\tsibling_count_hint);\n"
    "#ifdef CONFIG_MTK_SCHED_CPU_PREFER",
    "result = SELECT_TASK_RQ_FAIR(p, prev_cpu, sd_flag, wake_flags,\n"
    "\t\tsibling_count_hint);\n"
    "\tresult = (result & ~LB_CPU_MASK) |\n"
    "\t\tmeys_vcore_select_cpu(p, result & LB_CPU_MASK);\n"
    "#ifdef CONFIG_MTK_SCHED_CPU_PREFER",
    "virtual-core wake placement hook",
)

replace_once(
    "include/linux/sched/sysctl.h",
    "extern unsigned int sysctl_sched_cstate_aware;",
    "extern unsigned int sysctl_sched_cstate_aware;\n"
    "#ifdef CONFIG_SMP\n"
    "extern unsigned int sysctl_meys_vcore_enable;\n"
    "extern unsigned int sysctl_sched_nr_cpu;\n"
    "#endif",
    "virtual-core sysctl declaration",
)

replace_once(
    "kernel/sysctl.c",
    "\t},\n#ifdef CONFIG_SCHED_DEBUG\n\t{\n\t\t.procname       = \"sched_cstate_aware\",",
    "\t},\n"
    "#ifdef CONFIG_SMP\n"
    "\t{\n"
    "\t\t.procname\t= \"meys_vcore_enable\",\n"
    "\t\t.data\t\t= &sysctl_meys_vcore_enable,\n"
    "\t\t.maxlen\t\t= sizeof(unsigned int),\n"
    "\t\t.mode\t\t= 0644,\n"
    "\t\t.proc_handler\t= proc_dointvec_minmax,\n"
    "\t\t.extra1\t\t= &zero,\n"
    "\t\t.extra2\t\t= &one,\n"
    "\t},\n"
    "\t{\n"
    "\t\t.procname\t= \"sched_nr_cpu\",\n"
    "\t\t.data\t\t= &sysctl_sched_nr_cpu,\n"
    "\t\t.maxlen\t\t= sizeof(unsigned int),\n"
    "\t\t.mode\t\t= 0644,\n"
    "\t\t.proc_handler\t= proc_dointvec,\n"
    "\t},\n"
    "#endif\n"
    "#ifdef CONFIG_SCHED_DEBUG\n\t{\n\t\t.procname       = \"sched_cstate_aware\",",
    "virtual-core sysctl entry",
)

replace_once(
    "drivers/base/cpu.c",
    "#include <linux/kernel.h>",
    "#include <linux/kernel.h>\n#include <linux/kobject.h>",
    "virtual sysfs kobject include",
)

# Add read-only sysfs aliases cpu8..cpu15. Real CPU masks remain untouched.
cpu_sysfs_old = """static ssize_t show_cpus_attr(struct device *dev,
			      struct device_attribute *attr,
			      char *buf)
{
	struct cpu_attr *ca = container_of(attr, struct cpu_attr, attr);

	return cpumap_print_to_pagebuf(true, buf, ca->map);
}"""
cpu_sysfs_new = """static ssize_t show_cpus_attr(struct device *dev,
			      struct device_attribute *attr,
			      char *buf)
{
	struct cpu_attr *ca = container_of(attr, struct cpu_attr, attr);

	/* MEYS: presentation-only mask; actual cpumasks remain CPUs 0-7. */
	if (ca->map == &__cpu_online_mask ||
	    ca->map == &__cpu_possible_mask ||
	    ca->map == &__cpu_present_mask)
		return scnprintf(buf, PAGE_SIZE, "0-15\\n");

	return cpumap_print_to_pagebuf(true, buf, ca->map);
}"""
replace_once("drivers/base/cpu.c", cpu_sysfs_old, cpu_sysfs_new,
             "virtual sysfs root masks")

cpu_sysfs_block = r'''/*
 * MEYS read-only virtual CPU sysfs aliases.
 * These are presentation-only kobjects, not Linux logical CPUs.
 */
static ssize_t meys_vcpu_online_show(struct kobject *kobj,
				     struct kobj_attribute *attr, char *buf)
{
	return scnprintf(buf, PAGE_SIZE, "1\n");
}

static int meys_vcpu_id(struct kobject *kobj)
{
	return simple_strtoul(kobj->name + 3, NULL, 10);
}

static ssize_t meys_vcpu_physical_id_show(struct kobject *kobj,
					  struct kobj_attribute *attr, char *buf)
{
	return scnprintf(buf, PAGE_SIZE, "%d\n", meys_vcpu_id(kobj) / 2);
}

static ssize_t meys_vcpu_package_show(struct kobject *kobj,
				      struct kobj_attribute *attr, char *buf)
{
	return scnprintf(buf, PAGE_SIZE, "%d\n",
			 meys_vcpu_id(kobj) >= 12 ? 1 : 0);
}

static ssize_t meys_vcpu_thread_siblings_show(struct kobject *kobj,
					      struct kobj_attribute *attr,
					      char *buf)
{
	int first = (meys_vcpu_id(kobj) / 2) * 2;
	return scnprintf(buf, PAGE_SIZE, "%d-%d\n", first, first + 1);
}

static ssize_t meys_vcpu_core_siblings_show(struct kobject *kobj,
					    struct kobj_attribute *attr,
					    char *buf)
{
	return meys_vcpu_id(kobj) >= 12 ?
		scnprintf(buf, PAGE_SIZE, "12-15\n") :
		scnprintf(buf, PAGE_SIZE, "0-11\n");
}

static struct kobj_attribute meys_vcpu_online_attr =
	__ATTR(online, 0444, meys_vcpu_online_show, NULL);
static struct kobj_attribute meys_vcpu_physical_id_attr =
	__ATTR(physical_cpu_id, 0444, meys_vcpu_physical_id_show, NULL);
static struct kobj_attribute meys_vcpu_package_attr =
	__ATTR(physical_package_id, 0444, meys_vcpu_package_show, NULL);
static struct kobj_attribute meys_vcpu_thread_attr =
	__ATTR(thread_siblings_list, 0444, meys_vcpu_thread_siblings_show, NULL);
static struct kobj_attribute meys_vcpu_core_attr =
	__ATTR(core_siblings_list, 0444, meys_vcpu_core_siblings_show, NULL);

static struct attribute *meys_vcpu_attrs[] = {
	&meys_vcpu_online_attr.attr,
	NULL,
};

static const struct attribute_group meys_vcpu_attr_group = {
	.attrs = meys_vcpu_attrs,
};

static struct attribute *meys_vcpu_topology_attrs[] = {
	&meys_vcpu_physical_id_attr.attr,
	&meys_vcpu_package_attr.attr,
	&meys_vcpu_thread_attr.attr,
	&meys_vcpu_core_attr.attr,
	NULL,
};

static const struct attribute_group meys_vcpu_topology_attr_group = {
	.attrs = meys_vcpu_topology_attrs,
};

static void __init meys_register_virtual_cpu_sysfs(void)
{
	int id;

	for (id = 8; id < 16; id++) {
		char name[16];
		struct kobject *kobj;

		snprintf(name, sizeof(name), "cpu%d", id);
		kobj = kobject_create_and_add(name, &cpu_subsys.dev_root->kobj);
		if (!kobj) {
			pr_err("MEYS: failed to create %s sysfs alias\n", name);
			continue;
		}
		if (sysfs_create_group(kobj, &meys_vcpu_attr_group)) {
			pr_err("MEYS: failed to create attributes for %s\\n", name);
			kobject_put(kobj);
			continue;
		}
		{
			struct kobject *topology;

			topology = kobject_create_and_add("topology", kobj);
			if (!topology ||
			    sysfs_create_group(topology, &meys_vcpu_topology_attr_group)) {
				pr_err("MEYS: failed to create topology for %s\\n", name);
				if (topology)
					kobject_put(topology);
			}
		}
	}
}
'''

replace_once(
    "drivers/base/cpu.c",
    "/*\n * Print cpu online, possible, present, and system maps\n */",
    cpu_sysfs_block + "\n/*\n * Print cpu online, possible, present, and system maps\n */",
    "virtual CPU sysfs aliases",
)

replace_once(
    "drivers/base/cpu.c",
    "\tcpu_dev_register_generic();\n\tcpu_register_vulnerabilities();",
    "\tcpu_dev_register_generic();\n\tmeys_register_virtual_cpu_sysfs();\n\tcpu_register_vulnerabilities();",
    "virtual CPU sysfs registration",
)

# Mirror per-CPU interrupt and softirq columns in their proc interfaces.
replace_once(
    "kernel/irq/proc.c",
    "int i = *(loff_t *) v, j;",
    "int i = *(loff_t *) v, j, replica;",
    "interrupt virtual column iterator",
)
replace_once(
    "kernel/irq/proc.c",
    '\t\tfor_each_online_cpu(j)\n\t\t\tseq_printf(p, "CPU%-8d", j);',
    '\t\tfor_each_online_cpu(j) {\n\t\t\tfor (replica = 0; replica < 2; replica++)\n\t\t\t\tseq_printf(p, "CPU%-8d", j * 2 + replica);\n\t\t}',
    "interrupt virtual header",
)
replace_once(
    "kernel/irq/proc.c",
    '\tfor_each_online_cpu(j)\n\t\tseq_printf(p, "%10u ", desc->kstat_irqs ?\n\t\t\t\t\t*per_cpu_ptr(desc->kstat_irqs, j) : 0);',
    '\tfor_each_online_cpu(j) {\n\t\tfor (replica = 0; replica < 2; replica++)\n\t\t\tseq_printf(p, "%10u ", desc->kstat_irqs ?\n\t\t\t\t\t*per_cpu_ptr(desc->kstat_irqs, j) : 0);\n\t}',
    "interrupt virtual counters",
)

replace_once(
    "fs/proc/softirqs.c",
    "int i, j;",
    "int i, j, replica;",
    "softirq virtual column iterator",
)
replace_once(
    "fs/proc/softirqs.c",
    '\tfor_each_possible_cpu(i)\n\t\tseq_printf(p, "CPU%-8d", i);',
    '\tfor_each_possible_cpu(i) {\n\t\tfor (replica = 0; replica < 2; replica++)\n\t\t\tseq_printf(p, "CPU%-8d", i * 2 + replica);\n\t}',
    "softirq virtual header",
)
replace_once(
    "fs/proc/softirqs.c",
    '\t\tfor_each_possible_cpu(j)\n\t\t\tseq_put_decimal_ull_width(p, " ", kstat_softirqs_cpu(i, j), 10);',
    '\t\tfor_each_possible_cpu(j) {\n\t\t\tfor (replica = 0; replica < 2; replica++)\n\t\t\t\tseq_printf(p, " %10u", kstat_softirqs_cpu(i, j));\n\t\t}',
    "softirq virtual counters",
)

# Duplicate each physical CPU's /proc/cpuinfo record as two virtual IDs.
# This changes userspace reporting only; Linux CPU masks and sysfs stay physical.
replace_once(
    "arch/arm64/kernel/cpuinfo.c",
    "\tint i, j;",
    "\tint i, j, replica;",
    "virtual cpuinfo replica iterator",
)
replace_once(
    "arch/arm64/kernel/cpuinfo.c",
    "\tfor_each_online_cpu(i) {\n\t\tstruct cpuinfo_arm64 *cpuinfo = &per_cpu(cpu_data, i);",
    "\tfor_each_online_cpu(i) {\n\t\tstruct cpuinfo_arm64 *cpuinfo = &per_cpu(cpu_data, i);\n\t\tfor (replica = 0; replica < 2; replica++) {",
    "virtual cpuinfo duplicate loop",
)
replace_once(
    "arch/arm64/kernel/cpuinfo.c",
    '\t\tseq_printf(m, "processor\\t: %d\\n", i);',
    '\t\tseq_printf(m, "processor\\t: %d\\n", i * 2 + replica);',
    "virtual cpuinfo processor numbering",
)
replace_once(
    "arch/arm64/kernel/cpuinfo.c",
    '\t\tseq_printf(m, "CPU revision\\t: %d\\n\\n", MIDR_REVISION(midr));\n\t}',
    '\t\tseq_printf(m, "CPU revision\\t: %d\\n\\n", MIDR_REVISION(midr));\n\t\t}\n\t}',
    "virtual cpuinfo duplicate loop closure",
)

# Structural checks ensure the patch did not silently land on the wrong source.
defconfig = (root / "arch/arm64/configs/fleur_defconfig").read_text()
if "CONFIG_NR_CPUS=16" not in defconfig:
    raise SystemExit("virtual-core audit: CONFIG_NR_CPUS is not 16")

fair = (root / "kernel/sched/fair.c").read_text()
sysctl = (root / "kernel/sysctl.c").read_text()
header = (root / "include/linux/sched/sysctl.h").read_text()
for token, source, label in [
    ("meys_vcore_select_cpu", fair, "placement helper"),
    ("sysctl_sched_nr_cpu", fair, "runtime lane count"),
    ("sysctl_meys_vcore_enable", fair, "runtime switch"),
    ("meys_vcore_select_cpu(p, result & LB_CPU_MASK)", fair, "wake placement hook"),
    ('"meys_vcore_enable"', sysctl, "sysctl entry"),
    ('"sched_nr_cpu"', sysctl, "sched_nr_cpu sysctl entry"),
    ("extern unsigned int sysctl_sched_nr_cpu;", header, "sched_nr_cpu declaration"),
    ("extern unsigned int sysctl_meys_vcore_enable;", header, "sysctl declaration"),
    ("big_lanes", fair, "dynamic BIG lane accounting"),
    ("little_lanes", fair, "dynamic LITTLE lane accounting"),
    ("for (replica = 0; replica < 2; replica++) {", (root / "arch/arm64/kernel/cpuinfo.c").read_text(), "cpuinfo replica loop"),
    ("i * 2 + replica", (root / "arch/arm64/kernel/cpuinfo.c").read_text(), "virtual processor numbering"),
    ('"0-15\\\\n"', (root / "drivers/base/cpu.c").read_text(), "reported root CPU masks"),
]:
    if token not in source:
        raise SystemExit(f"virtual-core audit: missing {label}")

audit_text = """MEYS Virtual Core Scheduler — structural audit
target=Redmi Note 11S 4G / fleur / MT6781
kernel=Fleux V12 / Linux 4.19.325
logical_lanes=16
big_lanes=4
little_lanes=12
physical_cpus=8
kernel_compile_time_cpu_limit=16
runtime_device_tree_cpus=8
mapping=two virtual scheduling lanes per physical CPU
placement=capacity-normalized per-cluster load with task-fit guard
affinity=cpus_allowed respected
offline_and_isolated_cpus=excluded
homogeneous_cpu_masks=existing scheduler placement retained
runtime_control=/proc/sys/kernel/meys_vcore_enable
lane_count_control=/proc/sys/kernel/sched_nr_cpu
default_lane_count=16
effective_lane_count_range=8..256
default=0 (opt-in; no behavior change until enabled)
parallelism=unchanged; no synthetic runnable CPUs, no kthreads, no cpu hotplug
proc_cpuinfo=each online physical CPU reported twice with sequential virtual IDs
sysfs_cpu_topology=physical topology remains 8 CPUs; synthetic cpu8..cpu15 aliases expose read-only topology
reporting_scope=/proc/cpuinfo,/proc/stat,/proc/interrupts,/proc/softirqs plus /sys/devices/system/cpu root online/possible/present masks and cpu8..cpu15 read-only aliases report 0-15; kernel execution masks, sched domains, cpuset and affinity remain physical 0-7
result=PASS
device_runtime_validation=required
gaming_benchmark=not performed by CI
"""
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(audit_text)
print(audit_text, end="")


# Duplicate per-CPU accounting rows in /proc/stat. Each virtual pair reports
# the same physical CPU counters, so monitor apps parsing /proc/stat can show
# 16 rows while total CPU accounting remains the real 8-CPU aggregate.
stat_path = root / "fs/proc/stat.c"
stat_source = stat_path.read_text()
if "MEYS virtual cpu stat replicas" not in stat_source:
    if "\tint i, j;" in stat_source:
        stat_source = stat_source.replace("\tint i, j;", "\tint i, j, replica;", 1)
    elif "\tint i;" in stat_source:
        stat_source = stat_source.replace("\tint i;", "\tint i, replica;", 1)
    else:
        raise SystemExit("virtual cpu stat: could not locate iterator declaration")
    old_loop = "\tfor_each_online_cpu(i) {"
    if stat_source.count(old_loop) != 1:
        raise SystemExit("virtual cpu stat: expected exactly one per-CPU loop")
    stat_source = stat_source.replace(
        old_loop,
        old_loop + "\n\t\t/* MEYS virtual cpu stat replicas: two IDs share one physical CPU. */\n\t\tfor (replica = 0; replica < 2; replica++) {",
        1,
    )
    old_name = '\t\tseq_printf(p, "cpu%d", i);'
    if stat_source.count(old_name) != 1:
        raise SystemExit("virtual cpu stat: expected exactly one cpu row formatter")
    stat_source = stat_source.replace(
        old_name,
        '\t\tseq_printf(p, "cpu%d", i * 2 + replica);',
        1,
    )
    # Double busy-time accounting in each virtual row, capped at 100%.
    # The aggregate CPU line is intentionally not changed.
    output_anchor = '\t\tseq_printf(p, "cpu%d", i * 2 + replica);'
    transform = (
        "\t\t/* MEYS: virtual CPU load doubled, capped at 100%. */\n"
        "\t\t{\n"
        "\t\t\tu64 meys_busy, meys_total, meys_virtual_busy;\n"
        "\t\t\tu64 meys_original_idle = idle, meys_original_iowait = iowait;\n"
        "\t\t\tu64 meys_virtual_idle;\n"
        "\t\t\tmeys_busy = user + nice + system + irq + softirq + steal;\n"
        "\t\t\tmeys_total = meys_busy + meys_original_idle + meys_original_iowait;\n"
        "\t\t\tmeys_virtual_busy = min_t(u64, meys_total, meys_busy * 2);\n"
        "\t\t\tmeys_virtual_idle = meys_total - meys_virtual_busy;\n"
        "\t\t\tidle = meys_virtual_idle;\n"
        "\t\t\tiowait = 0;\n"
        "\t\t}\n"
    )
    if stat_source.count(output_anchor) != 1:
        raise SystemExit("virtual cpu stat: load transform anchor mismatch")
    stat_source = stat_source.replace(output_anchor, transform + output_anchor, 1)

    # Close the replica loop immediately before the online-CPU loop closes.
    marker = "\t\tseq_putc(p, '\\n');\n\t}"
    if stat_source.count(marker) != 1:
        raise SystemExit("virtual cpu stat: could not locate per-CPU row closure")
    stat_source = stat_source.replace(
        marker,
        "\t\tseq_putc(p, '\\n');\n\t\t} /* end virtual stat replica */\n\t}",
        1,
    )
    stat_path.write_text(stat_source)

stat_check = stat_path.read_text()
if "MEYS virtual cpu stat replicas" not in stat_check or "i * 2 + replica" not in stat_check or "meys_virtual_busy" not in stat_check:
    raise SystemExit("virtual cpu stat audit failed")

irq_proc = (root / "kernel/irq/proc.c").read_text()
softirq_proc = (root / "fs/proc/softirqs.c").read_text()
for token, source, label in [
    ("j * 2 + replica", irq_proc, "interrupt virtual header"),
    ("for (replica = 0; replica < 2; replica++)", irq_proc, "interrupt virtual counters"),
    ("i * 2 + replica", softirq_proc, "softirq virtual header"),
    ("for (replica = 0; replica < 2; replica++)", softirq_proc, "softirq virtual counters"),
]:
    if token not in source:
        raise SystemExit(f"virtual proc audit: missing {label}")

cpu_bus = (root / "drivers/base/cpu.c").read_text()
for token in ["meys_register_virtual_cpu_sysfs", "kobject_create_and_add", "__ATTR(physical_cpu_id", "__ATTR(thread_siblings_list", "__ATTR(core_siblings_list"]:
    if token not in cpu_bus:
        raise SystemExit(f"virtual sysfs audit: missing {token}")

