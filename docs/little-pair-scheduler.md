# MT6781 LITTLE Pair-by-Pair Scheduler Mode

This experimental scheduler mode stages ordinary CFS work across the three LITTLE pairs:

1. CPU0-CPU1 are the first pair and remain eligible.
2. CPU2-CPU3 become eligible only after **both** CPU0 and CPU1 independently reach the configured PELT load threshold.
3. CPU4-CPU5 become eligible only after **both** CPU2 and CPU3 reach the same threshold.

The threshold is a percentage from 0 to 100; the default is 100. Escalation is based on PELT load only. No cpufreq-frequency condition is used. Escalation is latched: after a pair is unlocked, it stays eligible even if the earlier pair's load falls as work spreads out. Disabling the mode resets the stage to CPU0-CPU1; re-enable it to start a fresh sequence.

Runtime controls:

```sh
cat /proc/sys/kernel/sched_little_pair
cat /proc/sys/kernel/sched_little_pair_threshold
echo 100 > /proc/sys/kernel/sched_little_pair_threshold
echo 1 > /proc/sys/kernel/sched_little_pair
```

Disable the mode without rebooting:

```sh
echo 0 > /proc/sys/kernel/sched_little_pair
```

The scheduler gate covers CFS wake/fork placement, fair load balancing, HMP destination selection, forced up/down migration, and idle-pull. CPUs in a not-yet-unlocked pair are excluded as migration destinations. Once a pair is unlocked, it may receive work normally, including migration while its CPUs are initially idle. A previous blanket zero-util migration rejection prevented newly unlocked pairs from receiving migrated work and has been removed.

The mode does not offline CPUs or alter EEVDF, WALT accounting, EAS capacity calculations, cpufreq tables, or CPUFreq governor behavior. It is not a hard CPU isolation mechanism: IRQs, RT/deadline tasks, kernel threads, and tasks whose affinity excludes the preceding pair may still run on a gated CPU. If a predecessor CPU is offline, it is treated as unavailable so escalation cannot deadlock. Hardware validation is required before treating the mode as stable.
