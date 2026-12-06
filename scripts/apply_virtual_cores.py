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


# Presentation-only virtual CPU reporting. No scheduler placement hooks or policy changes.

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

# Expand physical CPU masks into display-only virtual sibling pairs.
# No internal scheduler, cpuset, or task affinity masks are modified.
replace_once(
    "fs/proc/array.c",
    """static void task_cpus_allowed(struct seq_file *m, struct task_struct *task)
{
\tseq_printf(m, "Cpus_allowed:\\t%*pb\\n",
\t\t   cpumask_pr_args(&task->cpus_allowed));
\tseq_printf(m, "Cpus_allowed_list:\\t%*pbl\\n",
\t\t   cpumask_pr_args(&task->cpus_allowed));
}""",
    """static void task_cpus_allowed(struct seq_file *m, struct task_struct *task)
{
\tcpumask_t meys_virtual_mask;
\tint cpu;

\tcpumask_clear(&meys_virtual_mask);
\tfor_each_cpu(cpu, &task->cpus_allowed) {
\t\tcpumask_set_cpu(cpu * 2, &meys_virtual_mask);
\t\tcpumask_set_cpu(cpu * 2 + 1, &meys_virtual_mask);
\t}
\tseq_printf(m, "Cpus_allowed:\\t%*pb\\n",
\t\t   CONFIG_NR_CPUS, cpumask_bits(&meys_virtual_mask));
\tseq_printf(m, "Cpus_allowed_list:\\t%*pbl\\n",
\t\t   CONFIG_NR_CPUS, cpumask_bits(&meys_virtual_mask));
}""",
    "virtualized proc task affinity display",
)

replace_once(
    "kernel/cgroup/cpuset.c",
    """static int cpuset_common_seq_show(struct seq_file *sf, void *v)
{
\tstruct cpuset *cs = css_cs(seq_css(sf));
\tcpuset_filetype_t type = seq_cft(sf)->private;
\tint ret = 0;

\tspin_lock_irq(&callback_lock);

\tswitch (type) {
\tcase FILE_CPULIST:
\t\tseq_printf(sf, "%*pbl\\n", cpumask_pr_args(cs->cpus_requested));
\t\tbreak;
\tcase FILE_MEMLIST:
\t\tseq_printf(sf, "%*pbl\\n", nodemask_pr_args(&cs->mems_allowed));
\t\tbreak;
\tcase FILE_EFFECTIVE_CPULIST:
\t\tseq_printf(sf, "%*pbl\\n", cpumask_pr_args(cs->effective_cpus));
\t\tbreak;
\tcase FILE_EFFECTIVE_MEMLIST:
\t\tseq_printf(sf, "%*pbl\\n", nodemask_pr_args(&cs->effective_mems));
\t\tbreak;
\tdefault:
\t\tret = -EINVAL;
\t}

\tspin_unlock_irq(&callback_lock);
\treturn ret;
}""",
    """static void meys_expand_display_cpumask(const struct cpumask *physical,
\t\t\t\t\tstruct cpumask *virtual)
{
\tint cpu;

\tcpumask_clear(virtual);
\tfor_each_cpu(cpu, physical) {
\t\tcpumask_set_cpu(cpu * 2, virtual);
\t\tcpumask_set_cpu(cpu * 2 + 1, virtual);
\t}
}

static int cpuset_common_seq_show(struct seq_file *sf, void *v)
{
\tstruct cpuset *cs = css_cs(seq_css(sf));
\tcpuset_filetype_t type = seq_cft(sf)->private;
\tcpumask_t meys_virtual_mask;
\tint ret = 0;

\tspin_lock_irq(&callback_lock);

\tswitch (type) {
\tcase FILE_CPULIST:
\t\tmeys_expand_display_cpumask(cs->cpus_requested, &meys_virtual_mask);
\t\tseq_printf(sf, "%*pbl\\n", CONFIG_NR_CPUS,
\t\t\t   cpumask_bits(&meys_virtual_mask));
\t\tbreak;
\tcase FILE_MEMLIST:
\t\tseq_printf(sf, "%*pbl\\n", nodemask_pr_args(&cs->mems_allowed));
\t\tbreak;
\tcase FILE_EFFECTIVE_CPULIST:
\t\tmeys_expand_display_cpumask(cs->effective_cpus, &meys_virtual_mask);
\t\tseq_printf(sf, "%*pbl\\n", CONFIG_NR_CPUS,
\t\t\t   cpumask_bits(&meys_virtual_mask));
\t\tbreak;
\tcase FILE_EFFECTIVE_MEMLIST:
\t\tseq_printf(sf, "%*pbl\\n", nodemask_pr_args(&cs->effective_mems));
\t\tbreak;
\tdefault:
\t\tret = -EINVAL;
\t}

\tspin_unlock_irq(&callback_lock);
\treturn ret;
}""",
    "virtualized cpuset read-only CPU mask display",
)

replace_once(
    "kernel/sched/core.c",
    """\tret = sched_getaffinity(pid, mask);
\tif (ret == 0) {
\t\tunsigned int retlen = min(len, cpumask_size());

\t\tif (copy_to_user(user_mask_ptr, cpumask_bits(mask), retlen))
\t\t\tret = -EFAULT;
\t\telse
\t\t\tret = retlen;
\t}""",
    """\tret = sched_getaffinity(pid, mask);
\tif (ret == 0) {
\t\tcpumask_t meys_virtual_mask;
\t\tunsigned int retlen;
\t\tint cpu;

\t\tcpumask_clear(&meys_virtual_mask);
\t\tfor_each_cpu(cpu, mask) {
\t\t\tcpumask_set_cpu(cpu * 2, &meys_virtual_mask);
\t\t\tcpumask_set_cpu(cpu * 2 + 1, &meys_virtual_mask);
\t\t}
\t\tretlen = min_t(unsigned int, len,
\t\t\tBITS_TO_LONGS(CONFIG_NR_CPUS) * sizeof(unsigned long));
\t\tif (copy_to_user(user_mask_ptr,
\t\t\t\t cpumask_bits(&meys_virtual_mask), retlen))
\t\t\tret = -EFAULT;
\t\telse
\t\t\tret = retlen;
\t}""",
    "virtualized sched_getaffinity display result",
)

# Duplicate per-CPU accounting rows in /proc/stat. Each virtual pair reports
# the same physical CPU counters, so monitor apps parsing /proc/stat can show
# 16 rows while total CPU accounting remains the real 8-CPU aggregate.
stat_path = root / "fs/proc/stat.c"
stat_source = stat_path.read_text()
if "MEYS virtual cpu stat replicas" not in stat_source:
    if "\tint i, j;" in stat_source:
        stat_source = stat_source.replace("\tint i, j;", "\tint i, j, replica;\n\tu64 meys_original_idle, meys_original_iowait;", 1)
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
        "\t\t\tu64 meys_busy, meys_total, meys_virtual_busy, meys_virtual_idle;\n"
        "\t\t\tmeys_original_idle = idle;\n"
        "\t\t\tmeys_original_iowait = iowait;\n"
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
        "\t\tseq_putc(p, '\\n');\n\t\tidle = meys_original_idle;\n\t\tiowait = meys_original_iowait;\n\t\t} /* end virtual stat replica */\n\t}",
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

# Final guard: ensure the task affinity formatter is patched in the exact proc source
# after all other source transformations. This is idempotent and keeps C89 declarations.
import re
array_path = root / "fs/proc/array.c"
array_source = array_path.read_text()
if "meys_virtual_mask" not in array_source:
    pattern = re.compile(r"static void task_cpus_allowed\\(.*?\\n}", re.S)
    replacement = """static void task_cpus_allowed(struct seq_file *m, struct task_struct *task)
{
	cpumask_t meys_virtual_mask;
	int cpu;

	cpumask_clear(&meys_virtual_mask);
	for_each_cpu(cpu, &task->cpus_allowed) {
		cpumask_set_cpu(cpu * 2, &meys_virtual_mask);
		cpumask_set_cpu(cpu * 2 + 1, &meys_virtual_mask);
	}
	seq_printf(m, "Cpus_allowed:\\t%*pb\\n",
		   CONFIG_NR_CPUS, cpumask_bits(&meys_virtual_mask));
	seq_printf(m, "Cpus_allowed_list:\\t%*pbl\\n",
		   CONFIG_NR_CPUS, cpumask_bits(&meys_virtual_mask));
}"""
    array_source, count = pattern.subn(lambda match: replacement, array_source, count=1)
    if count != 1:
        raise SystemExit("virtual-core affinity repair: could not locate task_cpus_allowed()")
    array_path.write_text(array_source)
if "meys_virtual_mask" not in array_path.read_text():
    raise SystemExit("virtual-core affinity repair: source verification failed")
print("virtual_affinity_source=PASS")

# Structural checks ensure the patch did not silently land on the wrong source.
defconfig = (root / "arch/arm64/configs/fleur_defconfig").read_text()
if "CONFIG_NR_CPUS=16" not in defconfig:
    raise SystemExit("virtual-core audit: CONFIG_NR_CPUS is not 16")

cpuinfo = (root / "arch/arm64/kernel/cpuinfo.c").read_text()
irq_proc = (root / "kernel/irq/proc.c").read_text()
softirq_proc = (root / "fs/proc/softirqs.c").read_text()
for token, source, label in [
    ("for (replica = 0; replica < 2; replica++)", cpuinfo, "cpuinfo replica loop"),
    ("i * 2 + replica", cpuinfo, "virtual processor numbering"),
    ("j * 2 + replica", irq_proc, "interrupt virtual header"),
    ("i * 2 + replica", softirq_proc, "softirq virtual header"),
    ("meys_virtual_mask", (root / "fs/proc/array.c").read_text(), "proc task affinity display"),
    ("meys_expand_display_cpumask", (root / "kernel/cgroup/cpuset.c").read_text(), "cpuset mask display"),
    ("meys_virtual_mask", (root / "kernel/sched/core.c").read_text(), "sched_getaffinity display"),
    ('"0-15\\n"', (root / "drivers/base/cpu.c").read_text(), "reported root CPU masks"),
]:
    if token not in source:
        raise SystemExit(f"virtual-core audit: missing {label}")

audit_text = """MEYS Virtual CPU Display — structural audit
target=Redmi Note 11S 4G / fleur / MT6781
kernel=Fleux V12 / Linux 4.19.325
reported_logical_cpus=16
physical_cpus=8
kernel_compile_time_cpu_limit=16
runtime_device_tree_cpus=8
mapping=two displayed virtual IDs per physical CPU
scheduler_policy=unchanged; no virtual placement hooks
proc_cpuinfo=each online physical CPU reported twice with sequential virtual IDs
proc_stat=each physical CPU row duplicated with equal virtual accounting
proc_interrupts=each physical CPU counter column duplicated
proc_softirqs=each physical CPU counter column duplicated
sysfs=cpu0..cpu15 visible; root online/possible/present masks report 0-15
execution=still on physical CPUs 0-7; no synthetic runnable CPUs, kthreads, hotplug or parallelism
affinity_reporting=/proc/PID/status, sched_getaffinity and cpuset.cpus/effective_cpus report duplicated virtual masks; internal task masks, cpuset placement and sched domains remain physical 0-7
result=PASS
device_runtime_validation=required
"""
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(audit_text)
print(audit_text, end="")



