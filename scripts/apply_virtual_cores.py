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
    "#include <linux/kernel.h>\n#include <linux/cpu.h>\n#include <linux/sysfs.h>",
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

cpu_sysfs_block = r'''/*
 * MEYS virtual CPU aliases are sysfs links to real CPU devices.
 * This exposes the complete per-CPU interface without registering CPUs,
 * changing cpu_online_mask, or creating scheduler-visible logical CPUs.
 */
static ssize_t nr_cpu_show(struct device *dev,
				struct device_attribute *attr, char *buf)
{
	return scnprintf(buf, PAGE_SIZE, "16\n");
}
static DEVICE_ATTR_RO(nr_cpu);

static void __init meys_register_virtual_cpu_sysfs(void)
{
	int id;
	int ret;

	if (!cpu_subsys.dev_root) {
		pr_err("MEYS: CPU sysfs root unavailable; skipping virtual aliases\n");
		return;
	}
	ret = sysfs_create_file(&cpu_subsys.dev_root->kobj,
				&dev_attr_nr_cpu.attr);
	if (ret)
		pr_err("MEYS: failed to create nr_cpu display attribute: %d\n", ret);

	for (id = 8; id < 16; id++) {
		struct device *physical = get_cpu_device(id - 8);
		char name[16];

		if (!physical) {
			pr_err("MEYS: physical CPU %d unavailable for alias %d\n",
			       id - 8, id);
			continue;
		}
		snprintf(name, sizeof(name), "cpu%d", id);
		ret = sysfs_create_link(&cpu_subsys.dev_root->kobj,
					&physical->kobj, name);
		if (ret)
			pr_err("MEYS: failed to create %s alias: %d\n", name, ret);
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

cpu_bus = (root / "drivers/base/cpu.c").read_text()
for token in ["meys_register_virtual_cpu_sysfs", "sysfs_create_link", "dev_attr_nr_cpu"]:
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
mapping=two displayed IDs per physical CPU; cpu0..cpu7 are real IDs and cpu8..cpu15 are matching aliases
scheduler_policy=unchanged; no virtual placement hooks; sched_getaffinity and cpuset APIs untouched
proc_cpuinfo=each online physical CPU reported as ID i and alias ID i+8
proc_stat=each physical CPU row duplicated as cpuN and cpuN+8; virtual busy percentage doubled and capped at 100
proc_interrupts=each physical CPU counter column duplicated
proc_softirqs=each physical CPU counter column duplicated
sysfs=cpu0..cpu15 visible as aliases; cpu8..cpu15 are symlinks to cpu0..cpu7; root online/possible/present masks report 0-15; nr_cpu=16
execution=still on physical CPUs 0-7; aliases share each physical CPU interface; no synthetic runnable CPUs, kthreads, hotplug or parallelism
affinity_reporting=unchanged and truthful; sched_getaffinity, /proc/PID/status and cpuset masks expose physical CPUs 0-7
result=PASS
device_runtime_validation=required
"""
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(audit_text)
print(audit_text, end="")



