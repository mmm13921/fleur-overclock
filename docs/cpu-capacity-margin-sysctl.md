# Live CPU capacity margin

The MEYS V8.8 build exposes two names for one live scheduler variable:

```sh
cat /proc/sys/kernel/cpu_capacity_margin_value
echo 1280 > /proc/sys/kernel/cpu_capacity_margin_value
cat /proc/sys/kernel/sched_capacity_margin
```

The compatibility name `sched_capacity_margin` remains available. Both sysctls write the same Fleux V12 `capacity_margin` variable, so reading either path returns the current value written through the other.

- Default: 1280.
- Range: 0–4096.
- Scale: 1024.
- EAS: MTK `fits_capacity()` reads `READ_ONCE(capacity_margin)` at decision time.
- HMP/Hybrid: governor-independent capacity checks use the same live value.
- CPUFreq governor selection remains separate; this parameter affects capacity admission, not frequency selection.

The value is therefore not a display-only setting: it is backed by the scheduler variable used by the runtime capacity-fit checks.
