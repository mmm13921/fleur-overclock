# MT6781 BIG single-first scheduler mode

CPU6 is the first BIG core. CPU7 remains hardware-online but is excluded from ordinary CFS/HMP destinations until **both** conditions are true:

1. CPU6 PELT utilization reaches the configured threshold.
2. CPU6 current frequency is at least 2050 MHz (the highest MT6781 level-0 BIG OPP in Fleux V12).

Controls:

- `/proc/sys/kernel/sched_single_mode`: 0 disables; 1 enables. Default: 0.
- `/proc/sys/kernel/sched_single_threshold`: integer 0..100. Default: 100.

```sh
echo 99 > /proc/sys/kernel/sched_single_threshold
echo 1 > /proc/sys/kernel/sched_single_mode
```

A threshold of 0 satisfies only the utilization condition; the 2050 MHz condition is still required. Fleux V12's MT6781 OPP table defines the level-0 BIG maximum as 2050000 kHz; a 2055000 kHz condition is unreachable. Once CPU7 is released, it stays eligible until the mode is disabled. Changing the threshold does not re-lock an already released CPU7.

No CPU is offlined and no cpufreq policy is changed. Cross-cluster migration remains possible. A task whose affinity permits no other CPU cannot be moved outside its affinity mask. IRQs, RT/deadline tasks and per-CPU kernel threads are not fully controlled by this CFS/HMP policy.
