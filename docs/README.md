> **وضعیت پروژه 2026-12-07:** مرجع وضعیت جاری [knowledge/current-state.md](../knowledge/current-state.md) است. این فهرست حوزه‌ای/تاریخی است و به‌تنهایی فعال بودن تمام patchها را اثبات نمی‌کند.

---

# Documentation Index

- [Complete repository change ledger](../ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md): first-build-to-current repository history, branch boundaries and archived Git evidence.
- [Full Git history archive](../commits/README.md): all-branch bundle, manifest and commit index.

- `walt-proc-sysctl.md`: WALT runtime controls and proc/sysctl interfaces.
- `conservative-governor.md`: Conservative governor behavior and validation.
- `cpuset-v2-runtime.md`: cgroup v2 CPUSET runtime helper.
- `scheduler-modes-port.md`: scheduler mode port notes.
- `scheduler-vm-tunable-limits.md`: scheduler and VM tunable bounds.
- `schedutil-static-capacity-test.md`: schedutil capacity mapping test.
- `dbs-sampling-rate-unlimited.md`: DBS sampling-rate implementation notes.
- `modem-resume-comparison.md`: modem DPMAIF resume guard comparison.
- `android-data-sdcardfs-v12-test.md` and `v12-stability-no-sdcardfs-test.md`: V12 storage/stability test records.
- OC changelogs and `overclock-safety.md`: overclock build history and constraints.

Build and runtime claims are labeled by their evidence level; CI success is not device boot validation.

## Virtual CPU / Virtual Core

- [MEYS Virtual Core overview](../virtual-core/README.md): 16 virtual display/accounting IDs mapped onto 8 physical MT6781 CPUs.
- [Architecture and mapping](../virtual-core/architecture.md): two aliases per physical CPU; 12 LITTLE and 4 BIG IDs.
- [Interface coverage](../virtual-core/interfaces.md): procfs reporting versus physical sysfs, cpufreq and cpuset boundaries.
- [Build history](../virtual-core/build-history.md): commits and CI evidence.
- [Device validation](../virtual-core/validation.md): read-only checks and runtime test plan.

## VSMT — Software Virtual SMT

- [VSMT overview and status](../VSMT/README.md): proposed scheduler-level logical lanes; explicitly not hardware SMT.
- [Architecture](../VSMT/architecture.md): physical CPU topology, lane model and capacity invariant.
- [Interfaces](../VSMT/interfaces.md): proposed `sched_vsmt_enable` and `sched_vsmt_nr` ABI.
- [Scheduler integration matrix](../VSMT/integration.md): CFS/EEVDF, WALT, HMP/EAS, RT/DL, migration and hotplug review.
- [Validation plan](../VSMT/validation.md): source, build and device acceptance gates.

## Android BPF

- [BPF implementation archive](../BPF/README.md): kernel-side scope, patcher snapshot, successful V7.9 run and Android userspace boundary.
- [BPF technical notes](../BPF/android-ebpf.md): kernel options, runtime limitations and ROM-side requirements.
- [V8.0 build workflow](../.github/workflows/build-meys-v8.0.yml): fresh MEYS V8.0 compile based on the successful BPF-enabled commit.


## Repository-wide audit

- [Audit index](../repository-audit/README.md)
- [Every folder and file](../repository-audit/directory-inventory.md)
- [Branch-by-branch technical deltas](../repository-audit/branch-deltas.md)


## MEYS V9.2

- [V9.2 overview and boot-confirmed baseline](../MEYS-V9.2/README.md)
- [Detailed change log](../MEYS-V9.2/CHANGELOG.md)
- [Build configuration](../MEYS-V9.2/BUILD-CONFIG.md)
- [Experimental tracks and merge boundaries](../MEYS-V9.2/EXPERIMENTAL-TRACKS.md)
