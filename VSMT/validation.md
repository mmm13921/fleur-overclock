# VSMT Validation Plan

Status: **not yet implemented; no VSMT build or device result is claimed**.

## Pre-build gates

- [ ] Pin the exact Fleux V12 source commit and record the MEYS base commit.
- [ ] Review existing HMP/EAS, WALT, EEVDF, capacity-margin and scheduler patches.
- [ ] Confirm the physical topology remains eight CPUs (A55: 0–5, A76: 6–7).
- [ ] Specify `sched_vsmt_enable` and `sched_vsmt_nr` defaults, bounds and ABI.
- [ ] Add fail-fast patcher assertions and a source audit for all required scheduler hooks.
- [ ] Confirm disabled mode is behaviorally identical to the baseline.
- [ ] Run compile, image validation, AnyKernel packaging and ZIP integrity checks.

## Device checks

Read-only baseline checks:

    cat /sys/devices/system/cpu/possible
    cat /sys/devices/system/cpu/present
    cat /sys/devices/system/cpu/online
    cat /proc/sys/kernel/sched_vsmt_enable
    cat /proc/sys/kernel/sched_vsmt_nr

The last two paths are expected to be absent until the implementation is merged into a build; do not treat absence as a device fault.

After a dedicated experimental build:
1. Confirm boot and idle stability with VSMT disabled.
2. Confirm sysctl read/write/readback and invalid-value rejection.
3. Compare enabled/disabled task placement using scheduler tracepoints.
4. Stress wakeup, fork/exec, migration, affinity, cpuset and CPU hotplug.
5. Compare PELT/WALT utilization and cpufreq decisions; detect any double counting.
6. Test RT/DL workloads and cgroup constraints.
7. Test COD Mobile frame-time consistency, touch latency, thermals and suspend/resume.
8. Verify modem, storage and app data remain unchanged.

## Acceptance criteria

- Physical CPU masks and topology remain exactly 0–7.
- No capacity or utilization is multiplied by lane count.
- No task escapes affinity/cpuset or runs on an offline CPU.
- Disabled mode preserves baseline behavior.
- Enabled mode demonstrates measurable, repeatable scheduling benefit without regressions.
- Build, boot and runtime evidence are recorded separately. CI success alone is insufficient.
