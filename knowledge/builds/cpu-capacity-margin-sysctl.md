# Runtime CPU capacity margin — MEYS V7

## Implementation
- Exposes Fleux V12's EAS/MTK `capacity_margin` through `/proc/sys/kernel/sched_capacity_margin`.
- Boot default remains stock `1280`; sysctl accepts unsigned values from `0` to `4096`.
- The MTK `fits_capacity()` comparison reads the live variable with `READ_ONCE`.
- Native Fleur HMP fast-cluster spare-capacity and oversubscription checks now read the same variable with `READ_ONCE`; no separate hard-coded HMP margin remains.
- Optional schedutil capacity/frequency mapping also reads the same live value when enabled.
- Writes take effect immediately; a root boot script can set the desired value after procfs is mounted.
- Scale is 1024: 1280 is 25% headroom, 1024 is no extra headroom, and 0 removes the additional margin multiplier from EAS/MTK and HMP fit checks.

## Usage
```sh
cat /proc/sys/kernel/sched_capacity_margin
echo 1024 > /proc/sys/kernel/sched_capacity_margin
```

## Validation
The experimental workflow must pass the patch audit, kernel compilation, AnyKernel3 packaging, and ZIP integrity checks. Device boot/runtime validation remains required to confirm actual Little/Big migration response.
