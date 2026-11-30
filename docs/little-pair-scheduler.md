# MT6781 progressive unordered LITTLE scheduler mode

The six LITTLE CPUs remain hardware-online. The policy controls ordinary CFS/HMP placement and migration destinations; it does not hotplug CPUs.

- Initial state: any two active LITTLE CPUs are admitted. The pair is selected dynamically from the active LITTLE CPUs using current PELT utilization; no fixed CPU-number order is imposed.
- Progression: when every currently admitted LITTLE CPU independently reaches the shared PELT threshold, exactly one additional active LITTLE CPU is admitted.
- Selection: each newly admitted CPU is chosen from the remaining active LITTLE CPUs by lowest current PELT utilization. There is no predetermined CPU sequence.
- Admission is sticky: once admitted, a CPU remains eligible until the mode is disabled.

Controls:

- `/proc/sys/kernel/sched_single_mode`: 0 disables both cluster gates; 1 enables both. Default: 0.
- `/proc/sys/kernel/sched_single_threshold`: integer 0..100, shared with the BIG-cluster gate. Default: 100.

```sh
echo 99 > /proc/sys/kernel/sched_single_threshold
echo 1 > /proc/sys/kernel/sched_single_mode
```

A threshold of 0 satisfies the load condition immediately. A threshold of 100 requires every admitted LITTLE CPU to reach full PELT capacity before one more CPU is admitted. Changing the threshold while enabled affects the next progression step; already admitted CPUs remain admitted.

No CPU is offlined and no cpufreq policy is changed. Cross-cluster migration remains possible. A locked CPU is rejected as a normal destination by the CFS and HMP gates; a task whose affinity permits no other CPU cannot be moved outside its affinity mask. IRQs, RT/deadline tasks and per-CPU kernel threads are not fully controlled by this CFS/HMP policy.
