# Virtual Core Device Validation

## Before testing

- Keep a known-good AnyKernel3 ZIP available for rollback.
- Record kernel version, boot image and build run ID.
- Do not change real CPU online/possible/present masks for this test.
- Start with `meys_vcore_enable=0`; verify the baseline scheduler path first.

## Read-only checks

```sh
cat /proc/cpuinfo | grep -c '^processor'
grep '^cpu[0-9]' /proc/stat
cat /proc/stat | head -n 1
cat /proc/sys/kernel/sched_nr_cpu
cat /proc/sys/kernel/meys_vcore_enable
cat /sys/devices/system/cpu/possible
cat /sys/devices/system/cpu/present
cat /sys/devices/system/cpu/online
ls -d /sys/devices/system/cpu/cpu[0-9]*
```

Expected interpretation:
- proc cpuinfo may contain 16 processor records.
- proc stat may contain cpu0–cpu15 rows; paired rows should match the transformed physical accounting.
- aggregate cpu row remains the actual eight-CPU total.
- sysfs masks and device directories are expected to remain physical (eight CPUs) in this implementation.
- `sched_nr_cpu` should read 16 by default; scheduler policy switch should read 0 by default.

## Runtime load checks

Compare each pair:
- cpu0/cpu1 ↔ physical cpu0
- cpu2/cpu3 ↔ physical cpu1
- ...
- cpu14/cpu15 ↔ physical cpu7

The displayed virtual load should approximate `min(100%, 2 × physical load)`. It is not expected to match every app's percentage because monitor apps can calculate utilization from different counters or sample windows.

## Frequency checks

Current patch does not create standard sysfs frequency aliases for cpu8–cpu15. Physical CPU7 frequency should be read from its real cpufreq policy; CPU14 and CPU15 frequency mirroring is still an unimplemented interface requirement.

## Gaming / stability

Only after a build is completed, packaged, integrity-checked and booted:
1. Test idle and screen-on behavior.
2. Check CPU frequency and thermal throttling under COD Mobile.
3. Compare frame-time consistency and touch latency, not only average FPS.
4. Check app launch, suspend/resume, calls, mobile data and storage.
5. Compare scheduler switch off/on separately; do not assume enabling virtual lanes improves performance.
6. Revert to the known-good ZIP if boot, radio, thermal or scheduling regressions appear.
