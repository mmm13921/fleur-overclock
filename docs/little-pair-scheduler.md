# MT6781 LITTLE 3+3 staged scheduler mode

The LITTLE cluster stays hardware-online. This mode only excludes selected CPUs from ordinary CFS/HMP placement and migration destinations.

- Stage 1: CPU0, CPU1 and CPU2 are eligible.
- Stage 2: CPU3, CPU4 and CPU5 are all released together only after **each** of CPU0, CPU1 and CPU2 independently reaches the configured PELT utilization threshold.
- The release is latched until the mode is disabled; a later load drop does not re-lock the second group.

Controls:

- `/proc/sys/kernel/sched_little_pair`: 0 disables; 1 enables. Default: 0.
- `/proc/sys/kernel/sched_little_pair_threshold`: integer 0..100. Default: 100.

```sh
echo 99 > /proc/sys/kernel/sched_little_pair_threshold
echo 1 > /proc/sys/kernel/sched_little_pair
```

A threshold of 0 satisfies the load condition immediately. A threshold of 100 requires each first-stage core to reach its full PELT capacity. The threshold can be changed while enabled; if the stage has already unlocked, it stays unlocked.

No CPU is offlined and no cpufreq policy is changed. Cross-cluster migration remains possible. A locked CPU is rejected as a normal destination by the CFS and HMP gates; a task whose affinity permits no other CPU cannot be moved outside its affinity mask. IRQs, RT/deadline tasks and per-CPU kernel threads are not fully controlled by this CFS/HMP policy.
