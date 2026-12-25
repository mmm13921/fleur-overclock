# MEYS V9.2 — independent experimental tracks

The following tracks carry the V9.2 label but are not all part of the current boot-confirmed CPU-software baseline. Keep their source and validation status separate.

## 1. Boot-confirmed CPU-software baseline

- Branch: `test/meys-v9.2-cpu-software`
- Commit: `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`
- Status: CI success, AnyKernel3 artifact created, device boot confirmed by the user.
- Use this as the starting point for the next V9.2 change.

## 2. Earlier CPU-effective baseline

- Branch: `test/meys-v9.2-cpu-effective`
- Earlier confirmed commit: `164230d863b926a826efee162f9d80ee0286ee99`.
- The later branch head contains the G200-derived `DC ZVA` prohibited fallback in `arch/arm64/lib/clear_page.S`.
- Do not confuse the earlier boot confirmation with any other commit unless that exact build was tested.

## 3. I/O scheduler / Kconfig redesign

- Branch: `MEYS-V9.2`
- Observed paths: `block/Kconfig.iosched`, `arch/arm64/configs/fleur_defconfig`.
- The experiment replaces the legacy single-queue default choice with NOOP, enables MQ deadline and Kyber, and removes the old legacy CFQ/deadline/BFQ Kconfig options from that file.
- This is materially different from the CPU-software baseline, which checks `CONFIG_DEFAULT_CFQ=y` and `CONFIG_MQ_IOSCHED_DEADLINE=y`.
- Do not merge or combine without auditing the full block elevator implementation and runtime scheduler selection.

## 4. ARM64 errata backport experiment

- Branch: `test/meys-v9.2-arm64-backports`
- Paths: `arch/arm64/Kconfig`, `arch/arm64/kernel/cpu_errata.c`, `arch/arm64/include/asm/tlbflush.h`, `arch/arm64/configs/fleur_defconfig`, `docs/arm64-errata-backport.md`, and the build workflow.
- Proposes A55/A76 errata configuration and MIDR matching plus repeat-TLBI guard changes.
- This track is not included in the CPU-software baseline.
- Verify official affected MIDR ranges and exact workaround semantics before any merge. No boot confirmation is recorded for this independent track.

## Merge policy

Only the CPU-software commit above is currently the boot-confirmed V9.2 baseline. Independent tracks remain separate until each change has been audited, compiled, packaged and boot-tested on the target device.
