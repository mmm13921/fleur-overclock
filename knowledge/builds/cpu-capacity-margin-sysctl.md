# Runtime CPU capacity margin — MEYS V7

## Implementation
- Exposes Fleux V12's EAS/MTK `capacity_margin` through `/proc/sys/kernel/sched_capacity_margin`.
- Boot default remains stock `1280`; sysctl accepts unsigned values from `0` to `4096`.
- The MTK `fits_capacity()` comparison reads the live variable with `READ_ONCE`.
- The optional schedutil capacity/frequency mapping also reads the same live value.
- Writes take effect immediately; a root boot script can set the desired value after procfs is mounted.
- Fleur-native HMP migration guard remains separate at `HMP_CAPACITY_MARGIN=1280` to preserve down-migration behavior.

## Usage
```sh
cat /proc/sys/kernel/sched_capacity_margin
echo 1024 > /proc/sys/kernel/sched_capacity_margin
```

Scale is 1024: 1280 is 25% headroom, 1024 is no extra headroom, and 0 disables the EAS/MTK capacity-headroom comparison for positive capacities. The maximum is bounded at 4096 to keep utilization multiplication within safe arithmetic limits.

## Validation
The experimental workflow must pass the patch audit, kernel compilation, AnyKernel3 packaging, and ZIP integrity checks. Device boot/runtime validation remains required before promotion to the stable baseline.
