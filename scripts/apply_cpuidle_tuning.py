#!/usr/bin/env python3
"""Add governor-independent CPUIdle runtime controls to the Fleux 4.19 core."""
from pathlib import Path
import sys
if len(sys.argv) != 3:
    raise SystemExit("usage: apply_cpuidle_tuning.py SOURCE_DIR AUDIT_FILE")
root=Path(sys.argv[1]).resolve()
audit=Path(sys.argv[2])
path=root/"drivers/cpuidle/cpuidle.c"
if not path.is_file():
    raise SystemExit("CPUIdle core source missing")
src=path.read_text()
inc="#include <linux/sysctl.h>\n"
if inc not in src:
    anchor="#include <linux/tick.h>\n"
    if src.count(anchor)!=1: raise SystemExit("sysctl include anchor mismatch")
    src=src.replace(anchor,anchor+inc,1)
anchor="/**\n * cpuidle_select - ask the cpuidle framework to choose an idle state"
if src.count(anchor)!=1: raise SystemExit("cpuidle_select insertion anchor mismatch")
policy=r'''
/* MEYS runtime policy: common post-governor enforcement for all governors. */
static int sched_idle_exit_latency_us = -1;
static int sched_idle_max_state;
static int sched_idle_min_residency_us;
static int cpuidle_latency_min = -1, cpuidle_latency_max = 1000000;
static int cpuidle_zero, cpuidle_state_max = 10;
static struct pm_qos_request cpuidle_latency_request;

static int cpuidle_latency_sysctl_handler(struct ctl_table *table, int write,
        void __user *buffer, size_t *lenp, loff_t *ppos)
{
    int ret = proc_dointvec_minmax(table, write, buffer, lenp, ppos);
    if (!ret && write)
        pm_qos_update_request(&cpuidle_latency_request,
            READ_ONCE(sched_idle_exit_latency_us) < 0 ? PM_QOS_DEFAULT_VALUE :
            READ_ONCE(sched_idle_exit_latency_us));
    return ret;
}

static struct ctl_table cpuidle_tuning_sysctls[] = {
    {
        .procname="sched_idle_exit_latency_us", .data=&sched_idle_exit_latency_us,
        .maxlen=sizeof(sched_idle_exit_latency_us), .mode=0644,
        .proc_handler=cpuidle_latency_sysctl_handler,
        .extra1=&cpuidle_latency_min, .extra2=&cpuidle_latency_max,
    },
    {
        .procname="sched_idle_max_state", .data=&sched_idle_max_state,
        .maxlen=sizeof(sched_idle_max_state), .mode=0644,
        .proc_handler=proc_dointvec_minmax,
        .extra1=&cpuidle_zero, .extra2=&cpuidle_state_max,
    },
    {
        .procname="sched_idle_min_residency_us", .data=&sched_idle_min_residency_us,
        .maxlen=sizeof(sched_idle_min_residency_us), .mode=0644,
        .proc_handler=proc_dointvec_minmax,
        .extra1=&cpuidle_zero, .extra2=&cpuidle_latency_max,
    },
    { }
};

static int __init cpuidle_tuning_sysctl_init(void)
{
    struct ctl_table_header *header;
    pm_qos_add_request(&cpuidle_latency_request, PM_QOS_CPU_DMA_LATENCY,
                       PM_QOS_DEFAULT_VALUE);
    header=register_sysctl("kernel", cpuidle_tuning_sysctls);
    if (!header) {
        pm_qos_remove_request(&cpuidle_latency_request);
        return -ENOMEM;
    }
    return 0;
}
late_initcall(cpuidle_tuning_sysctl_init);

static int cpuidle_apply_runtime_policy(struct cpuidle_driver *drv,
                                        struct cpuidle_device *dev, int index)
{
    int latency_limit, max_state, min_residency;
    ktime_t delta_next;
    s64 next_timer_us;

    if (index < 0 || index >= drv->state_count)
        index=0;
    max_state=READ_ONCE(sched_idle_max_state);
    if (max_state > 0 && index > max_state)
        index=max_state;
    min_residency=READ_ONCE(sched_idle_min_residency_us);
    if (index > 0 && min_residency > 0) {
        next_timer_us=ktime_to_us(tick_nohz_get_sleep_length(&delta_next));
        if (next_timer_us < min_residency)
            index=0;
    }
    latency_limit=pm_qos_request(PM_QOS_CPU_DMA_LATENCY);
    while (index > 0 && drv->states[index].exit_latency > latency_limit)
        index--;
    while (index > 0 &&
           (drv->states[index].disabled || dev->states_usage[index].disable))
        index--;
    return index;
}
'''
src=src.replace(anchor,policy+"\n"+anchor,1)
old="""int cpuidle_select(struct cpuidle_driver *drv, struct cpuidle_device *dev,
\t\t   bool *stop_tick)
{
\treturn cpuidle_curr_governor->select(drv, dev, stop_tick);
}"""
new="""int cpuidle_select(struct cpuidle_driver *drv, struct cpuidle_device *dev,
\t\t   bool *stop_tick)
{
\tint index = cpuidle_curr_governor->select(drv, dev, stop_tick);

\treturn cpuidle_apply_runtime_policy(drv, dev, index);
}"""
if src.count(old)!=1: raise SystemExit("cpuidle_select function body mismatch")
src=src.replace(old,new,1)
for token in ['"sched_idle_exit_latency_us"','"sched_idle_max_state"','"sched_idle_min_residency_us"','cpuidle_apply_runtime_policy(drv, dev, index)','PM_QOS_CPU_DMA_LATENCY']:
    if token not in src: raise SystemExit("audit missing "+token)
path.write_text(src)
audit.parent.mkdir(parents=True,exist_ok=True)
audit.write_text("\n".join([
"result=PASS",
"integration=common cpuidle_select post-governor path",
"governor_coverage=MTK vendor, MTK menu, generic menu, ladder and other registered governors",
"sched_idle_exit_latency_us=global PM_QOS_CPU_DMA_LATENCY exit-latency ceiling in microseconds; -1 default",
"sched_idle_max_state=0 unrestricted; positive value caps deepest selected state index",
"sched_idle_min_residency_us=0 disabled; positive value requires predicted next-timer idle window",
"state_safety=valid index, PM QoS exit latency, global disable and per-CPU disable respected",
"filesystem_changes=none",
"capacity_margin_changes=none",
])+"\n")
print(audit.read_text(),end="")
