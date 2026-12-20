# MEYS 6.18 — Upstream Migration

## Target

Migrate the existing Redmi Note 11S (fleur, MT6781) kernel from the current vendor Linux 4.19.325 tree to the Android Common Kernel GKI release `android17-6.18-2026-12_r2` (kernel 6.18.39), pinned to an immutable release tag. This is a source migration, not a scheduler-only backport.

The Android 17 / 6.18 GKI target is intentional. A 6.18 GKI kernel is not an Android 13-supported GKI pairing according to the AOSP compatibility matrix; a device image intended to use this GKI target must be brought onto a compatible Android platform release as part of the eventual ROM integration.

## Migration rules

- Keep this branch as the sole working branch for the migration.
- Preserve the current 4.19 baseline and its device-specific material before replacing or restructuring source.
- Do not copy the 4.19 vendor defconfig wholesale into 6.18.
- Port each required MTK/fleur subsystem against 6.18 APIs; do not treat old vendor modules as binary-compatible.
- Keep generic GKI code separate from MTK/fleur vendor drivers and modules.
- Mark a subsystem complete only after source review, build validation, and device-level validation where applicable.
- Do not claim bootability or hardware support from a successful compile alone.

## Stage plan

1. Baseline inventory and preservation.
2. Import and pin the Android Common Kernel tag `android17-6.18-2026-12_r2` and its matching toolchain manifest.
3. Establish ARM64 GKI build configuration and a clean baseline build.
4. Port fleur device tree, bindings, boot integration, and storage/early-boot dependencies.
5. Port MT6781 platform foundations: clocks, resets, pinctrl, interconnect, IOMMU, DMA, regulators, PMIC, and power domains.
6. Port CPU topology, PSCI, CPUFreq/OPP, CPUIdle, thermal, devfreq, and MediaTek power-management firmware interfaces.
7. Port display/DRM, touch/input, GPU, camera/media, audio, sensors, USB, UFS, Wi-Fi, Bluetooth, GPS, and modem/CCCI.
8. Integrate Android GKI modules, vendor modules, KMI/symbol requirements, module loading, and partition placement.
9. Build kernel and modules; resolve compile, link, DTB/DTBO, and ABI issues.
10. Package a test image/AnyKernel only after image layout and boot-chain requirements are verified.
11. Boot and validate hardware subsystem-by-subsystem; collect dmesg, ramoops, and functional test results.
12. Remove obsolete 4.19-only compatibility scaffolding, document remaining gaps, and freeze a reproducible release.

## Stage 1 — baseline inventory

Status: **inventory started; source migration not yet performed**.

Verified from the current `MEYS-6.18` branch:

- Top-level `Makefile` reports Linux `4.19.325`; the branch name does not indicate that its source is already 6.18.
- `arch/arm64/configs/fleur_defconfig` is a vendor configuration with `CONFIG_ARCH_MEDIATEK=y`, `CONFIG_MACH_MT6781=y`, `CONFIG_NR_CPUS=8`, and numerous MTK-specific options for PMIC, SSPM, thermal, camera, audio, connectivity, and modem.
- `arch/arm64/boot/dts/mediatek/mt6781.dts` is a vendor MT6781 device tree containing CPU OPP tables, idle-state descriptions, and MediaTek low-power/firmware nodes.
- The current DTS labels CPUs 0–5 as Cortex-A55 and CPUs 6–7 as Cortex-A75. This conflicts with the reported device CPU identification of Cortex-A76 for the big cluster. Do not carry either value into the new DTS until verified against the device MIDR/CPU implementer and the correct SoC documentation.
- The current defconfig and DTS are inventory inputs only. Their vendor-specific settings and nodes require individual mapping to 6.18 drivers/bindings.

## Stage 1 — unresolved evidence

- Capture the complete current branch tree and identify all vendor driver directories, firmware dependencies, module lists, boot image scripts, and DT overlays.
- Record the exact current boot image layout (boot/vendor_boot/dtbo/vendor_dlkm/system_dlkm) from the target device.
- Verify CPU MIDR for CPUs 6–7 and confirm the actual MT6781 CPU implementation.
- Identify which currently loaded vendor modules are required by the existing Android userspace and whether their source is available for porting.
- Identify the actual device firmware interfaces for SSPM/SCP/MCUPM and modem.

## Completion gates

Stage 1 is complete only when the full source inventory and preservation plan are recorded. Stage 2 begins by importing the pinned `android17-6.18-2026-12_r2` ACK source; no 4.19 driver is considered ported merely because its configuration symbol exists in the new tree.
