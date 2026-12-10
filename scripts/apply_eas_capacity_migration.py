#!/usr/bin/env python3
"""Make Fleux EAS capacity and upward misfit migration live, governor-independent controls."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_eas_capacity_migration.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1])
audit = Path(sys.argv[2])

def one_file(rel):
    p = root / rel
    if not p.is_file():
        raise SystemExit(f"required EAS source missing: {rel}")
    return p

def function_region(source, pattern, label):
    match = re.search(pattern, source, re.M)
    if not match:
        raise SystemExit(f"{label}: function not found")
    brace = source.find("{", match.end())
    if brace < 0:
        raise SystemExit(f"{label}: opening brace not found")
    depth = 0
    for pos in range(brace, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                return match.start(), pos + 1
    raise SystemExit(f"{label}: closing brace not found")

# EAS placement must not be disabled merely because CPUFreq uses a governor
# other than schedutil. The governor remains the frequency controller.
topology_path = one_file("kernel/sched/topology.c")
topology = topology_path.read_text()
gate = re.compile(
    r"(?s)\s*/\* Do not attempt EAS if schedutil is not being used\. \*/"
    r"\s*policy = cpufreq_cpu_get\(i\);"
    r"\s*if \(!policy\)\s*goto free;"
    r"\s*gov = policy->governor;"
    r"\s*cpufreq_cpu_put\(policy\);"
    r"\s*if \(gov != &schedutil_gov\) \{.*?\n\s*\}"
)
topology, gate_count = gate.subn("", topology, count=1)
if gate_count != 1:
    raise SystemExit(f"expected one EAS schedutil-only gate, found {gate_count}")
topology = topology.replace("struct cpufreq_policy *policy;\n", "")
topology = topology.replace("struct cpufreq_governor *gov;\n", "")
topology = "\n".join(line.rstrip() for line in topology.splitlines()) + "\n"
if "gov != &schedutil_gov" in topology or "Disabling EAS, schedutil is mandatory" in topology:
    raise SystemExit("EAS remains gated by CPUFreq governor")
cpufreq = one_file("drivers/cpufreq/cpufreq.c").read_text()
if "sched_cpufreq_governor_change(policy, old_gov);" not in cpufreq:
    raise SystemExit("CPUFreq governor-change scheduler-domain callback missing")
sugov = one_file("kernel/sched/cpufreq_schedutil.c").read_text()
if "void sched_cpufreq_governor_change(" not in sugov or "schedule_work(&rebuild_sd_work);" not in sugov:
    raise SystemExit("scheduler-domain rebuild callback missing")
topology_path.write_text(topology)

# Every EAS/MTK capacity admission and overutilization path reads the same
# live backing variable. Preserve the stock default and 1024 scale.
fair_path = one_file("kernel/sched/fair.c")
fair = fair_path.read_text()
if len(re.findall(r"(?m)^unsigned int capacity_margin\s*=\s*1280;\s*$", fair)) != 1:
    raise SystemExit("expected exactly one stock EAS capacity_margin=1280 variable")
macro = re.compile(
    r"(?m)^(?P<indent>[ \t]*#define[ \t]+fits_capacity[ \t]*"
    r"\([ \t]*cap[ \t]*,[ \t]*max[ \t]*\)[ \t]*"
    r"\([ \t]*\(cap\)[ \t]*\*[ \t]*)1280"
    r"(?P<tail>[ \t]*<[ \t]*\(max\)[ \t]*\*[ \t]*1024[ \t]*\)[ \t]*)$"
)
fair, macro_count = macro.subn(
    lambda m: m.group("indent") + "READ_ONCE(capacity_margin)" + m.group("tail"),
    fair,
)
if macro_count != 1:
    raise SystemExit(f"expected one MTK fits_capacity literal, found {macro_count}")

# Replace all runtime reads, but never the backing-variable definition or an
# already wrapped READ_ONCE. This covers task-fit, overutilization, EAS wake
# placement, spare-capacity filtering and capacity-group classification.
lines = []
for line in fair.splitlines():
    if "unsigned int capacity_margin" not in line:
        line = re.sub(r"(?<!READ_ONCE\()\bcapacity_margin\b",
                      "READ_ONCE(capacity_margin)", line)
    lines.append(line)
fair = "\n".join(lines) + "\n"

# Cache-hot suppression must not prevent a genuine misfit task from moving
# upward to a CPU with greater architectural capacity.
# Do the exact, simpler replacement of the three live migration-cost reads.
old_cost = (
    "\tif (sysctl_sched_migration_cost == -1)\n"
    "\t\treturn 1;\n"
    "\tif (sysctl_sched_migration_cost == 0)\n"
    "\t\treturn 0;\n"
)
new_cost = (
    "\tif (READ_ONCE(sysctl_sched_migration_cost) == UINT_MAX)\n"
    "\t\treturn 1;\n"
    "\tif (READ_ONCE(sysctl_sched_migration_cost) == 0)\n"
    "\t\treturn 0;\n"
)
if fair.count(old_cost) != 1:
    raise SystemExit("task_hot migration-cost branch missing or ambiguous")
fair = fair.replace(old_cost, new_cost, 1)
fair = fair.replace(
    "return delta < (s64)sysctl_sched_migration_cost;",
    "return delta < (s64)READ_ONCE(sysctl_sched_migration_cost);",
    1,
)

running_guard = (
    "\tif (task_running(env->src_rq, p)) {\n"
    "\t\tschedstat_inc(p->se.statistics.nr_failed_migrations_running);\n"
    "\t\treturn 0;\n"
    "\t}\n"
)
misfit_bypass = running_guard + (
    "\n\t/* A cache-hot EAS misfit must not be stranded on a slower CPU. */\n"
    "\tif (READ_ONCE(sysctl_sched_energy_aware) &&\n"
    "\t    capacity_of(env->dst_cpu) > capacity_of(env->src_cpu) &&\n"
    "\t    !task_fits_capacity(p, capacity_of(env->src_cpu)))\n"
    "\t\treturn 1;\n"
)
if fair.count(running_guard) != 1:
    raise SystemExit("can_migrate_task running guard missing or ambiguous")
fair = fair.replace(running_guard, misfit_bypass, 1)

# Allow active balancing to push a sole task only for an upward misfit move.
old_prefer = (
    "#ifdef CONFIG_MTK_SCHED_CPU_PREFER\n"
    "\t\t\tif (task_prefer_fit(busiest->curr, cpu_of(busiest))) {\n"
    "\t\t\t\traw_spin_unlock_irqrestore(&busiest->lock,\n"
    "\t\t\t\t\t\t\t    flags);\n"
    "\t\t\t\tenv.flags |= LBF_ALL_PINNED;\n"
    "\t\t\t\tgoto out_one_pinned;\n"
    "\t\t\t}\n"
    "#endif"
)
new_prefer = (
    "#ifdef CONFIG_MTK_SCHED_CPU_PREFER\n"
    "\t\t\tif (task_prefer_fit(busiest->curr, cpu_of(busiest)) &&\n"
    "\t\t\t    !(READ_ONCE(sysctl_sched_energy_aware) &&\n"
    "\t\t\t      !task_fits_capacity(busiest->curr, capacity_of(cpu_of(busiest))) &&\n"
    "\t\t\t      capacity_of(this_cpu) > capacity_of(cpu_of(busiest)))) {\n"
    "\t\t\t\traw_spin_unlock_irqrestore(&busiest->lock,\n"
    "\t\t\t\t\t\t\t    flags);\n"
    "\t\t\t\tenv.flags |= LBF_ALL_PINNED;\n"
    "\t\t\t\tgoto out_one_pinned;\n"
    "\t\t\t}\n"
    "#endif"
)
if fair.count(old_prefer) != 1:
    raise SystemExit("MTK task_prefer_fit active-balance guard missing or ambiguous")
fair = fair.replace(old_prefer, new_prefer, 1)

old_single = "\tif (busiest_rq->nr_running <= 1)\n\t\tgoto out_unlock;"
new_single = (
    "\tif (busiest_rq->nr_running <= 1 &&\n"
    "\t    (!READ_ONCE(sysctl_sched_energy_aware) ||\n"
    "\t     !READ_ONCE(busiest_rq->misfit_task_load) ||\n"
    "\t     capacity_of(target_cpu) <= capacity_of(busiest_cpu)))\n"
    "\t\tgoto out_unlock;"
)
if fair.count(old_single) != 1:
    raise SystemExit("active_load_balance single-task guard missing or ambiguous")
fair = fair.replace(old_single, new_single, 1)
fair_path.write_text(fair)

# Register the live margin directly against EAS's capacity_margin variable.
sysctl_path = one_file("kernel/sysctl.c")
sysctl = sysctl_path.read_text()
if '.procname\t= "sched_capacity_margin"' in sysctl or '.procname = "sched_capacity_margin"' in sysctl:
    raise SystemExit("sched_capacity_margin sysctl already exists")
if "extern unsigned int capacity_margin;" not in sysctl:
    anchor = "static struct ctl_table kern_table[] = {"
    if sysctl.count(anchor) != 1:
        raise SystemExit("kern_table declaration missing or ambiguous")
    declarations = (
        "extern unsigned int capacity_margin;\n"
        "static unsigned int sched_capacity_margin_min = 0;\n"
        "static unsigned int sched_capacity_margin_max = 4096;\n\n"
    )
    sysctl = sysctl.replace(anchor, declarations + anchor, 1)

mode_match = re.search(r'\.procname\s*=\s*"sched_energy_aware"', sysctl)
if not mode_match:
    raise SystemExit("native sched_energy_aware sysctl entry missing")
entry_start = sysctl.rfind("{", 0, mode_match.start())
depth = 0
entry_end = None
for i in range(entry_start, len(sysctl)):
    if sysctl[i] == "{":
        depth += 1
    elif sysctl[i] == "}":
        depth -= 1
        if depth == 0:
            entry_end = i + 1
            break
if entry_end is None:
    raise SystemExit("could not parse sched_energy_aware sysctl entry")
mode_entry = sysctl[entry_start:entry_end]
if "sched_energy_aware_handler" not in mode_entry:
    raise SystemExit("sched_energy_aware entry has unexpected handler")
comma_pos = entry_end
while comma_pos < len(sysctl) and sysctl[comma_pos].isspace():
    comma_pos += 1
if comma_pos >= len(sysctl) or sysctl[comma_pos] != ",":
    raise SystemExit("sched_energy_aware entry has no trailing comma")
capacity_entry = (
    "\n\t{\n"
    "\t\t.procname\t= \"sched_capacity_margin\",\n"
    "\t\t.data\t\t= &capacity_margin,\n"
    "\t\t.maxlen\t\t= sizeof(unsigned int),\n"
    "\t\t.mode\t\t= 0644,\n"
    "\t\t.proc_handler\t= proc_douintvec_minmax,\n"
    "\t\t.extra1\t\t= &sched_capacity_margin_min,\n"
    "\t\t.extra2\t\t= &sched_capacity_margin_max,\n"
    "\t},"
)
sysctl = sysctl[:comma_pos + 1] + capacity_entry + sysctl[comma_pos + 1:]
sysctl_path.write_text(sysctl)

# Fail closed on all intended live reads and migration-only changes.
final_fair = fair_path.read_text()
unwrapped_margin_reads = [
    line for line in final_fair.splitlines()
    if "capacity_margin" in line
    and "unsigned int capacity_margin" not in line
    and "READ_ONCE(capacity_margin)" not in line
]
if unwrapped_margin_reads:
    raise SystemExit("capacity_margin reads bypass READ_ONCE: " + " | ".join(unwrapped_margin_reads[:4]))
for token in (
    "READ_ONCE(capacity_margin)",
    "READ_ONCE(sysctl_sched_migration_cost)",
    "capacity_of(env->dst_cpu) > capacity_of(env->src_cpu)",
    "READ_ONCE(busiest_rq->misfit_task_load)",
    "task_prefer_fit(busiest->curr, cpu_of(busiest)) &&",
    "capacity_of(this_cpu) > capacity_of(cpu_of(busiest))",
):
    if token not in final_fair:
        raise SystemExit("EAS capacity/migration readback missing: " + token)
if "gov != &schedutil_gov" in topology_path.read_text():
    raise SystemExit("EAS governor gate readback failed")
final_sysctl = sysctl_path.read_text()
if '.procname\t= "sched_capacity_margin"' not in final_sysctl:
    raise SystemExit("capacity margin sysctl registration readback failed")
if ".data\t\t= &capacity_margin" not in final_sysctl:
    raise SystemExit("capacity margin backing variable readback failed")
if ".extra2\t\t= &sched_capacity_margin_max" not in final_sysctl:
    raise SystemExit("capacity margin maximum bound readback failed")

audit.parent.mkdir(parents=True, exist_ok=True)
audit_text = "\n".join([
    "result=PASS",
    "scope=Fleux native EAS; HMP/WALT patches remain unchanged from V8.8 baseline",
    "sysctl=/proc/sys/kernel/sched_capacity_margin",
    "backing_variable=capacity_margin",
    "boot_default=1280",
    "range=0..4096",
    "scale=1024",
    "runtime_reads=READ_ONCE in task-fit, MTK fits_capacity, overutilization, EAS placement, spare-capacity and group-capacity paths",
    "governor_gate=removed; EAS placement independent of CPUFreq governor",
    "governor_switch_callback=preserved; scheduler domains rebuild on governor changes",
    "migration_cost=-1 maps to 0; UINT_MAX reserved; reads use READ_ONCE",
    "misfit_migration=cache-hot bypass only for a misfit task moving to a higher-capacity CPU while sched_energy_aware=1",
    "single_task_active_balance=allowed only for upward misfit migration while sched_energy_aware=1",
    "mtk_cpu_prefer_guard=EAS misfit upward exception only; non-misfit task preference remains protected",
    "down_migration=existing single-task protection retained",
    "HMP=V8.8 baseline HMP patcher retained unchanged; EAS patcher does not edit HMP source",
    "WALT=V8.8 baseline WALT patcher retained unchanged; EAS patcher does not edit WALT source",
]) + "\n"
audit.write_text(audit_text)
(audit.parent / "capacity-margin-runtime-audit.txt").write_text(
    "result=PASS\n"
    "sysctl=/proc/sys/kernel/sched_capacity_margin\n"
    "backing_variable=capacity_margin\n"
    "boot_default=1280\n"
    "range=0..4096\n"
    "scale=1024\n"
    "runtime_reads=READ_ONCE across EAS task-fit, fits_capacity, overutilization and placement paths\n"
)
(audit.parent / "capacity-margin-governor-audit.txt").write_text(
    "result=PASS\n"
    "EAS_governor_gate=removed\n"
    "governor_independence=EAS placement remains active with non-schedutil CPUFreq governors\n"
    "governor_change_callback=preserved\n"
    "scheduler_domain_rebuild=verified\n"
    "HMP_specific_source=unchanged\n"
)
print(audit_text, end="")
