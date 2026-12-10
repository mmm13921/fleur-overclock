# Live CPU capacity margin

The public control is:

```sh
cat /proc/sys/kernel/sched_capacity_margin
echo 1280 > /proc/sys/kernel/sched_capacity_margin
```

This is a writable sysctl backed directly by Fleux V12's global `capacity_margin` variable. It is not a separate display value and is not copied into a boot-time snapshot.

The scheduler reads the current value at decision time:

- EAS / MTK `fits_capacity()`: `READ_ONCE(capacity_margin)`.
- HMP big-cluster admission: `HMP_CAPACITY_MARGIN` resolves to `READ_ONCE(capacity_margin)`.
- HMP little-cluster affordability and down-migration: reads the same live value.

Therefore changing the sysctl affects subsequent capacity-fit and migration decisions in EAS, HMP, and Hybrid (where the active policy invokes those checks). It does not directly set CPU frequency.

**Scale and range**

- Default: `1280` (25% headroom over the 1024 capacity scale).
- Range: `0..4096`.
- `1024`: no extra headroom.
- Higher values: stricter capacity admission; tasks need more spare CPU capacity.
- Lower values: more permissive capacity admission.

The build audit checks the sysctl's backing pointer and bounds, plus live reads in EAS and both HMP migration directions. Runtime behavior still needs confirmation on the device.
