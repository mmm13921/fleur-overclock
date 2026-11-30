# MEYS Big-core single-first mode — MT6781

This experimental scheduler mode keeps CPU7 out of ordinary CFS task placement until CPU6 reaches the configured utilization threshold. It targets the two MT6781 big cores: CPU6 first, CPU7 second.

## Runtime controls

- /proc/sys/kernel/sched_big_single_core: 0 disables the mode; 1 enables it. Default: 0.
- /proc/sys/kernel/sched_big_single_core_threshold: CPU6 utilization threshold, integer 95..100. Default: 100.

Enable with CPU6 required to reach full scheduler utilization before CPU7 becomes eligible:

    echo 100 > /proc/sys/kernel/sched_big_single_core_threshold
    echo 1 > /proc/sys/kernel/sched_big_single_core
    cat /proc/sys/kernel/sched_big_single_core
    cat /proc/sys/kernel/sched_big_single_core_threshold

Disable at runtime:

    echo 0 > /proc/sys/kernel/sched_big_single_core

The utilization comparison uses the scheduler's PELT CPU utilization (cpu_util(6)) against CPU6 capacity. A threshold of 100 means CPU7 is held until CPU6's tracked utilization reaches its full capacity. Lower thresholds can be selected from 95 to 99.

## Scheduler paths covered

- Fair wake/fork task placement: a CPU7 result is redirected to CPU6 when CPU6 is allowed for that task and the gate is active.
- Fair load balancing: ordinary CFS tasks are not pulled onto CPU7 while the gate is active.
- Fleur HMP forced up-migration: a selected CPU7 destination is redirected to CPU6 when allowed.
- Fleur HMP idle pull: CPU7 does not pull ordinary tasks while the gate is active.

The gate fails open if CPU6 or CPU7 is inactive. Tasks whose affinity excludes CPU6 are not forcibly redirected to CPU6.

## Limits and validation

This is not CPU hotplug and does not offline CPU7. It cannot guarantee literal 0% in every system monitor: IRQs, per-CPU kernel threads, RT/deadline tasks, pinned tasks, and vendor-specific kernel work may still execute there. Tasks already resident on CPU7 are not synchronously force-migrated by the sysctl write; normal scheduler balancing drains eligible CFS tasks.

CI compilation and audit are necessary but not sufficient. Device validation must confirm that CPU7's ordinary CFS load stays at zero below the threshold, that CPU7 accepts work once CPU6 saturates, and that disabling the mode restores normal placement. This experimental build is not a new stable baseline until the user confirms boot and behavior.
