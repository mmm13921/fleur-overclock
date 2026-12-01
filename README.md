# MEYS V7.3 — Redmi Note 11S 4G (fleur)

Custom Fleux-based kernel project for MediaTek MT6781 / Helio G96.

## Current V7.3 candidate
- Branch: `fs-4.14-port`
- Actions: [MEYS V7.3 run 46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)
- Commit: `f6e4a834310f2dd0f7a9164b3f3aa50246b57cdf`
- Last checked: kernel compilation in progress; no artifact/release/boot confirmation.
- Intended kernel string: `4.19.325-MEYS-V7.3`.
- Capacity monitor: requested; exact artifact/script inclusion awaits inspection after workflow completion.

**CI progress or compile success is not device validation.** Last documented device-confirmed scheduler rollback point remains Build 132 until the user confirms a newer build boots and behaves correctly. V7.3 FS/modem work and core-pair scheduler experiments remain separate tracks.

## Project records
- [Authoritative current state](knowledge/current-state.md)
- [V7.3 run 46765745472 detailed record](knowledge/builds/MEYS-V7.3-run-46765745472.md)
- [Knowledge index](knowledge/README.md)
- [Build baselines](knowledge/build-baselines.md)
- [Build history](knowledge/history.md)
- [Mandatory preflight](knowledge/preflight.md)
- [Core-pair scheduler archive](core-pair/README.md)
- [Persistent debug archive](debug/README.md)
- [Patch archive index](patches/README.md)
- [Documentation index](docs/README.md)
- [EEVDF 6.18 research archive](eevdf-6.18/README.md)
- [RAM overclock research](RAM-OC/README.md)

## Project rules
- Every kernel patch/change must be committed and followed by an experimental build.
- Keep source audits, compile, packaging, artifact upload, device boot and runtime validation as separate evidence levels.
- Preserve rollback points; never promote an experimental build without explicit user confirmation.
- Preserve existing FS, Project ID, FUSE, modem, scheduler, WALT/HMP/EEVDF and GPU layers unless requested.
- Current source reference: Fleux V12. **Based on Fleux** — https://github.com/daliboss/Fleux.

## Device
- Redmi Note 11S 4G / `fleur`; MediaTek MT6781 / Helio G96.
- HyperOS 1 / Android 13; Linux 4.19.325 kernel family.
