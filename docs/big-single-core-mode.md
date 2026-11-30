# MEYS Big-core single-first mode — MT6781

This scheduler mode stages ordinary CFS/HMP placement across the two big cores: CPU6 first, CPU7 second.

- `/proc/sys/kernel/sched_big_single_core`: 0 disables; 1 enables. Default: 0.
- `/proc/sys/kernel/sched_big_single_core_threshold`: CPU6 PELT load threshold, integer **0..100**. Default: 100. Values above 100 are rejected.

```sh
echo 100 > /proc/sys/kernel/sched_big_single_core_threshold
echo 1 > /proc/sys/kernel/sched_big_single_core
```

Disable:

```sh
echo 0 > /proc/sys/kernel/sched_big_single_core
```

While enabled, CPU7 is held out of ordinary CFS/HMP destinations until CPU6 reaches the selected PELT utilization threshold. Once reached, CPU7 remains eligible until the feature is disabled. The threshold is adjustable while enabled; lowering it can release CPU7 at the next scheduler evaluation, while raising it does not re-lock CPU7 after release.

Disabling resets the internal stage immediately, so the next enable always starts from CPU6. All project-specific restrictions are conditional on this feature being enabled; while disabled, normal scheduler migration is restored. The mode does not globally pin tasks or offline CPU7.

The comparison uses `cpu_util(6)` relative to `capacity_of(6)`. A value of 100 means full scheduler utilization. This is a CFS/HMP placement and migration policy, not hard CPU isolation: IRQs, RT/deadline tasks, pinned tasks, per-CPU kernel threads, and vendor-specific kernel work may still run on CPU7.
