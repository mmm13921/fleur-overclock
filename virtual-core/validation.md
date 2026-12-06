# Virtual Core Device Validation

## Before flashing

- Keep the known-good MEYS V7.7 AnyKernel3 ZIP and a boot-image backup for rollback.
- Record the exact Actions run ID and kernel version.
- Do not alter physical CPU online/possible/present masks.
- Treat 16 IDs as presentation aliases, not real CPUs.

## Read-only checks

    grep -c '^processor' /proc/cpuinfo
    grep '^cpu[0-9]' /proc/stat
    head -n 1 /proc/stat
    cat /proc/sys/kernel/sched_nr_cpu
    cat /proc/sys/kernel/sched_vcore_enable
    cat /sys/devices/system/cpu/possible
    cat /sys/devices/system/cpu/present
    cat /sys/devices/system/cpu/online
    ls -d /sys/devices/system/cpu/cpu[0-9]*

Expected interpretation:
- procfs may display 16 labels if the reporting patch is active.
- Aggregate cpu line remains the native eight-CPU aggregate.
- Sysfs masks, affinity and cpuset remain physical 0–7.
- sched_nr_cpu defaults to 16 and accepts 8–1024 if the patch is active.
- sched_vcore_enable is not considered an active scheduler feature until a verified implementation exists.

## Pair validation

- virtual 0/1 ↔ physical CPU0
- virtual 2/3 ↔ physical CPU1
- virtual 4/5 ↔ physical CPU2
- virtual 6/7 ↔ physical CPU3
- virtual 8/9 ↔ physical CPU4
- virtual 10/11 ↔ physical CPU5
- virtual 12/13 ↔ physical CPU6
- virtual 14/15 ↔ physical CPU7

Check processor IDs and frequency metadata. BIG must correspond to virtual IDs 12–15, backed by physical CPUs 6–7. A 16-row count alone is insufficient.

## Load presentation

The experimental per-row formula is approximately min(100%, 2 × physical busy%). Both aliases should reflect the same physical source. Apps may calculate utilization from different counters and sample windows.

## Gaming / stability

Only test after successful compile, ZIP integrity verification and artifact upload:
1. Boot and idle stability.
2. CPU frequency, temperature and throttling during COD Mobile.
3. Frame-time consistency and touch latency, not just average FPS.
4. Suspend/resume, mobile network, calls and storage.
5. Compare any future scheduler implementation with its switch off/on separately.
6. Roll back if boot, radio, thermal or scheduler regressions appear.
