# MEYS project knowledge base

**Current status source:** [`current-state.md`](current-state.md). This index is the navigation point for project history, device facts, build baselines, technical decisions, open issues and CI evidence. Older build numbers and branch records in this folder are historical unless the current-state document explicitly promotes them.

## Mandatory workflow

Before changing kernel source or triggering a build, read [`preflight.md`](preflight.md). Every source patch must be committed and followed by an experimental GitHub Actions build. Keep source audit, patch application, compile, AnyKernel packaging, artifact upload, device boot and runtime validation separate.

## Repository-wide history

- [Complete repository change ledger](../ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md): first-build-to-current main history, archived all-branch commit graph, live branch tips and audit boundaries.
- [Git history archive](../commits/README.md): 2026-12-20 bundle, 171-branch manifest, commit index and 2026-12-25 live branch-head inventory.

## Core references

| Document | Scope |
|---|---|
| [Current state](current-state.md) | Current baseline, known features, active work and open validation |
| [Build baselines](build-baselines.md) | Historical and confirmed rollback points |
| [History](history.md) | Project chronology and decisions |
| [Device platform](device-platform.md) | fleur / MT6781 topology and platform facts |
| [Boot and AnyKernel](boot-anykernel.md) | Boot image, installer and packaging |
| [Preflight](preflight.md) | Required source/build checks |
| [HMP scheduler](hmp-scheduler.md) | HMP/EAS/Hybrid architecture |
| [Modem DPMAIF](modem-dpmaif.md) | Modem suspend/resume analysis |
| [Storage and app data](storage-data.md) | F2FS, FUSE, Project ID and Android data |
| [Performance / touch / GPU](performance-touch-gpu.md) | COD Mobile, touch, frequencies and performance |
| [Screen recorder EACCES](screenrecorder-eacces.md) | MediaStore/FUSE permission investigation |
| [Project build records](builds/README.md) | Individual build evidence and CI failures |

## Independent feature archives

- [Virtual Core](../virtual-core/README.md): virtual display/accounting IDs; not hardware SMT.
- [VSMT](../VSMT/README.md): proposed scheduler software lanes; not implemented or device-validated.
- [BPF](../BPF/README.md): kernel-side Android BPF support and userspace boundary.
- [EEVDF 6.18](../eevdf-6.18/README.md): historical EEVDF backport research.
- [RAM overclock research](../RAM-OC/README.md): source/device evidence and safety constraints.
- [Persistent debug archive](../debug/README.md): unresolved issues and raw log inventory.

## Evidence rules

- A patch in an archive is not necessarily active in the current workflow.
- A green Actions run proves only the steps performed by that workflow.
- Never claim boot/runtime success without a named build and device evidence.
- Preserve unresolved modem, storage, scheduler, thermal and GPU regressions until explicit tests close them.
- Do not rewrite raw diagnostic captures; append new evidence with its build ID and date.


## Full repository audit

- [Repository audit index](../repository-audit/README.md)
- [Main directory and file inventory](../repository-audit/directory-inventory.md)
- [Branch-by-branch technical changes](../repository-audit/branch-deltas.md)


## MEYS V9.2 current baseline

- [V9.2 overview](../MEYS-V9.2/README.md)
- [Detailed V9.2 changes](../MEYS-V9.2/CHANGELOG.md)
- [Build configuration and validation](../MEYS-V9.2/BUILD-CONFIG.md)
- [Separate experimental branches](../MEYS-V9.2/EXPERIMENTAL-TRACKS.md)
