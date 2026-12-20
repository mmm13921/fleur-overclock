# MEYS 6.18 — Upstream Migration

## Target

Migrate the existing Redmi Note 11S (fleur, MT6781) kernel from the current vendor Linux 4.19.325 tree to the Android Common Kernel GKI release `android17-6.18-2026-12_r1`, pinned to the verified immutable release tag. The official release page currently confirms r1; no r2 or 6.18.39 claim is made. This is a source migration, not a scheduler-only backport.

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
2. Import and pin the Android Common Kernel tag `android17-6.18-2026-12_r1` and its matching toolchain manifest.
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
- The current DTS labels CPUs 0–5 as Cortex-A55 and CPUs 6–7 as Cortex-A75. The device owner has explicitly confirmed that CPUs 6–7 are Cortex-A76; therefore the existing A75 compatible is treated as incorrect for the target device. Before finalizing the new 6.18 CPU nodes, capture MIDR from the device and cross-check the implementer/part number.
- The current defconfig and DTS are inventory inputs only. Their vendor-specific settings and nodes require individual mapping to 6.18 drivers/bindings.

## Stage 1 — unresolved evidence

- Capture the complete current branch tree and identify all vendor driver directories, firmware dependencies, module lists, boot image scripts, and DT overlays.
- Record the exact current boot image layout (boot/vendor_boot/dtbo/vendor_dlkm/system_dlkm) from the target device.
- Capture CPU MIDR for CPUs 6–7 as an independent hardware cross-check; the user has confirmed these cores are Cortex-A76.
- Identify which currently loaded vendor modules are required by the existing Android userspace and whether their source is available for porting.
- Identify the actual device firmware interfaces for SSPM/SCP/MCUPM and modem.

## Completion gates

Stage 1 is complete only when the full source inventory and preservation plan are recorded. Stage 2 begins by importing the pinned `android17-6.18-2026-12_r1` ACK source; no 4.19 driver is considered ported merely because its configuration symbol exists in the new tree.


## Stage 1 — detailed source audit (2026-12-20)

### Repository and branch

- Repository: `mmm13921/fleur-overclock` (public; linked GitHub permissions report push/admin access).
- Working branch: `MEYS-6.18`.
- Comparison against `main`: branch is 75 commits ahead and 0 behind. The compare endpoint returned a capped 300-file listing, so that listing is not treated as a complete file inventory.
- Branch name is a project label only: the source Makefile still identifies Linux 4.19.325.
- Source provenance in README/changelog identifies Fleux V15 as the imported base, with MEYS changes integrated afterward.

### Kernel build and configuration

- Root Makefile: Linux 4.19.325; kernel NAME is `MEYS V9.0`.
- `fleur_defconfig`: 566 lines; 518 enabled CONFIG assignments, 37 disabled CONFIG assignments; 139 enabled symbols containing MTK/MT6781 identifiers.
- Confirmed: `CONFIG_ARCH_MEDIATEK=y`, `CONFIG_MACH_MT6781=y`, `CONFIG_NR_CPUS=8`, `CONFIG_MODULES=y`, `CONFIG_CPU_FREQ=y`, `CONFIG_THERMAL=y`, `CONFIG_MTK_TINYSYS_SSPM_SUPPORT=y`, `CONFIG_MTK_TINYSYS_SCP_SUPPORT=y`, `CONFIG_LTO_CLANG=y`, and `CONFIG_THINLTO=y`.
- The config does not show explicit `CONFIG_MODULE_UNLOAD` or `CONFIG_MODVERSIONS` assignments. Their effective values must be checked from the generated .config before planning module ABI and unload behavior.
- Device build configuration is vendor `fleur_defconfig`, not GKI `gki_defconfig`; it cannot be reused as a GKI configuration unchanged.
- `kenv.mk` selects MTK build config suffixes and Android kernel build arguments. Android.mk builds the legacy `Image.gz-dtb` and DTB/DTBO using Android build variables.
- Two checked-in workflow files are `.github/workflows/port-meys-v89-source.yml` (Clang 24 / ThinLTO build and source audits) and `.github/workflows/meys-v9-gcc.yml` (GCC 12 build).
- Both workflows currently trigger on pushes to `meys-v9` and explicitly checkout `meys-v9`. They are not configured to build the `MEYS-6.18` branch. Do not use either unchanged as the 6.18 branch build workflow.
- README and CHANGELOG report the latest MEYS V9 source audit passed, but kernel compilation failed in `kernel/power/energy_model.o` due to MTK unified-power constants/include visibility. Boot/runtime validation is explicitly not complete.

### Device tree and platform configuration

- Main SoC DTS: `arch/arm64/boot/dts/mediatek/mt6781.dts` (5,347 lines).
- Fleur overlay: `arch/arm64/boot/dts/mediatek/fleur.dts` (514 lines).
- The DTS Makefile builds appended `mediatek/mt6781` DTB and `mediatek/fleur` DTBO as configured in defconfig.
- The SoC DTS includes MT6781 clock, pinctrl, memory/LARB, GCE, MMC, PMIC, Type-C, regulator and Trusty-related binding/DTSI files. The fleur overlay includes touchscreen and fingerprint DTSI files.
- CPU topology in the source DTS: CPUs 0–5 are `arm,cortex-a55`, CPUs 6–7 are `arm,cortex-a75`; capacities are 427 and 1024 respectively. Big-cluster OPP ceiling in the DTS is 2.055 GHz.
- **CPU identity correction (user-confirmed):** the device's big cores (CPUs 6–7) are Cortex-A76, not the Cortex-A75 compatible currently present in the 4.19 DTS. The 6.18 port must model CPUs 0–5 as Cortex-A55 and CPUs 6–7 as Cortex-A76. Keep MIDR capture as a final hardware cross-check before committing the new CPU nodes.
- The SoC DTS includes `<generated/autoconf.h>`; this legacy generated-config dependency must be reviewed and removed/replaced with valid DTS bindings or build-time handling during the port.
- The SoC config uses `CONFIG_MTK_PLATFORM="mt6785"` alongside `CONFIG_MACH_MT6781=y`. ECCCI Makefile contains an explicit MT6781-to-mt6785 co-platform mapping; GPU Makefile selects the Mali Valhall r32p1 path directly for MT6781. These platform aliases need a deliberate mapping to the 6.18 driver model, not global text replacement.
- Potential power-tree selection issue: the inspected base/power Makefile selects its `spm/` directory for `CONFIG_MACH_MT6785` (and several other SoCs), but not explicitly for `CONFIG_MACH_MT6781`. Because the device config sets MT6781 while the platform string is mt6785, confirm the actual SPM object path and runtime dependency before porting.

### Hardware subsystem inventory confirmed from config/build rules

The source has explicit configuration/build integration for:
- CPU topology, OPP, CPUFreq, idle states, energy model and MTK PPM/thermal/power throttling.
- PMIC: MT6358, MT6370, RT5133, PMIC wrapper, Type-C controller.
- SSPM and SCP firmware interfaces; DRAM controller/logging, EMI-related components and frequency hopping.
- Connectivity combo: Bluetooth, Wi-Fi, GPS, FM and MediaTek connectivity framework.
- Modem: CCCI/ECCCI, MD1 support and C2K-related config.
- GPU: MediaTek Mali Valhall r32p1, GPU DVFS/GED paths.
- Display: DRM/MediaTek display, panel-specific options, AAL, round corners, backlight and command queue.
- Camera/media: image sensor, camera calibration, ISP, VDEC/JPEG and MDP/SMI/command queue.
- Audio: MT6781/MT6366 ASoC, audio DSP and Bluetooth voice path.
- Input/sensors: FocalTech touchscreen, fingerprint drivers, accelerometer, ALS/PS, gyro, magnetometer, barometer and sensor hub.
- Storage/transport: UFS MediaTek, MMC/SD, USB/OTG and inline encryption.
- Android filesystem and security integration: F2FS, EROFS, FUSE, ZRAM, KernelSU/SUSFS and Android eBPF-related source integration.

This list records source/config presence, not successful compilation or working device support on Linux 6.18.

### Submodules, external dependencies and modules

- `.gitmodules` declares `Baseband-guard` from `vc-teahouse/Baseband-guard` and `KernelSU` from `daliboss/FleuxSU.git`.
- The exact gitlink commit IDs and whether these submodules are initialized/available in the checked branch were not established by the file-level audit.
- `.gitignore` excludes `*.ko`, `Module.symvers`, `modules.builtin`, and generated build output. No reliable vendor module inventory or binary module ABI baseline can be derived from the tracked source listing alone.
- Required vendor modules, firmware blobs, module load order, partition placement, and symbols used by the running Android vendor image remain unverified. These require the device's actual boot/vendor_boot/vendor_dlkm/system_dlkm images and/or runtime module lists.
- The current repo's AnyKernel/packaging path was not confirmed during this audit. No flashable 6.18 package can be planned safely until the device's boot image layout is recorded.

### Stage 1 findings and blockers

1. **Confirmed source baseline:** vendor Linux 4.19.325, Fleux V15-derived, MT6781/fleur configuration.
2. **Build pipeline mismatch:** checked workflows still checkout `meys-v9`; a dedicated 6.18 workflow must be created or the current ones must be safely refactored after Stage 1.
3. **CPU identity corrected by user confirmation:** big cores are Cortex-A76; the legacy DTS incorrectly labels them Cortex-A75. MIDR capture remains a validation item, not an unresolved architecture choice.
4. **Legacy platform aliasing:** MT6781 plus `MTK_PLATFORM=mt6785` affects ECCCI, connectivity, include paths and power drivers.
5. **Potential SPM selection gap:** verify the actual MT6781 SPM implementation and object selection.
6. **No vendor-module ABI inventory:** .ko files are ignored and device partition/module contents have not been supplied.
7. **No verified boot layout:** boot/vendor_boot/dtbo/vendor_dlkm/system_dlkm structure and current image header/version remain unknown.
8. **Known baseline build failure:** MTK unified-power/energy-model compile failure is documented and must be preserved as a baseline issue, not mistaken for a 6.18 regression.

### Stage 1 completion status

**Partially complete.** Repository, build configuration, core DTS files, major MTK Makefiles, workflow routing, and documented baseline build status have been inspected. Full recursive source-tree inventory, submodule gitlink verification, exact module/firmware inventory, device boot partition layout, and CPU MIDR confirmation remain open. No kernel source files or device behavior were changed in Stage 1; only this audit document is updated.


## Stage 1 — expanded repository-wide audit (2026-12-20)

### Recursive source-tree coverage

The Git tree API's single recursive response is truncated at 67,241 entries, so it cannot be represented as a complete repository-wide file count. To avoid treating that truncated response as complete, the major kernel subtrees were queried independently. These subtree results were not truncated:

| Subtree | Entries | Files | Directories |
|---|---:|---:|---:|
| `drivers/` | 49,994 | 44,971 | 5,023 |
| `arch/` | 16,864 | 15,902 | 962 |
| `kernel/` | 500 | 480 | 20 |
| `fs/` | 2,066 | 1,974 | 92 |
| `include/` | 5,411 | 5,155 | 256 |

This gives complete recursive coverage of the five highest-value kernel source trees for the migration audit. It does not imply that every ancillary root-level directory, generated artifact, firmware binary, or external device partition has been inventoried. The repository is a full vendor kernel tree rather than a small device-only patch set.

### Submodule pinning

The committed tree contains two gitlinks, and both are pinned to explicit commit IDs:

- `Baseband-guard`: `a54e0dc6cf0aff4dd87fec49644a02d2eb612905`, remote `https://github.com/vc-teahouse/Baseband-guard`. The pinned public commit resolves successfully; its commit message states that its CI target was changed to Android 17 / Linux 6.18 LTS.
- `KernelSU`: `bbbe96bc45a71ae7a651ff32f4295178bc32fba4`, remote `https://gitlab.com/daliboss/FleuxSU.git`. The gitlink and remote are confirmed from the parent repository. The GitLab object itself was not independently fetched during this audit, so its availability and compatibility with the chosen ACK tag remain unverified.

Submodules are therefore pinned in Git; that is not the same as proving their code builds against the selected 6.18 tree.

### Build and packaging integration

- The two checked-in GitHub Actions workflows are MEYS V9.0 legacy workflows. Both listen for pushes to `meys-v9` and explicitly checkout `meys-v9`; neither is a valid 6.18 branch build workflow.
- The Clang workflow uses LLVM/Clang 24, performs 4.19-specific source assertions, expects the vendor `fleur_defconfig`, and builds legacy `Image.gz-dtb`. It must not be repurposed as a 6.18 build by changing only the branch name.
- The GCC workflow uses GCC 12, the same vendor defconfig, and the same legacy output target. It is also not a valid ACK/GKI build definition.
- The root `Android.mk` and `kenv.mk` are MediaTek Android tree integration. They expect Android build variables, vendor build configuration fragments, `Image.gz`, DTB/DTBO installation paths, and legacy kernel-size checking. They are not a standalone GKI build/packaging pipeline.
- The repository contains the generic ARM64 `arch/arm64/boot/install.sh`, but no verified AnyKernel3 packaging workflow or device-specific boot-image repacking implementation was established in the inspected boot directory.
- `.gitignore` excludes compiled `.ko`, `Module.symvers`, `modules.builtin`, and generated configuration/build outputs. Consequently, the Git tree cannot provide a reliable list of the modules currently loaded by the phone or their ABI/symbol dependencies.

### Device-specific facts and access boundary

The following cannot be established from the kernel Git repository alone and were not fabricated:

1. Exact partition map and boot-chain image headers for the phone (`boot`, `vendor_boot`, `dtbo`, `vendor_dlkm`, `system_dlkm`, recovery/bootloader constraints).
2. Actual loaded module list, module load order, module signing/enforcement state, and vendor KMI/symbol requirements from the installed Android image.
3. Firmware files and runtime interfaces actually present on the device for SSPM/SCP, connectivity, GPU, camera, audio, and modem.
4. Runtime CPU MIDR register values. The user has confirmed Cortex-A76 for CPUs 6–7; the source DTS's Cortex-A75 compatible is recorded as a legacy error. MIDR is retained as a hardware cross-check, not as a reason to continue modeling A75.
5. On-device boot logs, ramoops/pstore state, and the precise boot image that is currently installed.

These are not tasks that can safely be completed by editing source files or inferring from the SoC name. They require read-only evidence from the target phone or its exact factory/vendor images.

### Stage 1 final status

**Repository-side audit: complete to the maximum verifiable scope.** The five principal kernel source subtrees were independently enumerated without truncation; branch workflows and Android integration were inspected; both submodule gitlinks were identified and pinned; device-tree, configuration, platform alias, and known baseline build issues are recorded. The one-call whole-repository recursive tree response is explicitly marked truncated and is not misrepresented as a full-file count.

**Device-evidence handoff: pending.** Boot/partition layout, live modules, firmware inventory, and runtime MIDR/log evidence cannot be retrieved from GitHub. No 6.18 kernel source migration has been started, no old vendor driver has been marked ported, and no bootable image or flashable ZIP is claimed.

### Preservation and next-stage entry criteria

- Preserve the current `MEYS-6.18` branch and its 4.19.325 Fleux V15-derived baseline unchanged as the source-of-truth reference.
- Preserve the existing `fleur_defconfig`, MT6781 DTS/DTBO, MTK vendor drivers, build scripts, and both pinned submodules as migration inputs; do not copy the vendor defconfig wholesale into GKI.
- Create a dedicated ACK build workflow from the selected official ACK tag and its matching Kleaf/build configuration. Do not trigger the MEYS V9.0 workflows for this branch.
- Before any boot packaging or hardware-port completion claims, obtain the target device's partition/module/firmware evidence.
