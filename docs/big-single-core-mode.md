# MEYS Big-core single-first mode — MT6781

This experimental scheduler mode keeps CPU7 out of ordinary CFS/HMP task placement until CPU6 reaches the configured PELT utilization threshold. CPU6 is the first big core; CPU7 is the second.

## Runtime controls

- `/proc/sys/kernel/sched_big_single_core`: 0 disables the mode; 1 enables it. Default: 0.
- `/proc/sys/kernel/sched_big_single_core_threshold`: CPU6 utilization threshold, integer 95..100. Default: 100.

Enable with CPU6 required to reach full scheduler utilization before CPU7 becomes eligible:

```sh
echo 100 > /proc/sys/kernel/sched_big_single_core_threshold
echo 1 > /proc/sys/kernel/sched_big_single_core
cat /proc/sys/kernel/sched_big_single_core
cat /proc/sys/kernel/sched_big_single_core_threshold
```

Disable at runtime:

```sh
echo 0 > /proc/sys/kernel/sched_big_single_core
```

The utilization comparison uses PELT `cpu_util(6)` against CPU6 capacity. A threshold of 100 means CPU7 stays gated until CPU6 reaches full scheduler utilization. Once CPU6 reaches the threshold, CPU7 is released and remains eligible until the mode is disabled. This latch prevents the threshold from closing again when load naturally spreads to CPU7, avoiding CPU6/CPU7 migration oscillation.

## Scheduler paths covered

- Fair wake/fork task placement redirects a CPU7 result to CPU6 while the gate is active and CPU6 is allowed for that task.
- Fair load balancing rejects CPU7 as a destination while the gate is active.
- HMP destination selection rejects CPU7 while the gate is active.
- HMP forced up-migration and idle-pull use the same release condition.

The gate fails open if CPU6 or CPU7 is inactive. Tasks whose affinity excludes CPU6 are not forcibly redirected to CPU6. The mode does not offline CPU7.

## Limits and validation

This cannot guarantee literal 0% in every system monitor: IRQs, per-CPU kernel threads, RT/deadline tasks, pinned tasks, and vendor-specific kernel work may still execute there. Tasks already resident on CPU7 are not synchronously force-migrated by the sysctl write; normal scheduler balancing drains eligible CFS tasks. Hardware validation must confirm that CPU7 remains excluded before CPU6 reaches threshold, is released after threshold, and remains released until the mode is disabled.
