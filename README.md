# MEYS Kernel — Redmi Note 11S 4G (fleur)

Custom Fleux-based kernel project for MediaTek MT6781 / Helio G96.

## Latest verified build

- MEYS V9.2 CPU-software experiment: [successful Actions run #22](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325); branch `test/meys-v9.2-cpu-software`; commit `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`.
- Flashable AnyKernel3 artifact: [run artifact 17859822303](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17859822303); SHA-256 `5d2755dfe6f17713d6635df1e20389213290d3dbe561cd90b255e3608d93ebf5`.
- **Device boot:** confirmed by the user for this exact commit/build on 2026-12-25. This is now the boot-confirmed V9.2 starting point.

## MEYS V9.2 documentation

- [V9.2 overview and current baseline](MEYS-V9.2/README.md)
- [Detailed change log](MEYS-V9.2/CHANGELOG.md)
- [Build configuration and CI checks](MEYS-V9.2/BUILD-CONFIG.md)
- [Separate experimental tracks](MEYS-V9.2/EXPERIMENTAL-TRACKS.md)

## Repository-wide audit

- [Every main-branch folder and file](repository-audit/directory-inventory.md)
- [Per-file Git blob index](repository-audit/main-file-index.tsv)
- [Branch-by-branch change audit](repository-audit/branch-deltas.md)

## Project documentation

- [Current project state](knowledge/current-state.md)
- [Complete repository change ledger](ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md)
- [Full Git history archive and commit index](commits/README.md)
- [Knowledge index](knowledge/README.md)
- [Build baselines](knowledge/build-baselines.md)
- [Build history](knowledge/history.md)
- [Mandatory preflight](knowledge/preflight.md)
- [Complete repository directory map](REPOSITORY-MAP.md)
- [Documentation index](docs/README.md)
- [Persistent debug archive](debug/README.md)
- [Virtual Core experiment](virtual-core/README.md)
- [VSMT software scheduler design](VSMT/README.md)
- [Android BPF integration archive](BPF/README.md)
- [EEVDF 6.18 research archive](eevdf-6.18/README.md)
- [Patch archive](patches/README.md)
- [RAM overclock research](RAM-OC/README.md)

## Evidence and change policy

- Every kernel patch/change must be committed and followed by an experimental GitHub Actions build.
- Keep source audit, patch application, compile, AnyKernel3 packaging, artifact upload, device boot and runtime validation as separate evidence levels.
- Preserve rollback points; never promote an experimental build without explicit user confirmation.
- Preserve existing filesystem, Project ID, FUSE, modem, scheduler, WALT/HMP/EEVDF, GPU, thermal and voltage layers unless requested.
- A README, patch archive or successful CI run is not proof that a feature is active or device-validated.
- Historical records and raw debug logs are retained as evidence; update their index/status notes without rewriting original log contents.
- VSMT is currently a design/specification archive only. It is not hardware SMT and no VSMT kernel implementation/build/runtime success is claimed.

## Device and source

- Redmi Note 11S 4G / `fleur`; MediaTek MT6781 / Helio G96.
- Physical topology: CPU0–5 Cortex-A55 LITTLE; CPU6–7 Cortex-A76 BIG.
- HyperOS 1 / Android 13; Linux 4.19.325 kernel family.
- Current source reference: Fleux. **Based on Fleux** — https://github.com/daliboss/Fleux.
