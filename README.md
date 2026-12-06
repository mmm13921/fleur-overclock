# MEYS Kernel — Redmi Note 11S 4G (fleur)

Custom Fleux-based kernel project for MediaTek MT6781 / Helio G96.

## Latest experimental track — MEYS V7.7 / Virtual Core

- Virtual-core work: [virtual-core/](virtual-core/README.md)
- Latest checked workflow: [Build #339](https://github.com/mmm13921/fleur-overclock/actions/runs/47679645654)
- Source branch: `feature/meys-virtual-16core`
- Latest checked commit: `f0c9229f13928a1877fd18a039e48df2594af15d`
- Last checked status: **in progress** at kernel compilation; AnyKernel3 packaging and artifact upload had not started.
- Earlier Build #335 [run 47677300372](https://github.com/mmm13921/fleur-overclock/actions/runs/47677300372) completed successfully and the user reported that it booted. Later virtual-load and CPU-mask changes are not covered by that boot confirmation.

The virtual-core model represents each of the 8 physical CPUs with two display/accounting aliases. It does not create 16 physical or independently schedulable CPUs. See the interface coverage and safety limitations in [virtual-core/interfaces.md](virtual-core/interfaces.md).

## Project knowledge

- [Current project state](knowledge/current-state.md)
- [Knowledge index](knowledge/README.md)
- [Build baselines](knowledge/build-baselines.md)
- [Build history](knowledge/history.md)
- [Mandatory preflight](knowledge/preflight.md)
- [Documentation index](docs/README.md)
- [Virtual-core design, patch snapshot and validation](virtual-core/README.md)
- [Patch archive](patches/README.md)
- [Persistent debug archive](debug/README.md)

## Project rules

- Every kernel patch/change must be committed and followed by an experimental GitHub Actions build.
- Keep source audit, compile, packaging, artifact upload, device boot and runtime validation as separate evidence levels.
- Preserve rollback points; never promote an experimental build without explicit user confirmation.
- Preserve existing filesystem, Project ID, FUSE, modem, scheduler, WALT/HMP/EEVDF and GPU layers unless requested.
- Current source reference: Fleux. **Based on Fleux** — https://github.com/daliboss/Fleux.

## Device

- Redmi Note 11S 4G / `fleur`; MediaTek MT6781 / Helio G96.
- HyperOS 1 / Android 13; Linux 4.19.325 kernel family.
