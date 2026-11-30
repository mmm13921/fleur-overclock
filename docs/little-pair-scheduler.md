# MT6781 LITTLE Pair-by-Pair Scheduler Mode

This experimental scheduler mode stages ordinary CFS work across the three LITTLE pairs:

1. CPU0-CPU1 are the first pair and remain eligible.
2. CPU2-CPU3 become eligible only after **both** CPU0 and CPU1 independently reach the configured PELT utilization threshold and at least 99% of the live LITTLE cpufreq policy maximum.
3. CPU4-CPU5 become eligible only after **both** CPU2 and CPU3 meet the same two conditions.

Escalation is latched: after a pair is unlocked, it stays eligible even if the earlier pair's load falls as work spreads out. Disabling the mode resets the stage to CPU0-CPU1; re-enable it to start a fresh sequence.

The threshold is a normalized value from 0 to 1024. A value of 1024 represents 100%; the default is 1014 (approximately 99%). Frequency is checked against the live policy maximum through the Linux 4.19 cpufreq quick-query API; no big-core frequency such as 2055 MHz is hard-coded into the LITTLE policy.

Runtime controls:

```sh
cat /proc/sys/kernel/sched_little_pair
cat /proc/sys/kernel/sched_little_pair_threshold
echo 1014 > /proc/sys/kernel/sched_little_pair_threshold
echo 1 > /proc/sys/kernel/sched_little_pair
```

Disable the mode without rebooting:

```sh
echo 0 > /proc/sys/kernel/sched_little_pair
```

The mode is disabled by default. It gates ordinary CFS wake/fork placement and staged LITTLE pair availability. While enabled, CFS migration is rejected if either the source or destination CPU has zero scheduler utilization. HMP migration also filters zero-util destinations, skips zero-util source CPUs in forced up/down migration, rechecks the source before active migration, and blocks idle-pull onto a zero-util destination. This deliberately prevents an idle CPU from being involved in a migration, even when it would otherwise be a natural idle-pull target. It does not offline CPUs or alter EEVDF, WALT accounting, EAS capacity calculations, cpufreq tables, or CPUFreq governor behavior.

The zero-load migration rule is specifically about scheduler-driven task migration; it does not guarantee that a CPU's measured load remains exactly zero. New-task placement is separate from migration. The mode is not a hard CPU isolation mechanism: IRQs, RT/deadline tasks, kernel threads, and tasks whose affinity excludes the preceding pair may still run on a gated CPU. If the live current/max frequency cannot be read, escalation stays gated rather than assuming saturation. Hardware validation is required before treating the mode as stable.
