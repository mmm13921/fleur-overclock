# MEYS 6.18 — Source Baseline and Port Gates

Date: 2026-12-20  
Branch: `MEYS-6.18`  
Repository: `mmm13921/fleur-overclock`

## Verified blocker

At the inspected branch HEAD, the root `Makefile` declares Linux 4.19.325 (VERSION=4, PATCHLEVEL=19, SUBLEVEL=325). The branch also contains legacy MT6781 platform files, including:

- `drivers/clk/mediatek/clk-mt6781.c`
- `drivers/pinctrl/mediatek/pinctrl-mt6781.c`
- `arch/arm64/boot/dts/mediatek/fleur.dts`

These files are part of the legacy 4.19 source tree. They are valuable references, but they are not yet a port to ACK 6.18.

The pinned Android 17 ACK r3 source was synchronized and its generic GKI build succeeded in an earlier CI run. That source was used in a temporary Actions workspace. It has not yet been imported as the tracked kernel source tree on this branch. Therefore, changing the legacy driver files in place and calling them 6.18 ports would be incorrect.

## Pinned source references

- Android 17 ACK r3 manifest commit: `46a1a5274ff0b40419952c861a8958bba5f28cfc`
- Android 17 ACK common commit: `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`
- Fleur device-tree reference commit: `45289f6f6e94fc90870d27477d42a89c735fcff5`
- MT6781 reference-kernel commit: `9996b68a1808b38f2f9e7798b26479e721bc2a84`

## Required implementation sequence

1. Import the pinned ACK 6.18 source into the branch as the actual tracked source tree. Preserve upstream provenance and licenses.
2. Reconcile the complete MT6781 reference inventory against ACK 6.18: driver source, headers, Kconfig, Makefiles, DT bindings, firmware interfaces, and dependencies.
3. Reconstruct the Fleur device tree using live FDT evidence. Resolve CPU MPIDR mapping, RAM map, reserved-memory regions, and firmware carveouts before enabling dependent devices.
4. Port platform foundations directly into source files: clock/reset, pinctrl/GPIO, regulators, power domains, interconnect, and interrupt dependencies.
5. Port CPU topology, MTK DVFS, SSPM IPI/CSRAM interfaces, thermal/LVTS, and power-management integration. Do not replace these with generic drivers unless the hardware contract is proven equivalent.
6. Port firmware-facing and peripheral subsystems: SCP/ADSP, storage, USB/PHY, display/GPU, audio, touch/input, modem-facing interfaces.
7. Integrate DTS/DTSI, bindings, Kconfig, Makefiles, and defconfig directly in the source tree.
8. Build and resolve compile/link/modpost and DT validation failures in incremental, committed batches.
9. Only after source integration, proceed to first boot, device testing, and final validation.

## Change policy

- Implementation changes belong directly in kernel source files (C, headers, Kconfig, Makefiles, DTS/DTSI, bindings, and configuration files).
- No build-time scripts may patch or rewrite kernel source.
- Scripts are allowed only for read-only audits, evidence collection, and validation.
- Every implementation batch must be committed to `MEYS-6.18` and built against its exact commit.
- Never mark a driver as ported merely because its filename or compatible string exists.
- Never infer bootability from a successful generic ACK GKI build.

## Current limitation

The current Stage 3 Actions run is still in progress at the time of this report. Its generated driver-gap inventory has not yet been reviewed. No new MT6781 driver implementation is claimed by this report.
