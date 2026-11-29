# Runtime CPU capacity margin

The MEYS V7 MT6781 profile exposes Fleux V12's EAS/MTK capacity margin as:

```sh
cat /proc/sys/kernel/sched_capacity_margin
echo 1280 > /proc/sys/kernel/sched_capacity_margin
cat /proc/sys/kernel/sched_capacity_margin
```

- Default: `1280`
- Valid range: `0..4096`
- Scale: `1024`
- `1280`: 25% capacity headroom (stock Fleux value)
- `1024`: no additional headroom
- `0`: disables the EAS/MTK capacity headroom comparison for positive capacities

Writes take effect immediately; no reboot is required. To apply a value at boot,
put the same write command in a root boot script (for example a Kernel Manager
boot script or Magisk `service.d` script) after procfs is mounted.

The exposed value controls the EAS backing variable and MTK `fits_capacity()` comparison. The Fleur-native HMP migration guard remains separately fixed at `HMP_CAPACITY_MARGIN=1280`; it is intentionally not tied to this sysctl because that guard also influences down-migration decisions. The sysctl is bounded at 4096 to keep utilization multiplication within safe arithmetic limits. The final audit reports `schedutil_capacity_frequency_reads=0`, so this control does not alter schedutil frequency mapping.

The final build is run [46319173094](https://github.com/mmm13921/fleur-overclock/actions/runs/46319173094), source commit `463c8c356f47c9becb8cefaaffadae906b078a1f`. The user confirmed that MEYS V7 boots. Runtime read/write/readback for multiple values remains a separate validation item.
