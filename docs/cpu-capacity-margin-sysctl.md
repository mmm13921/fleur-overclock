# Live CPU capacity margin

The MEYS V8.8 build keeps the original parameter name:

```sh
cat /proc/sys/kernel/sched_capacity_margin
echo 1280 > /proc/sys/kernel/sched_capacity_margin
```

The sysctl writes directly to Fleux V12's `capacity_margin` backing variable. The EAS `fits_capacity()` test reads that variable at decision time through `READ_ONCE(capacity_margin)`; governor-independent HMP capacity checks use the same live value.

- Default: 1280.
- Range: 0–4096.
- Scale: 1024.
- The parameter changes capacity admission and migration/load-balancing decisions that depend on `fits_capacity()`; it does not select or set CPU frequency.

This is the original `sched_capacity_margin` control, not a display-only setting or a second alias.
