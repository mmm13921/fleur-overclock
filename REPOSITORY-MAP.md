# Repository directory map

This map covers every directory currently present on `main`. Every directory has a `README.md` index after this documentation pass. File contents, source patches, workflow behavior and raw diagnostic captures remain distinct from their folder indexes.

## Active project and top-level domains

| Directory | Purpose |
|---|---|
| `.github/workflows/` | GitHub Actions build, audit, packaging and release workflows |
| `BPF/` | Android BPF kernel integration notes and patcher |
| `BPF/fleux-v12/` | MEYS-maintained BPF hand-off package for the pinned upstream V12 source |
| `RAM-OC/` | LPDDR4X / DRAM overclock research; no RAM OC is enabled by these notes |
| `VSMT/` | Proposed software virtual-SMT scheduler design; not yet implemented |
| `virtual-core/` | Virtual CPU display/accounting experiment, separate from VSMT |
| `core-pair/` | Historical LITTLE/BIG core-pair scheduler experiments |
| `debug/` | Persistent issue register and original diagnostic captures |
| `docs/` | Human-readable subsystem documentation and test records |
| `knowledge/` | Current state, baselines, project decisions and build evidence |
| `knowledge/builds/` | Per-build reports, CI failure records and technical audits |
| `research/android13-mediaprovider/` | Android 13 MediaProvider/FUSE Project-ID bridge research |
| `scripts/` | Canonical build, patch, audit, packaging and runtime-check scripts |
| `branch-dump/` | Historical branch-tip inventory; not a live branch pointer |
| `ali changes/` | Repository-wide chronological change ledger, from first build to current refs |
| `commits/` | Archived all-branch Git bundle, branch manifest, and deduplicated commit index |

## Scheduler and performance archives

| Directory | Purpose |
|---|---|
| `eevdf/` | EEVDF backport and audit snapshots |
| `eevdf/patches/` | EEVDF patcher snapshots |
| `eevdf-6.18/` | Consolidated Linux 6.18 EEVDF porting archive |
| `eevdf-6.18/ci/` | Historical EEVDF CI snapshots |
| `eevdf-6.18/patches/` | Ordered EEVDF patcher snapshots |
| `patches/capacity/` | Capacity-margin and schedutil patch variants |
| `patches/conservative/` | Conservative governor and DBS sampling notes/scripts |
| `patches/eevdf/` | EEVDF core and legacy-cleanup patch archive |
| `patches/hmp/` | MT6781 HMP integration |
| `patches/hmp/reference/` | HMP donor/reference source |
| `patches/limits/` | Scheduler sysctl bound handling |
| `patches/modem/` | Modem DPMAIF power-management compatibility |
| `patches/scheduler/` | Scheduler modes and historical latency experiments |
| `patches/walt/` | WALT integration, controls and runtime checks |
| `patches/walt/reference/` | WALT donor/reference source |
| `patches/overclock/` | Historical CPU/GPU overclock patch variants |
| `patches/apply/` | Numbered legacy patch applicators |
| `patches/config/` | Build-time kernel configuration helpers |
| `patches/installers/` | Historical AnyKernel packaging helpers |

## Filesystem and vendor references

| Directory | Purpose |
|---|---|
| `patches/filesystem/` | F2FS, mount, Project ID and FUSE compatibility |
| `vendor/hmp-fleur-4.14/` | Pinned Fleur HMP reference source |
| `vendor/walt-fleur-4.14/` | Pinned Fleur WALT/HMP reference source |
| `vendor/walt-qualcomm-4.19/` | Qualcomm WALT donor source; not a drop-in MTK port |

## Historical archive

| Directory | Purpose |
|---|---|
| `archive/legacy-meys/` | Preserved nested legacy project snapshot; not the canonical active tree |
| `archive/legacy-meys/.github/workflows/` | Historical workflow copies |
| `archive/legacy-meys/docs/` | Historical documentation and changelogs |
| `archive/legacy-meys/eevdf/` | Legacy EEVDF archive |
| `archive/legacy-meys/eevdf/patches/` | Legacy EEVDF patch snapshots |
| `archive/legacy-meys/modem/` | Legacy modem research |
| `archive/legacy-meys/patches/` | Legacy numbered patch archive |
| `archive/legacy-meys/patches/apply/` | Legacy source patchers |
| `archive/legacy-meys/patches/config/` | Legacy config helpers |
| `archive/legacy-meys/patches/installers/` | Legacy AnyKernel helpers |
| `archive/legacy-meys/research/android13-mediaprovider/` | Legacy MediaProvider bridge research |
| `archive/legacy-meys/scripts/` | Legacy build and utility scripts |

## Maintenance rules

1. Root `README.md`, this map, and `knowledge/current-state.md` are the entry points.
2. Each directory's README explains its local contents and whether they are active, archived, reference-only or experimental.
3. Do not rewrite original debug logs, binary artifacts, patch payloads or workflow source merely to refresh documentation dates.
4. Any code/patch change requires source review, commit, and a dedicated experimental build. Documentation-only commits do not count as kernel implementation or a kernel build.
5. Update build evidence and device validation separately; never promote a candidate without explicit user confirmation.


## Full repository audit

- `repository-audit/README.md` — audit index and scope.
- `repository-audit/directory-inventory.md` — all 92 main-branch directories and their files.
- `repository-audit/main-file-index.tsv` — all 418 main-branch files, exact blob SHAs and sizes.
- `repository-audit/branch-deltas.md` — live branch tips, technical deltas and audit limits.


## MEYS V9.2 documentation

| Directory | Purpose |
|---|---|
| `MEYS-V9.2/` | Consolidated V9.2 overview, detailed changes, build/configuration evidence, and separate experimental-track status. |
