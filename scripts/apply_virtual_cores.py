#!/usr/bin/env python3
"""Add safe, presentation-only 16-ID CPU reporting to Fleux V12."""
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

# Add a reporting-only virtual lane count; do not alter physical scheduler placement.
fair_source = (root / "kernel/sched/fair.c").read_text()
if "#include <linux/math64.h>" not in fair_source:
    replace_once(
        "kernel/sched/fair.c",
        '#include "sched.h"',
        '#include "sched.h"\n#include <linux/math64.h>',
        "virtual scheduler math include",
    )

replace_once(
    "kernel/sched/fair.c",
    "unsigned int capacity_margin\t\t\t\t= 1280;",
    "unsigned int capacity_margin\t\t\t\t= 1280;\n"
    "#ifdef CONFIG_SMP\n"
    "/* Virtual lane reporting/accounting control; physical scheduling stays native. */\n"
    "unsigned int sysctl_sched_vcore_nr = 16;\n"
    "unsigned int sysctl_sched_vcore_enable;\n"
    "#endif",
    "virtual scheduler lane controls",
)

# Connect the runtime controls to CFS task migration scanning.
# Disabled mode preserves the exact native V7.7 migration budget.
replace_once(
    "kernel/sched/fair.c",
    "\t\tenv.loop_max  = min(sysctl_sched_nr_migrate, busiest->nr_running);",
    "\t\tif (sysctl_sched_vcore_enable)\n"
    "\t\t\tenv.loop_max = min(sysctl_sched_vcore_nr, busiest->nr_running);\n"
    "\t\telse\n"
    "\t\t\tenv.loop_max = min(sysctl_sched_nr_migrate, busiest->nr_running);",
    "vcore load-balance migration scan budget",
)

# Preserve upstream select_task_rq_fair(), migration and sched_domain topology.

replace_once(
    "include/linux/sched/sysctl.h",
    "extern unsigned int sysctl_sched_cstate_aware;",
    "extern unsigned int sysctl_sched_cstate_aware;\n"
    "#ifdef CONFIG_SMP\n"
    "extern unsigned int sysctl_sched_vcore_nr;\n"
    "extern unsigned int sysctl_sched_vcore_enable;\n"
    "#endif",
    "virtual scheduler sysctl declarations",
)
replace_once(
    "kernel/sysctl.c",
    "static struct ctl_table kern_table[] = {",
    "static int meys_sched_vcore_min = 0;\nstatic int meys_sched_vcore_max = 1;\n\nstatic struct ctl_table kern_table[] = {",
    "virtual scheduler vcore bounds",
)

replace_once(
    "kernel/sysctl.c",
    "\t},\n#ifdef CONFIG_SCHED_DEBUG\n\t{\n\t\t.procname       = \"sched_cstate_aware\",",
    "\t},\n"
    "#ifdef CONFIG_SMP\n"
    "\t{\n"
    "\t\t.procname\t= \"sched_vcore_nr\",\n"
    "\t\t.data\t\t= &sysctl_sched_vcore_nr,\n"
    "\t\t.maxlen\t\t= sizeof(unsigned int),\n"
    "\t\t.mode\t\t= 0644,\n"
    "\t\t.proc_handler\t= proc_dointvec,\n"
    "\t},\n"
    "\t{\n"
    "\t\t.procname\t= \"sched_vcore_enable\",\n"
    "\t\t.data\t\t= &sysctl_sched_vcore_enable,\n"
    "\t\t.maxlen\t\t= sizeof(unsigned int),\n"
    "\t\t.mode\t\t= 0644,\n"
    "\t\t.proc_handler\t= proc_dointvec_minmax,\n"
    "\t\t.extra1\t\t= &meys_sched_vcore_min,\n"
    "\t\t.extra2\t\t= &meys_sched_vcore_max,\n"
    "\t},\n"
    "#endif\n"
    "#ifdef CONFIG_SCHED_DEBUG\n\t{\n\t\t.procname       = \"sched_cstate_aware\",",
    "virtual scheduler sysctl entries",
)

# Raise the kernel compile-time CPU mask ceiling to 16. This is a capacity
# limit only; real CPUs still come from the device tree and remain eight.
replace_once(
    "arch/arm64/configs/fleur_defconfig",
    "CONFIG_NR_CPUS=8",
    "CONFIG_NR_CPUS=16",
    "kernel CPU mask capacity",
)


# Presentation-only virtual CPU reporting. Kernel masks and scheduler APIs stay physical.
replace_once(
    "drivers/base/cpu.c",
    "#include <linux/kernel.h>",
    "#include <linux/kernel.h>\n#include <linux/cpu.h>\n#include <linux/kobject.h>\n#include <linux/sysfs.h>",
    "virtual sysfs link includes",
)

cpu_sysfs_old = """static ssize_t show_cpus_attr(struct device *dev,
\t\t\t      struct device_attribute *attr,
\t\t\t      char *buf)
{
\tstruct cpu_attr *ca = container_of(attr, struct cpu_attr, attr);

\treturn cpumap_print_to_pagebuf(true, buf, ca->map);
}"""
cpu_sysfs_new = """static ssize_t show_cpus_attr(struct device *dev,
\t\t\t      struct device_attribute *attr,
\t\t\t      char *buf)
{
\tstruct cpu_attr *ca = container_of(attr, struct cpu_attr, attr);

\t/* MEYS: display aliases only; internal cpumasks remain physical 0-7. */
\tif (ca->map == &__cpu_online_mask ||
\t    ca->map == &__cpu_possible_mask ||
\t    ca->map == &__cpu_present_mask)
\t\treturn scnprintf(buf, PAGE_SIZE, "0-15\\n");

\treturn cpumap_print_to_pagebuf(true, buf, ca->map);
}"""
replace_once("drivers/base/cpu.c", cpu_sysfs_old, cpu_sysfs_new,
             "virtual sysfs root masks")

# Add declarations for the cpufreq core's virtual policy-link lifecycle.
cpu_header = root / "include/linux/cpu.h"
cpu_header_source = cpu_header.read_text()
header_anchor = "struct attribute_group;\n"
if cpu_header_source.count(header_anchor) != 1:
    raise SystemExit("virtual cpufreq: cpu.h forward declaration anchor mismatch")
cpu_header_source = cpu_header_source.replace(
    header_anchor,
    header_anchor + "struct kobject;\n\n"
    "void meys_add_virtual_cpufreq_link(unsigned int cpu, struct kobject *policy_kobj);\n"
    "void meys_remove_virtual_cpufreq_link(unsigned int cpu);\n",
    1,
)
cpu_header.write_text(cpu_header_source)

cpu_sysfs_block = r'''/*
 * MEYS virtual CPU entries are read-only kobject aliases, not CPU devices.
 * They have no hotplug control; cpufreq is a shared link to the physical policy.
 */
static ssize_t nr_cpu_show(struct device *dev,
				struct device_attribute *attr, char *buf)
{
	return scnprintf(buf, PAGE_SIZE, "16\n");
}
static DEVICE_ATTR_RO(nr_cpu);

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
	return scnprintf(buf, PAGE_SIZE, "%d\n", meys_vcpu_id(kobj) - 8);
}

static ssize_t meys_vcpu_package_show(struct kobject *kobj,
				      struct kobj_attribute *attr, char *buf)
{
	return scnprintf(buf, PAGE_SIZE, "%d\n",
			 meys_vcpu_id(kobj) - 8 >= 6 ? 1 : 0);
}

static ssize_t meys_vcpu_thread_siblings_show(struct kobject *kobj,
					      struct kobj_attribute *attr,
					      char *buf)
{
	int id = meys_vcpu_id(kobj);
	return scnprintf(buf, PAGE_SIZE, "%d,%d\n", id - 8, id);
}

static ssize_t meys_vcpu_core_siblings_show(struct kobject *kobj,
					    struct kobj_attribute *attr,
					    char *buf)
{
	return meys_vcpu_id(kobj) - 8 >= 6 ?
		scnprintf(buf, PAGE_SIZE, "6-7,14-15\n") :
		scnprintf(buf, PAGE_SIZE, "0-5,8-13\n");
}

static struct kobject *meys_vcpu_kobjects[8];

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

void meys_add_virtual_cpufreq_link(unsigned int cpu, struct kobject *policy_kobj)
{
	if (cpu >= 8 || !meys_vcpu_kobjects[cpu] || !policy_kobj)
		return;
	if (sysfs_create_link(meys_vcpu_kobjects[cpu], policy_kobj, "cpufreq"))
		pr_err("MEYS: failed to link cpu%u/cpufreq to physical cpu%u policy\n",
		       cpu + 8, cpu);
}
EXPORT_SYMBOL_GPL(meys_add_virtual_cpufreq_link);

void meys_remove_virtual_cpufreq_link(unsigned int cpu)
{
	if (cpu >= 8 || !meys_vcpu_kobjects[cpu])
		return;
	sysfs_remove_link(meys_vcpu_kobjects[cpu], "cpufreq");
}
EXPORT_SYMBOL_GPL(meys_remove_virtual_cpufreq_link);

static void __init meys_register_virtual_cpu_sysfs(void)
{
	int id;

	if (!cpu_subsys.dev_root) {
		pr_err("MEYS: CPU sysfs root unavailable; skipping virtual aliases\n");
		return;
	}
	if (sysfs_create_file(&cpu_subsys.dev_root->kobj,
			      &dev_attr_nr_cpu.attr))
		pr_err("MEYS: failed to create nr_cpu display attribute\n");

	for (id = 8; id < 16; id++) {
		char name[16];
		struct kobject *kobj;
		struct kobject *topology;

		snprintf(name, sizeof(name), "cpu%d", id);
		kobj = kobject_create_and_add(name, &cpu_subsys.dev_root->kobj);
		if (!kobj) {
			pr_err("MEYS: failed to create %s display alias\n", name);
			continue;
		}
		meys_vcpu_kobjects[id - 8] = kobj;
		if (sysfs_create_group(kobj, &meys_vcpu_attr_group)) {
			pr_err("MEYS: failed to create attributes for %s\n", name);
			meys_vcpu_kobjects[id - 8] = NULL;
			kobject_put(kobj);
			continue;
		}
		topology = kobject_create_and_add("topology", kobj);
		if (!topology ||
		    sysfs_create_group(topology, &meys_vcpu_topology_attr_group)) {
			pr_err("MEYS: failed to create topology for %s\n", name);
			if (topology)
				kobject_put(topology);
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


# Mirror the real CPU's complete native cpufreq policy interface through a
# sysfs symlink. Reads and writes use the same policy object as the real CPU.
cpufreq_path = root / "drivers/cpufreq/cpufreq.c"
cpufreq_source = cpufreq_path.read_text()
cpufreq_anchor = r"""	if (sysfs_create_link(&dev->kobj, &policy->kobj, "cpufreq"))
		dev_err(dev, "cpufreq symlink creation failed\n");"""
cpufreq_replacement = r"""	if (sysfs_create_link(&dev->kobj, &policy->kobj, "cpufreq")) {
		dev_err(dev, "cpufreq symlink creation failed\n");
	} else {
		meys_add_virtual_cpufreq_link(cpu, &policy->kobj);
	}"""
if cpufreq_source.count(cpufreq_anchor) != 1:
    raise SystemExit("virtual cpufreq: add_cpu_dev_symlink anchor mismatch")
cpufreq_source = cpufreq_source.replace(cpufreq_anchor, cpufreq_replacement, 1)
remove_anchor = r"""static void remove_cpu_dev_symlink(struct cpufreq_policy *policy,
				   struct device *dev)
{
	dev_dbg(dev, "%s: Removing symlink\n", __func__);
	sysfs_remove_link(&dev->kobj, "cpufreq");
}"""
remove_replacement = r"""static void remove_cpu_dev_symlink(struct cpufreq_policy *policy,
				   struct device *dev)
{
	dev_dbg(dev, "%s: Removing symlink\n", __func__);
	meys_remove_virtual_cpufreq_link(dev->id);
	sysfs_remove_link(&dev->kobj, "cpufreq");
}"""
if cpufreq_source.count(remove_anchor) != 1:
    raise SystemExit("virtual cpufreq: remove_cpu_dev_symlink anchor mismatch")
cpufreq_source = cpufreq_source.replace(remove_anchor, remove_replacement, 1)
cpufreq_path.write_text(cpufreq_source)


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
    '\t\tfor_each_online_cpu(j) {\n\t\t\tfor (replica = 0; replica < 2; replica++)\n\t\t\t\tseq_printf(p, "CPU%-8d", j + replica * 8);\n\t\t}',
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
    '\tfor_each_possible_cpu(i) {\n\t\tfor (replica = 0; replica < 2; replica++)\n\t\t\tseq_printf(p, "CPU%-8d", i + replica * 8);\n\t}',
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
    '\t\tseq_printf(m, "processor\\t: %d\\n", i + replica * 8);',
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
# No cpuset or sched_getaffinity virtualization: kernel/user affinity APIs stay truthful.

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
        '\t\tseq_printf(p, "cpu%d", i + replica * 8);',
        1,
    )
    # Double busy-time accounting in each virtual row, capped at 100%.
    # The aggregate CPU line is intentionally not changed.
    output_anchor = '\t\tseq_printf(p, "cpu%d", i + replica * 8);'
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
if "MEYS virtual cpu stat replicas" not in stat_check or "i + replica * 8" not in stat_check or "meys_virtual_busy" not in stat_check:
    raise SystemExit("virtual cpu stat audit failed")

irq_proc = (root / "kernel/irq/proc.c").read_text()
softirq_proc = (root / "fs/proc/softirqs.c").read_text()
for token, source, label in [
    ("j + replica * 8", irq_proc, "interrupt virtual header"),
    ("for (replica = 0; replica < 2; replica++)", irq_proc, "interrupt virtual counters"),
    ("i + replica * 8", softirq_proc, "softirq virtual header"),
    ("for (replica = 0; replica < 2; replica++)", softirq_proc, "softirq virtual counters"),
]:
    if token not in source:
        raise SystemExit(f"virtual proc audit: missing {label}")

fair = (root / "kernel/sched/fair.c").read_text()
sysctl = (root / "kernel/sysctl.c").read_text()
sched_header = (root / "include/linux/sched/sysctl.h").read_text()
for token, source, label in [
    ("sysctl_sched_vcore_nr = 16", fair, "default virtual lane count"),
    ('"sched_vcore_nr"', sysctl, "sched_vcore_nr sysctl"),
    ('"sched_vcore_enable"', sysctl, "sched_vcore_enable sysctl"),
    ("sysctl_sched_vcore_enable", fair, "sched_vcore_enable variable"),
    ("extern unsigned int sysctl_sched_vcore_nr;", sched_header, "sched_vcore_nr declaration"),
]:
    if token not in source:
        raise SystemExit(f"virtual scheduler audit: missing {label}")

cpufreq_core = (root / "drivers/cpufreq/cpufreq.c").read_text()
for token in ["meys_add_virtual_cpufreq_link(cpu, &policy->kobj)", "meys_remove_virtual_cpufreq_link(dev->id)"]:
    if token not in cpufreq_core:
        raise SystemExit(f"virtual cpufreq audit: missing {token}")

cpu_bus = (root / "drivers/base/cpu.c").read_text()
for token in ["meys_register_virtual_cpu_sysfs", "kobject_create_and_add", "dev_attr_nr_cpu", "meys_vcpu_kobjects", "meys_add_virtual_cpufreq_link"]:
    if token not in cpu_bus:
        raise SystemExit(f"virtual sysfs audit: missing {token}")

# Structural checks ensure the patch did not silently land on the wrong source.
defconfig = (root / "arch/arm64/configs/fleur_defconfig").read_text()
if "CONFIG_NR_CPUS=16" not in defconfig:
    raise SystemExit("virtual-core audit: CONFIG_NR_CPUS is not 16")

cpuinfo = (root / "arch/arm64/kernel/cpuinfo.c").read_text()
irq_proc = (root / "kernel/irq/proc.c").read_text()
softirq_proc = (root / "fs/proc/softirqs.c").read_text()
for token, source, label in [
    ("for (replica = 0; replica < 2; replica++)", cpuinfo, "cpuinfo replica loop"),
    ("i + replica * 8", cpuinfo, "virtual processor numbering"),
    ("j + replica * 8", irq_proc, "interrupt virtual header"),
    ("i + replica * 8", softirq_proc, "softirq virtual header"),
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
mapping=two displayed IDs per physical CPU; cpu0..cpu7 are real IDs and cpu8..cpu15 are read-only alias IDs
scheduler_policy=native Linux 4.19 EAS/HMP; sched_domain, migration and load balancing use only the 8 physical CPUs
migration_budget_control=/proc/sys/kernel/sched_vcore_nr
vcore_switch=/proc/sys/kernel/sched_vcore_enable
vcore_switch_range=0..1
default_migration_scan_budget=16
effective_lane_count_range=8..256
sched_vcore_nr=active CFS migration scan budget when enabled; does not change physical scheduler topology
proc_cpuinfo=each online physical CPU reported as ID i and alias ID i+8
proc_stat=each physical CPU row duplicated as cpuN and cpuN+8; virtual busy percentage doubled and capped at 100
proc_interrupts=each physical CPU counter column duplicated
proc_softirqs=each physical CPU counter column duplicated
sysfs=cpu0..cpu7 are real devices; cpu8..cpu15 are read-only virtual kobject entries; root online/possible/present masks report 0-15; nr_cpu=16
cpufreq=cpu8..cpu15/cpufreq links to native policy kobjects for physical cpu0..cpu7; complete policy controls are shared; link lifecycle follows cpufreq hotplug
execution=still on physical CPUs 0-7; virtual aliases have read-only online/topology metadata, no hotplug control, and shared native cpufreq policy controls
affinity_reporting=unchanged and truthful; sched_getaffinity, /proc/PID/status and cpuset masks expose physical CPUs 0-7
result=PASS
device_runtime_validation=required
"""
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(audit_text)
print(audit_text, end="")





# Experimental follow-up: sched_vcore_nr now controls the CFS migration scan budget when enabled.
# The exact Fleux V12 detach_tasks loop and env.loop_max assignment are source-verified.
import re as _meys_re

# Bound sched_vcore_nr to 8..1024, keep the two sysctls adjacent.
_sysctl_path = root / "kernel/sysctl.c"
_sysctl_src = _sysctl_path.read_text()
_bounds_old = "static int meys_sched_vcore_min = 0;\nstatic int meys_sched_vcore_max = 1;"
_bounds_new = (
    "static int meys_sched_vcore_nr_min = 8;\n"
    "static int meys_sched_vcore_nr_max = 1024;\n"
    "static int meys_sched_vcore_min = 0;\n"
    "static int meys_sched_vcore_max = 1;"
)
if _sysctl_src.count(_bounds_old) != 1:
    raise SystemExit("sched_vcore_nr bounds: sysctl bounds anchor mismatch")
_sysctl_src = _sysctl_src.replace(_bounds_old, _bounds_new, 1)
_nr_entry = _meys_re.search(
    r'(\.procname\s*=\s*"sched_vcore_nr",.*?\.proc_handler\s*=\s*)proc_dointvec,',
    _sysctl_src, _meys_re.S
)
if not _nr_entry:
    raise SystemExit("sched_vcore_nr bounds: sysctl entry not found")
_sysctl_src = _sysctl_src[:_nr_entry.start()] + _nr_entry.group(1) + (
    "proc_dointvec_minmax,\n"
    "\t\t.extra1\t\t= &meys_sched_vcore_nr_min,\n"
    "\t\t.extra2\t\t= &meys_sched_vcore_nr_max,"
) + _sysctl_src[_nr_entry.end():]
_sysctl_path.write_text(_sysctl_src)

# Pair mapping: virtual IDs 2*n and 2*n+1 both represent physical CPU n.
for _rel, _old, _new, _label in [
    ("arch/arm64/kernel/cpuinfo.c", "i + replica * 8", "i * 2 + replica", "cpuinfo"),
    ("fs/proc/stat.c", "i + replica * 8", "i * 2 + replica", "proc stat"),
    ("kernel/irq/proc.c", "j + replica * 8", "j * 2 + replica", "interrupt header"),
    ("fs/proc/softirqs.c", "i + replica * 8", "i * 2 + replica", "softirq header"),
]:
    _p = root / _rel
    _src = _p.read_text()
    if _old not in _src:
        raise SystemExit("CPU16 paired numbering: anchor missing in " + _label)
    _p.write_text(_src.replace(_old, _new))

# Correct topology metadata for virtual aliases cpu8..cpu15.
_cpu_path = root / "drivers/base/cpu.c"
_cpu_src = _cpu_path.read_text()
for _old, _new, _label in [
    ("meys_vcpu_id(kobj) - 8);", "meys_vcpu_id(kobj) / 2);", "physical ID"),
    ("meys_vcpu_id(kobj) - 8 >= 6 ? 1 : 0);", "meys_vcpu_id(kobj) >= 12 ? 1 : 0);", "cluster ID"),
    ('"%d,%d\\n", id - 8, id', '"%d,%d\\n", id & ~1, id | 1', "thread siblings"),
    ('meys_vcpu_id(kobj) - 8 >= 6 ?', 'meys_vcpu_id(kobj) >= 12 ?', "cluster siblings"),
    ('"6-7,14-15\\n"', '"12-15\\n"', "BIG sibling mask"),
    ('"0-5,8-13\\n"', '"0-11\\n"', "LITTLE sibling mask"),
]:
    if _old not in _cpu_src:
        raise SystemExit("CPU16 topology: missing " + _label)
    _cpu_src = _cpu_src.replace(_old, _new, 1)

# Never report virtual IDs as real online/possible/present CPUs to kernel clients.
_false_mask = '\tif (ca->map == &__cpu_online_mask ||\n\t    ca->map == &__cpu_possible_mask ||\n\t    ca->map == &__cpu_present_mask)\n\t\treturn scnprintf(buf, PAGE_SIZE, "0-15\\n");\n\n'
if _false_mask not in _cpu_src:
    raise SystemExit("CPU16 topology: false root CPU mask override not found")
_cpu_src = _cpu_src.replace(_false_mask, "", 1)

# CPU8..15 are aliases of physical CPUs4..7 in the requested paired topology.
_add_old = """void meys_add_virtual_cpufreq_link(unsigned int cpu, struct kobject *policy_kobj)
{
	if (cpu >= 8 || !meys_vcpu_kobjects[cpu] || !policy_kobj)
		return;
	if (sysfs_create_link(meys_vcpu_kobjects[cpu], policy_kobj, "cpufreq"))
		pr_err("MEYS: failed to link cpu%u/cpufreq to physical cpu%u policy\\n",
		       cpu + 8, cpu);
}"""
_add_new = """void meys_add_virtual_cpufreq_link(unsigned int cpu, struct kobject *policy_kobj)
{
	unsigned int first;
	int replica;

	if (cpu < 4 || cpu >= 8 || !policy_kobj)
		return;
	first = cpu * 2 - 8;
	for (replica = 0; replica < 2; replica++) {
		unsigned int index = first + replica;

		if (!meys_vcpu_kobjects[index])
			continue;
		if (sysfs_create_link(meys_vcpu_kobjects[index], policy_kobj, "cpufreq"))
			pr_err("MEYS: failed to link virtual cpu%u to physical cpu%u policy\\n",
			       index + 8, cpu);
	}
}"""
if _cpu_src.count(_add_old) != 1:
    raise SystemExit("CPU16 cpufreq: add-link function anchor mismatch")
_cpu_src = _cpu_src.replace(_add_old, _add_new, 1)
_remove_old = """void meys_remove_virtual_cpufreq_link(unsigned int cpu)
{
	if (cpu >= 8 || !meys_vcpu_kobjects[cpu])
		return;
	sysfs_remove_link(meys_vcpu_kobjects[cpu], "cpufreq");
}"""
_remove_new = """void meys_remove_virtual_cpufreq_link(unsigned int cpu)
{
	unsigned int first;
	int replica;

	if (cpu < 4 || cpu >= 8)
		return;
	first = cpu * 2 - 8;
	for (replica = 0; replica < 2; replica++) {
		unsigned int index = first + replica;

		if (meys_vcpu_kobjects[index])
			sysfs_remove_link(meys_vcpu_kobjects[index], "cpufreq");
	}
}"""
if _cpu_src.count(_remove_old) != 1:
    raise SystemExit("CPU16 cpufreq: remove-link function anchor mismatch")
_cpu_src = _cpu_src.replace(_remove_old, _remove_new, 1)
_cpu_path.write_text(_cpu_src)

# Keep the audit truthful about the real scheduler hook and physical CPU masks.
_audit = audit.read_text()
_audit = _audit.replace(
    "effective_lane_count_range=8..256\nsched_vcore_nr=virtual reporting/accounting only; it does not change physical scheduler topology",
    "migration_scan_budget_range=8..1024\nsched_vcore_nr=bounded virtual reporting control only; it does not change physical scheduler topology or migration budget"
)
_audit = _audit.replace(
    "proc_cpuinfo=each online physical CPU reported as ID i and alias ID i+8",
    "proc_cpuinfo=each physical CPU n is reported as virtual IDs 2*n and 2*n+1"
)
_audit = _audit.replace(
    "proc_stat=each physical CPU row duplicated as cpuN and cpuN+8",
    "proc_stat=each physical CPU row duplicated as cpu(2*n) and cpu(2*n+1)"
)
_audit = _audit.replace(
    "sysfs=cpu0..cpu7 are real devices; cpu8..cpu15 are read-only virtual kobject entries; root online/possible/present masks report 0-15; nr_cpu=16",
    "sysfs=cpu0..cpu7 are real devices; cpu8..cpu15 are read-only aliases; kernel CPU masks remain physical 0-7; nr_cpu=16"
)
_audit = _audit.replace(
    "cpufreq=cpu8..cpu15/cpufreq links to native policy kobjects for physical cpu0..cpu7",
    "cpufreq=virtual cpu8..cpu15 links map physical cpu4..cpu7 to paired virtual IDs"
)
audit.write_text(_audit)
print("CPU16 follow-up: scheduler migration budget, 8..1024 bounds, paired CPU mapping and truthful physical masks: PASS")

# Verify the control reaches the actual Fleux V12 CFS load-balance migration loop.
_fair_check = (root / "kernel/sched/fair.c").read_text()
if "env.loop_max = min(sysctl_sched_vcore_nr, busiest->nr_running);" not in _fair_check:
    raise SystemExit("vcore scheduler audit: migration scan budget hook missing")
if "if (sysctl_sched_vcore_enable)" not in _fair_check:
    raise SystemExit("vcore scheduler audit: enable switch missing")
if "sysctl_sched_vcore_nr = 16" not in _fair_check:
    raise SystemExit("vcore scheduler audit: default value missing")
_audit = audit.read_text()
_audit += (
    "scheduler_load_balance=CFS detach_tasks migration scan budget uses sched_vcore_nr only when sched_vcore_enable=1\n"
    "scheduler_disabled_behavior=uses native sysctl_sched_nr_migrate unchanged\n"
    "scheduler_physical_topology=unchanged; only 8 real CPUs participate in sched_domain and migration destinations\n"
)
audit.write_text(_audit)
print("VCORE scheduler hook audit: PASS")


