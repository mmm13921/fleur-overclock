# MT6781 BIG single-core scheduler mode

CPU6 is the first BIG core. CPU7 remains hardware-online but is excluded from ordinary CFS/HMP destinations until CPU6 reaches the configured PELT utilization threshold.

Controls:

- `/proc/sys/kernel/sched_single_mode`: 0 disables both cluster gates; 1 enables both. Default: 0.
- `/proc/sys/kernel/sched_single_threshold`: integer 0..100, shared with the LITTLE-cluster gate. Default: 100.

```sh
echo 99 > /proc/sys/kernel/sched_single_threshold
echo 1 > /proc/sys/kernel/sched_single_mode
```

With threshold 99, CPU6 must reach 99% normalized PELT capacity before CPU7 is admitted. The load threshold is the only release condition: there is no frequency requirement. Once CPU7 is released, it stays eligible until the mode is disabled. Changing the threshold does not re-lock an already released CPU7.

No CPU is offlined and no cpufreq policy is changed. Cross-cluster migration remains possible through CPUs eligible under both cluster gates. A task whose affinity permits no other eligible CPU cannot be moved outside its affinity mask. IRQs, RT/deadline tasks and per-CPU kernel threads are not fully controlled by this CFS/HMP policy.
