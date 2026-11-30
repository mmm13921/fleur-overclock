# MT6781 single-core-first scheduler mode

This experimental profile uses one shared runtime switch and threshold:

- `/proc/sys/kernel/sched_single_mode`: 0 disables the policy; 1 enables it. Default: 0.
- `/proc/sys/kernel/sched_single_threshold`: normalized PELT threshold from 0 to 100. Default: 100.

Example:
```sh
echo 99 > /proc/sys/kernel/sched_single_threshold
echo 1 > /proc/sys/kernel/sched_single_mode
```

BIG cluster:
- CPU6 is the first eligible BIG CPU.
- CPU7 remains online but is excluded from ordinary CFS/HMP placement and HMP migration destinations until CPU6 reaches the threshold.
- CPU7 is admitted once and remains eligible until the mode is disabled.

LITTLE cluster:
- Exactly one active LITTLE CPU is admitted initially. The busiest one is selected using normalized PELT utilization.
- Only after every currently admitted LITTLE CPU reaches the threshold is exactly one more LITTLE CPU admitted.
- The next CPU is the least-loaded remaining active LITTLE CPU, using normalized PELT utilization.
- Each admitted CPU remains eligible until the mode is disabled.

The policy does not offline CPUs, change cpufreq policies, or change filesystem behavior. It filters ordinary CFS/EAS/HMP placement and migration. Cross-cluster migration remains available through eligible CPUs. If a task's affinity mask contains no eligible CPU, its affinity remains authoritative rather than stranding the task.

IRQ affinity, RT/deadline scheduling, and per-CPU kernel threads are outside this CFS/HMP placement policy. Hardware validation is required; a successful CI build does not prove device bootability.
