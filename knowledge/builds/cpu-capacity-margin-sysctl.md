# Runtime CPU capacity margin — MEYS V7

## Implementation
- Exposes Fleux V12's EAS/MTK `capacity_margin` through `/proc/sys/kernel/sched_capacity_margin` on both the full V7.3 profile and the CPU-capacity-fix profile.
- Boot default remains stock `1280`; sysctl accepts unsigned values from `0` to `4096`.
- MTK `fits_capacity()` in `fair.c` reads the live variable with `READ_ONCE`.
- Native Fleur HMP fast-cluster spare-capacity and oversubscription checks read the same variable with `READ_ONCE`; no separate hard-coded HMP margin remains.
- Capacity Margin is scheduler-only. Schedutil's linear and nonlinear frequency mappings exclude it, and the build audit rejects remaining references in CPUFreq mapping files.
- Changing CPUFreq governor does not alter the value or arithmetic used by scheduler-side EAS/HMP fit checks.
- Writes take effect immediately; a root boot script can set the desired value after procfs is mounted.
- Scale is 1024: 1280 is 25% headroom, 1024 is no extra headroom, and 0 removes the additional margin multiplier from EAS/MTK and HMP fit checks.

## Usage
```sh
cat /proc/sys/kernel/sched_capacity_margin
echo 1024 > /proc/sys/kernel/sched_capacity_margin
```

## Validation
The experimental workflow must pass patch audits, kernel compilation, AnyKernel3 packaging and ZIP integrity checks. Device boot/runtime validation under multiple CPUFreq governors remains necessary to confirm actual Little/Big migration response.
