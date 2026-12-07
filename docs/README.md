> **وضعیت پروژه 2026-12-02:** نامزد جاری MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ آخرین بررسی در مرحله کامپایل بود و هنوز artifact یا تأیید بوت ثبت نشده. این README فهرست حوزه‌ای/تاریخی است و به‌تنهایی فعال بودن تمام فایل‌های پوشه را اثبات نمی‌کند. مرجع جامع: [knowledge/current-state.md](../knowledge/current-state.md).

---

# Documentation Index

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
- [Interface coverage](../virtual-core/interfaces.md): implemented procfs reporting versus unimplemented sysfs, cpufreq and cpuset aliasing.
- [Build history](../virtual-core/build-history.md): commits and CI evidence.
- [Device validation](../virtual-core/validation.md): read-only checks and runtime test plan.


## Android BPF

- [BPF implementation archive](../BPF/README.md): kernel-side scope, patcher snapshot, successful V7.9 run and Android userspace boundary.
- [BPF technical notes](../BPF/android-ebpf.md): kernel options, runtime limitations and ROM-side requirements.
- [V8.0 build workflow](../.github/workflows/build-meys-v8.0.yml): fresh MEYS V8.0 compile based on the successful BPF-enabled commit.
