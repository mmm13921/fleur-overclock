#!/usr/bin/env python3
"""Refresh scheduler-domain capacity state when sched_capacity_margin changes."""
from pathlib import Path
import re
import sys


if len(sys.argv) != 3:
    raise SystemExit("usage: apply_capacity_margin_refresh.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1]).resolve()
audit = Path(sys.argv[2])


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


topology_path = root / "kernel/sched/topology.c"
sysctl_path = root / "kernel/sysctl.c"
if not topology_path.is_file() or not sysctl_path.is_file():
    raise SystemExit("required scheduler topology/sysctl source missing")

topology = topology_path.read_text()
sysctl = sysctl_path.read_text()
fair_path = root / "kernel/sched/fair.c"
hmp_path = root / "kernel/sched/hmp.c"
if not fair_path.is_file() or not hmp_path.is_file():
    raise SystemExit("EAS/HMP capacity source missing")
fair = fair_path.read_text()
hmp = hmp_path.read_text()
if "READ_ONCE(capacity_margin)" not in fair:
    raise SystemExit("EAS/MTK fit checks are not bound to the live capacity margin")
if "#define HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)" not in hmp:
    raise SystemExit("HMP big-cluster admission is not bound to the live capacity margin")
if "se_load(se) * READ_ONCE(capacity_margin)" not in hmp:
    raise SystemExit("HMP little-cluster affordability is not bound to the live capacity margin")
if "sched_capacity_margin_refresh" in fair:
    raise SystemExit("capacity-margin refresh helper already exists in fair.c")

# The root-domain overutilized flag is shared by all CPUs in a domain.
# Rebuild domains after a margin update so the old cached flag is discarded
# safely, then re-evaluate each new root domain under its runqueue lock.
fit_start, fit_end = function_region(
    fair,
    r"static\s+inline\s+bool\s+cpu_overutilized\s*\(\s*int\s+cpu\s*\)",
    "cpu_overutilized",
)
refresh_helper = r"""

#ifdef CONFIG_SMP
/* The helper is defined later in fair.c; declare it before the refresh hook. */
static inline void update_overutilized_status(struct rq *rq);

void sched_capacity_margin_refresh(void)
{
    int cpu;
    struct rq *rq;
    struct rq_flags rf;

    /*
     * rebuild_sched_domains() installs fresh root domains. Their
     * overutilized flags start clear; only set the shared flag when the
     * current margin says this CPU's performance domain is overutilized.
     * Never clear a shared root-domain flag while other CPUs may set it.
     */
    for_each_online_cpu(cpu) {
        rq = cpu_rq(cpu);
        rq_lock_irqsave(rq, &rf);
        if (rq->rd)
            update_overutilized_status(rq);
        rq_unlock_irqrestore(rq, &rf);
    }
}
#endif
"""
fair = fair[:fit_end] + refresh_helper + fair[fit_end:]
fair_path.write_text(fair)

if "DEFINE_MUTEX(sched_energy_mutex);" not in topology:
    raise SystemExit("scheduler energy mutex missing; cannot serialize margin refresh")
if "extern unsigned int capacity_margin;" not in topology:
    anchor = "DEFINE_STATIC_KEY_FALSE(sched_energy_present);"
    if topology.count(anchor) != 1:
        raise SystemExit("EAS static-key declaration anchor missing or ambiguous")
    topology = topology.replace(
        anchor,
        "extern unsigned int capacity_margin;\n" + anchor,
        1,
    )

if "extern unsigned int capacity_margin;" not in topology:
    raise SystemExit("capacity_margin topology extern is missing")
if "extern void sched_capacity_margin_refresh(void);" not in topology:
    anchor = "extern unsigned int capacity_margin;\n"
    if topology.count(anchor) != 1:
        raise SystemExit("capacity_margin topology extern anchor missing or ambiguous")
    topology = topology.replace(
        anchor,
        anchor + "#ifdef CONFIG_SMP\nextern void sched_capacity_margin_refresh(void);\n#endif\n",
        1,
    )

handler_name = "sched_capacity_margin_handler"
if handler_name in topology or handler_name in sysctl:
    raise SystemExit("capacity-margin refresh handler already exists; refusing duplicate patch")

mode_start, mode_end = function_region(
    topology,
    r"int\s+sched_cpu_mode_handler\s*\(",
    "sched_cpu_mode_handler",
)

handler = r"""

#ifdef CONFIG_PROC_SYSCTL
int sched_capacity_margin_handler(struct ctl_table *table, int write,
        void *buffer, size_t *lenp, loff_t *ppos)
{
    int ret;
    unsigned int requested;
    struct ctl_table tmp;

    if (!write)
        return proc_douintvec_minmax(table, 0, buffer, lenp, ppos);

    if (!capable(CAP_SYS_ADMIN))
        return -EPERM;

    requested = READ_ONCE(capacity_margin);
    tmp = *table;
    tmp.data = &requested;
    ret = proc_douintvec_minmax(&tmp, 1, buffer, lenp, ppos);
    if (ret)
        return ret;

#if defined(CONFIG_ENERGY_MODEL) && defined(CONFIG_CPU_FREQ_GOV_SCHEDUTIL)
    mutex_lock(&sched_energy_mutex);
    if (requested != READ_ONCE(capacity_margin)) {
        WRITE_ONCE(capacity_margin, requested);
        /*
         * The live margin changes EAS/HMP capacity checks immediately.
         * Rebuild root domains to discard the cached Hybrid overutilized
         * decision, then repopulate it from the new threshold.
         */
        sched_energy_update = 1;
        rebuild_sched_domains();
        sched_energy_update = 0;
#ifdef CONFIG_SMP
        sched_capacity_margin_refresh();
#endif
    }
    mutex_unlock(&sched_energy_mutex);
#else
    WRITE_ONCE(capacity_margin, requested);
#endif

    return 0;
}
#endif
"""
topology = topology[:mode_end] + handler + topology[mode_end:]
topology_path.write_text(topology)

# Bind the sysctl entry to the validating handler; parse into a temporary
# value first so a malformed/out-of-range write cannot partially update the
# live scheduler variable.
entry_match = re.search(r'(?s)\.procname\s*=\s*"sched_capacity_margin".*?\n\s*\},', sysctl)
if not entry_match:
    raise SystemExit("sched_capacity_margin sysctl entry not found")
entry = entry_match.group(0)
if ".data" not in entry or "&capacity_margin" not in entry:
    raise SystemExit("sched_capacity_margin sysctl is not backed by capacity_margin")
proc_re = re.compile(r"(?m)^(\s*\.proc_handler\s*=\s*)proc_douintvec_minmax(\s*,?)$")
entry_new, proc_count = proc_re.subn(r"\1sched_capacity_margin_handler\2", entry, count=1)
if proc_count != 1:
    raise SystemExit("expected exactly one default uintvec handler in capacity sysctl entry")
sysctl = sysctl[:entry_match.start()] + entry_new + sysctl[entry_match.end():]

prototype = (
    "extern int sched_capacity_margin_handler(struct ctl_table *table, int write, "
    "void *buffer, size_t *lenp, loff_t *ppos);\n"
)
if "extern int sched_capacity_margin_handler(" not in sysctl:
    anchor = "extern unsigned int capacity_margin;\n"
    if sysctl.count(anchor) != 1:
        raise SystemExit("capacity_margin sysctl declaration anchor missing or ambiguous")
    sysctl = sysctl.replace(anchor, anchor + prototype, 1)
sysctl_path.write_text(sysctl)

# Final source readback: live storage, bounded input, custom refresh handler,
# and serialized scheduler-domain rebuild must all be present.
topology_after = topology_path.read_text()
sysctl_after = sysctl_path.read_text()
if "WRITE_ONCE(capacity_margin, requested);" not in topology_after:
    raise SystemExit("capacity margin handler does not publish the validated value")
if "mutex_lock(&sched_energy_mutex);" not in topology_after:
    raise SystemExit("capacity margin handler is not serialized with EAS mode changes")
if "sched_energy_update = 1;" not in topology_after or "rebuild_sched_domains();" not in topology_after:
    raise SystemExit("capacity margin handler does not rebuild cached scheduler domains")
handler_start, handler_end = function_region(
    topology_after,
    r"int\s+sched_capacity_margin_handler\s*\(",
    "sched_capacity_margin_handler readback",
)
handler_source = topology_after[handler_start:handler_end]
if handler_source.index("WRITE_ONCE(capacity_margin, requested);") > handler_source.index("rebuild_sched_domains();"):
    raise SystemExit("scheduler domains are rebuilt before the new margin is published")
if handler_source.index("rebuild_sched_domains();") > handler_source.index("sched_capacity_margin_refresh();"):
    raise SystemExit("root-domain overutilization is refreshed before domain rebuild completes")
fair_after = fair_path.read_text()
if "void sched_capacity_margin_refresh(void)" not in fair_after:
    raise SystemExit("runqueue-locked capacity-margin refresh helper is missing")
if "update_overutilized_status(rq);" not in fair_after:
    raise SystemExit("new root domains are not re-evaluated using the live margin")
if "WRITE_ONCE(rq->rd->overutilized, 0)" in fair_after:
    raise SystemExit("unsafe clearing of a shared root-domain overutilized flag remains")

hmp_h_path = root / "kernel/sched/hmp.h"
hmp_h = hmp_h_path.read_text()
if hmp_h.count("return rq->rd && READ_ONCE(rq->rd->overutilized);") != 2:
    raise SystemExit("Hybrid HMP placement and migration must both read the refreshed root-domain flag")
if "if (mode == 0)\n\t\treturn true;" not in hmp_h:
    raise SystemExit("HMP mode does not activate native HMP placement")
if "if (mode != 2 || !READ_ONCE(sysctl_sched_energy_aware))" not in hmp_h:
    raise SystemExit("Hybrid mode is not gated by EAS state")
if "Mode 1 is native Fleux EAS migration" not in hmp_h:
    raise SystemExit("EAS mode unexpectedly retains HMP migration overlay")
if "#define fits_capacity(cap, max) ((cap) * READ_ONCE(capacity_margin)" not in fair_after:
    raise SystemExit("EAS/MTK fits_capacity does not use the live margin")
if "#define HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)" not in hmp:
    raise SystemExit("HMP BIG-cluster capacity check lost the live margin")
if "se_load(se) * READ_ONCE(capacity_margin)" not in hmp:
    raise SystemExit("HMP LITTLE-cluster affordability check lost the live margin")
if "gov != &schedutil_gov" in topology_after:
    raise SystemExit("EAS capacity placement is still gated by the selected CPUFreq governor")
final_entry = re.search(r'(?s)\.procname\s*=\s*"sched_capacity_margin".*?\n\s*\},', sysctl_after)
if not final_entry or ".data" not in final_entry.group(0) or "&capacity_margin" not in final_entry.group(0):
    raise SystemExit("sched_capacity_margin sysctl lost its live backing variable")
if "sched_capacity_margin_handler" not in final_entry.group(0):
    raise SystemExit("sched_capacity_margin sysctl is not using the refresh handler")
if ".extra1" not in final_entry.group(0) or ".extra2" not in final_entry.group(0):
    raise SystemExit("sched_capacity_margin range validation was not preserved")
if "proc_douintvec_minmax(&tmp, 1, buffer, lenp, ppos)" not in topology_after:
    raise SystemExit("capacity-margin handler does not validate the candidate value before publishing")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text("\n".join([
    "result=PASS",
    "sysctl=/proc/sys/kernel/sched_capacity_margin",
    "backing_variable=capacity_margin",
    "write_handler=sched_capacity_margin_handler",
    "range_validation=proc_douintvec_minmax with existing 0..4096 bounds",
    "write_semantics=validate temporary value; publish only when changed",
    "scheduler_refresh=serialized scheduler-domain rebuild followed by runqueue-locked overutilized recomputation",
    "serialization=sched_energy_mutex shared with EAS/CPU-mode transitions",
    "governor_policy=unchanged; no EAS gate or CPUFreq governor behavior modified",
    "frequency_mapping=unchanged",
    "purpose=discard stale Hybrid root-domain cache and recompute it from the live margin after every runtime write",
    "eas_live_read=READ_ONCE(capacity_margin)",
    "hmp_big_and_little_live_read=PASS",
    "mode_0_HMP=live BIG/LITTLE margin checks",
    "mode_1_EAS=live fits_capacity margin; HMP overlay disabled",
    "mode_2_Hybrid=live margin plus refreshed root-domain overutilized state",
    "cpufreq_governor_independence=EAS/HMP placement checks remain active across governor selection",
]) + "\n")
print(audit.read_text(), end="")
