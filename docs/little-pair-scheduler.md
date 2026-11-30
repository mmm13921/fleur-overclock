# MT6781 progressive LITTLE single-core scheduler mode

All six LITTLE CPUs remain hardware-online. The policy controls ordinary CFS/HMP placement and migration destinations; it does not hotplug CPUs.

- Initial state: exactly one active LITTLE CPU is admitted. It is selected dynamically as the active LITTLE CPU with the highest normalized PELT utilization; no fixed CPU-number order is imposed.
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

With threshold 99, the initial LITTLE CPU must reach 99% normalized PELT capacity before the next LITTLE CPU is admitted. Every admitted CPU must reach the threshold before one more CPU is admitted. A threshold of 0 satisfies the load condition immediately. Changing the threshold while enabled affects the next progression step; already admitted CPUs remain admitted.

No CPU is offlined and no cpufreq policy is changed. Cross-cluster migration remains possible through CPUs eligible under both cluster gates. A task whose affinity permits no other eligible CPU cannot be moved outside its affinity mask. IRQs, RT/deadline tasks and per-CPU kernel threads are not fully controlled by this CFS/HMP policy.
