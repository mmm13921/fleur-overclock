# Runtime CPU capacity margin

The MEYS V7 MT6781 profile exposes one live margin through:

```sh
cat /proc/sys/kernel/sched_capacity_margin
echo 1024 > /proc/sys/kernel/sched_capacity_margin
cat /proc/sys/kernel/sched_capacity_margin
```

- Default: `1280`
- Valid range: `0..4096`
- Scale: `1024`
- `1280`: 25% capacity headroom (stock Fleux value)
- `1024`: no additional headroom
- `0`: removes the additional headroom multiplier from the EAS/MTK and HMP fit checks

The same backing variable is read at runtime by:
- EAS/MTK `fits_capacity()` in `kernel/sched/fair.c`
- Native Fleur HMP's fast-cluster spare-capacity and oversubscription checks in `kernel/sched/hmp.c`
- The optional schedutil capacity/frequency mapping when enabled by the profile

Writes take effect immediately; no reboot is required. To apply a value at boot,
put the same write command in a root boot script after procfs is mounted.

The sysctl uses an unsigned bounded handler. The maximum is 4096 to keep the
utilization multiplication within safe arithmetic limits. Thermal limits and
CPUFreq policy limits are unchanged.

Build audits verify that EAS/MTK and HMP both read the same live variable.
Actual migration behavior, including Little/Big placement under device workloads,
still requires device-side validation.
