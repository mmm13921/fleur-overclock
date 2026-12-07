# Persistent debug archive — MEYS / Fleux V12

**Current documentation checkpoint:** 2026-12-07. The repository's authoritative current state is [`knowledge/current-state.md`](../knowledge/current-state.md); historical incident notes below are retained and must not be interpreted as a fresh diagnosis of the latest build.

Device: Redmi Note 11S 4G (`fleur`, MT6781), Fleux V12 / Linux 4.19.325. This directory is the persistent issue register and raw evidence archive. Keep it attached to experimental build manifests/AnyKernel packages where the workflow supports it. Update issue status only when supported by a reproducible source audit or a device test.

## Raw evidence files

The following captures are retained as original diagnostic inputs. Do not normalize, truncate or rewrite them when refreshing documentation:

- `4_5771666477878878152.txt`
- `console-ramoops-0.txt`
- `dmesg.txt`
- `getprop.txt`
- `telegram_debug_dmesg.txt`
- `telegram_debug_logcat.txt`
- `eevdf-failure.zip`

A file's presence is not proof that its issue is current or resolved. Use timestamps, build provenance and the corresponding test record.

## Issue register

### Cellular signal after prolonged screen-off
- Historical symptom: cellular registration/signal loss or reconnect after extended idle.
- Historical investigation covered CCCI, modem FSM, DPMAIF, CLDMA, CCIF and power/resume paths.
- A narrow DPMAIF resume guard was explored; it is not proof of RF recovery.
- Status: **not confirmed fixed by the records in this archive**. Re-test long screen-off, registration, calls and mobile data on the exact candidate build.

### Android/data and Android/obb access
- Historical issue: Android 13 scoped-storage/app-data access differed from the stock Fleur 4.19.191 mount behavior.
- An sdcardfs-enabled experiment froze after reaching the lock screen; later isolation disabled sdcardfs.
- Status: **unresolved / regression risk unless a later device test explicitly supersedes this record**. Do not change userdata, fstab or vold speculatively.

### Telegram downloads and screen recording
- A later user test reported these flows working, but the exact responsible patch is not established.
- Status: **user-reported fixed in a later build; regression test remains required**.

### F2FS, mount and Project ID
- Source-level compatibility work exists in the historical patch series.
- Project-ID metadata support is not the same as project-quota enforcement.
- Status: **full device and data-integrity acceptance is not established by source/CI evidence alone**.

### sdcardfs lock-screen freeze
- Status: **observed regression; root cause not proven**. Keep sdcardfs disabled unless a separately isolated test proves stability.

### CPU/GPU overclock experiments
- Historical frequency observations are not current safety limits or proof of stability on a different build.
- Preserve thermal, SSPM, PMIC and watchdog protections. Require boot, sustained-load, thermal and game-frametime validation for every new OC profile.

## Scheduler and VSMT tracking

- Keep the physical topology at eight CPUs: CPU0–5 LITTLE (Cortex-A55), CPU6–7 BIG (Cortex-A76).
- Virtual Core is a separate procfs/display-accounting experiment; its virtual IDs must not be treated as real schedulable CPUs.
- [VSMT design archive](../VSMT/README.md) is a separate proposed scheduler-level software-lane design. As of this documentation checkpoint it is **not implemented, not built and not device-validated**. Do not mark any debug issue fixed merely because VSMT documentation exists.
- VSMT acceptance must cover CFS/EEVDF, WALT, HMP/EAS, affinity/cpuset, RT/DL, hotplug, physical capacity accounting, frame pacing and suspend/resume.

## Evidence labels

Use only these labels in future updates:

- **FIXED** — supported by a repeatable device test on a named build.
- **MITIGATED** — workaround exists, with limitations stated.
- **UNRESOLVED** — issue remains.
- **REGRESSION** — a later build reintroduced or exposed the issue.
- **NOT DEVICE-TESTED** — source/CI evidence exists but no device result.

CI success, source audit, successful packaging and device boot are separate evidence levels. Preserve original logs as-is; append new logs with build ID/date instead of replacing prior evidence.
