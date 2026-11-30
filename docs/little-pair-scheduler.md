# MT6781 LITTLE Pair-by-Pair Scheduler Mode

This scheduler mode stages ordinary CFS/HMP work across three LITTLE pairs:

1. CPU0-CPU1 are eligible first.
2. CPU2-CPU3 become eligible after **both** CPU0 and CPU1 reach the configured PELT load threshold.
3. CPU4-CPU5 become eligible after **both** CPU2 and CPU3 reach that threshold.

- `/proc/sys/kernel/sched_little_pair`: 0 disables; 1 enables. Default: 0.
- `/proc/sys/kernel/sched_little_pair_threshold`: integer **0..100**. Default: 100. Values above 100 are rejected.

```sh
echo 100 > /proc/sys/kernel/sched_little_pair_threshold
echo 1 > /proc/sys/kernel/sched_little_pair
```

Disable:

```sh
echo 0 > /proc/sys/kernel/sched_little_pair
```

The threshold is a percentage of each core's PELT capacity and is adjustable while the mode is enabled. Both cores in the preceding pair must independently reach it before the next pair is unlocked. Once unlocked, a pair remains eligible until the feature is disabled; disabling resets the stage immediately so the next enable starts again at CPU0-CPU1.

The migration restrictions apply only while this feature is enabled. When disabled, custom CFS/HMP gates return without restricting destinations, restoring normal scheduler migration. Idle CPUs are not globally rejected: a newly unlocked pair can receive work even when its instantaneous utilization is zero.

This is a placement/migration policy, not hard CPU isolation. IRQs, RT/deadline tasks, pinned tasks, per-CPU kernel threads, and vendor-specific work may still execute on a gated CPU. Offline predecessor CPUs are treated as unavailable to avoid deadlock.
