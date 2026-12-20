# MEYS 6.18 — Stage 1: ARM64, Boot and Device Tree Audit

Date: 2026-12-20  
Working branch: `MEYS-6.18`  
Source baseline: Fleux V15-derived vendor Linux 4.19.325  
Target priority: official Android Common Kernel `android17-6.18-2026-12_r1`; 6.12 is a documented fallback only when a specific subsystem cannot be ported cleanly to 6.18.

## Scope and evidence

This pass inspects the existing ARM64 architecture and boot integration, the MT6781 SoC DTS, the fleur device overlay, and the associated Kbuild files. It is an inventory and compatibility audit, not a source port. No kernel source file or DTS has been changed in this pass.

Files inspected directly from `MEYS-6.18`:

| File | Current blob | Lines | Initial disposition |
|---|---|---:|---|
| `arch/arm64/boot/dts/mediatek/mt6781.dts` | `43c4d99b726958c7aae1c6ca19fdc163cf1032a7` | 5,347 | Full semantic decomposition required; do not copy wholesale |
| `arch/arm64/boot/dts/mediatek/fleur.dts` | `3e50c99cc20f5e75b0aa26ff6e66a515ed47bfb5` | 514 | Device overlay; split into standard bindings and vendor-only nodes |
| `arch/arm64/boot/dts/mediatek/Makefile` | `4727fa1064fbfb80b622859abd350129814e0a07` | 13 | Replace legacy appended-image selection with target-tree DTB/DTBO rules |
| `arch/arm64/boot/Makefile` | `c8e3c627743dfb35ae4375a64796b34189943d86` | 68 | Upstream ARM64 image targets differ from vendor appended image workflow |
| `arch/arm64/Makefile` | `38955474b1768c9848d9ac362352c96c7e235678` | 215 | Use target ACK Kbuild; do not transplant |
| `arch/arm64/Kconfig` | `15a209d8929a28d17cd569f65021c86f45fdd0a2` | 1,629 | Use target ACK Kconfig as authoritative |
| `arch/arm64/kernel/Makefile` | `1910098eb9f8194e7edeb2e30bdc9ad24ca4165c` | 75 | Use target ACK architecture object list; vendor deltas must be justified |
| `arch/arm64/configs/fleur_defconfig` | inspected | 566 | Preserve as reference only; derive a fresh GKI/device config |

## Findings

### A. ARM64 build and image generation

1. The current source is a vendor 4.19 build. Its ARM64 boot Makefiles expose `Image.gz-dtb`, appended DTB and DTBO options, and vendor-specific Kbuild selection.
2. The current DTS Makefile consumes `CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE_NAMES` and `CONFIG_BUILD_ARM64_DTB_OVERLAY_IMAGE_NAMES`. These are not sufficient evidence that the same build flow exists or is appropriate in the selected ACK/Kleaf tree.
3. The current ARM64 Kconfig contains vendor appended-image options. The 6.18 branch must use the exact ACK tree's supported image and DTB targets, with the device's bootloader requirements verified separately.
4. The current `fleur_defconfig` is a vendor configuration and must not be copied wholesale into GKI. Its useful device facts and required driver selections will be mapped individually after the 6.18 tree is imported.
5. The existing MEYS V9.0 GitHub Actions workflows remain unsuitable for this port: they select the legacy vendor defconfig and `Image.gz-dtb` build flow. A dedicated Kleaf/ACK workflow is required.

**Disposition:** retain the old Kbuild files only as reference evidence. Do not copy the 4.19 ARM64 Kconfig, Makefiles, or vendor image targets into ACK 6.18.

### B. SoC and board DTS structure

The 5,347-line `mt6781.dts` is a monolithic vendor SoC tree. It contains CPU/OPP/idle data, PSCI, memory and reserved-memory declarations, clocks, pinctrl, PMIC, USB, storage, display, GPU, camera/media, audio, modem, SCP/SSPM and numerous private MediaTek compatibles.

The 514-line `fleur.dts` overlay adds board-specific components including touchscreen and fingerprint includes, USB-C/charger and battery configuration, panel selection, camera and audio customization, and other board nodes.

The migration must split this large tree into maintainable pieces where the 6.18 binding and upstream conventions support that split. It must not be mechanically renamed or copied into the ACK tree.

### C. CPU topology and CPU node audit

Observed in the old SoC DTS:

- CPUs 0–5 are labelled `arm,cortex-a55`.
- CPUs 6–7 are labelled `arm,cortex-a75`, but the device owner has confirmed the actual big cores are Cortex-A76. The new device tree must use the verified Cortex-A76 identity; the A75 strings are a known source-tree defect.
- Little-cluster capacity is recorded as 427; big-cluster capacity is 1024.
- The old big-cluster OPP table tops out at 2.055 GHz. This is a source description, not proof of the phone's currently available runtime OPPs.
- The source uses PSCI for CPU bring-up and a MediaTek-specific idle-state scheme.
- The CPU node unit-address strings and their `reg` values appear inconsistent in several nodes (for example `cpu@001` with `reg = <0x0100>`, and `cpu@100` with `reg = <0x0400>`). These must be checked against MPIDR affinity values and corrected when constructing the new CPU map; do not preserve node names blindly.

**Disposition:** reconstruct the CPU nodes and `cpu-map` from confirmed MPIDR affinity, A55/A76 identity, cluster topology and supported PSCI/idle bindings. Keep the existing capacity and OPP values as provisional evidence only; validate against the target device and power tables before adoption.

### D. Device Tree preprocessing and configuration coupling

The SoC DTS includes `<generated/autoconf.h>` and contains multiple `#if CONFIG_...` / `#ifdef CONFIG_...` branches for memory carveouts, battery properties, secure video, IOMMU, backlight, camera security, Trusty and FPGA options.

This is a vendor-specific coupling between kernel Kconfig and DT source. The 6.18 migration must remove this implicit generated-header dependency and express hardware description through stable DTS properties, separate board/SoC DTS fragments, or explicit build-time overlay selection where justified. A kernel config option must not silently mutate the hardware description unless the target build system deliberately supports and validates that mechanism.

**Disposition:** inventory every conditional branch and its runtime effect before replacing it. In particular, do not choose SSPM/SCP carveout sizes or secure-memory layouts by guesswork.

### E. Memory and reserved memory

The current base DTS has a fixed `memory` node at physical address `0x40000000` with size `0x3e605000`, plus several reserved regions for SSPM, ION, ADSP, connectivity, Wi-Fi, SCP and SSMR.

The declared memory size does not match the device's marketed/observed 8 GB RAM capacity at face value. This may be a partial region, vendor bootloader rewrite, or legacy source convention; it must not be treated as the complete physical RAM map without checking the live flattened device tree and bootloader memory reservations.

**Disposition:** obtain the live FDT or equivalent boot-time memory map, reserved-memory ranges, firmware carveouts and CMA constraints. Reconstruct the 6.18 memory and reserved-memory nodes from measured/authoritative values.

### F. Non-standard MediaTek bindings

The old DTS uses many vendor-only compatible strings, including private low-power/CPU-PM, SCP/SSPM, EMI/DRAM, modem/CCCI, display, GPU, camera, audio, IOMMU and storage interfaces. A compatible string being present in a 4.19 DTS does not mean a matching driver or binding exists in upstream Linux 6.18 or ACK.

No claim is made here that MT6781 is already supported by upstream 6.18. A focused search did not identify a public upstream MT6781 SoC DTS in the sources checked. This must be confirmed against the exact pinned ACK source and the current MediaTek upstream tree before deciding whether each block can use an existing generic driver, needs a new binding/driver, or must remain a vendor-specific port.

### G. Board overlay

The fleur overlay includes legacy panel identifiers and vendor charger/USB-PD, battery, touch, fingerprint, camera and audio nodes. These must be mapped individually to:
- existing upstream bindings and drivers;
- a new documented binding plus driver, if the hardware is not represented upstream;
- vendor userspace/firmware interfaces that must be retained for compatibility; or
- obsolete nodes that can be removed only after evidence shows they are unused.

The panel and touch configuration must be preserved functionally; replacing them with generic placeholders is not an acceptable port.

## File-by-file work queue

| File / group | Action for 6.18 | Current status |
|---|---|---|
| `arch/arm64/Makefile` | Use ACK copy; compare only required device build hooks | `AUDITED` |
| `arch/arm64/Kconfig` | Use ACK copy; map required architecture options | `AUDITED` |
| `arch/arm64/kernel/Makefile` | Use ACK copy; port only proven device-specific objects | `AUDITED` |
| `arch/arm64/boot/Makefile` | Use ACK image rules; no legacy Image.gz-dtb assumption | `AUDITED` |
| `arch/arm64/boot/dts/mediatek/Makefile` | Add device DTB/DTBO targets using target-tree conventions | `AUDITED` |
| `mt6781.dts` | Decompose, validate bindings, rebuild SoC tree | `BLOCKED` pending ACK source comparison and hardware evidence |
| `fleur.dts` | Rebuild board overlay against upstream/ACK bindings | `BLOCKED` pending target binding and panel/touch evidence |
| CPU nodes / `cpu-map` | Correct A76 identity and MPIDR/unit-address mapping | `REWORK REQUIRED` |
| `memory` / `reserved-memory` | Reconstruct from live memory map and firmware carveouts | `BLOCKED` pending device evidence |
| DTS Kconfig preprocessor branches | Replace config-coupled hardware description | `REWORK REQUIRED` |

## Required device evidence for this stage

Read-only capture from the target phone is required before committing memory/firmware/boot-critical DTS values:

1. Live flattened device tree (`/sys/firmware/fdt`, if exposed) or `/proc/device-tree` export, especially `/memory`, `reserved-memory`, `cpus`, PSCI and firmware nodes.
2. CPU MIDR for CPUs 6 and 7, and MPIDR affinity values for all eight CPUs if exposed.
3. Current boot image header and partition map for `boot`, `vendor_boot`, `dtbo`, `vendor_dlkm` and `system_dlkm`.
4. Current kernel command line and bootconfig.
5. Existing DTBO list and active panel/touch identifiers.

Do not flash an experimental image to obtain these values; collect them from the running system.

## References

- AOSP Android Common Kernel branches and compatibility matrix: https://source.android.com/docs/core/architecture/kernel/android-common
- AOSP Kleaf build documentation: https://android.googlesource.com/kernel/build/+/refs/heads/master/kleaf/docs/impl.md
- Linux ARM64 boot protocol: https://docs.kernel.org/arch/arm64/booting.html
- Linux Device Tree documentation and bindings: https://docs.kernel.org/devicetree/
- MediaTek upstream maintainership and subsystem scope: https://linux.googlesource.com/linux/kernel/git/torvalds/linux/+/master/MAINTAINERS
- Fleur/MT6781 public device development references: https://github.com/mt6781-devs and https://github.com/xiaomi-mt6781-fleur-dev/android_kernel_mt6781

## Stage 1 result

**ARM64/boot/DTS inventory pass: completed for the files listed above.** No source code was ported and no bootability claim is made. The next technical action is to import or inspect the exact pinned ACK 6.18 tree and compare its ARM64 Kbuild, DT Makefiles, binding schemas and MediaTek drivers against this inventory. Only after that comparison should the first device-tree source files be created or changed.


## Second-pass validation (2026-12-20)

### Architecture and Kbuild disposition

The inspected 4.19 files are not suitable as a wholesale source for 6.18. The port plan is:

- Replace `arch/arm64/Makefile`, `arch/arm64/Kconfig`, `arch/arm64/kernel/Makefile`, and `arch/arm64/boot/Makefile` with the exact pinned ACK 6.18 versions. Reapply only device-specific changes proven necessary by the new build and boot chain.
- Do not carry the MEYS compiler-profile block embedded in the old `arch/arm64/Makefile` as architecture code. Keep any supported compiler selection centralized in the top-level build configuration and validate it against Kleaf/toolchain constraints.
- Replace the old Mediatek DT Makefile logic only after the new DTB/DTBO build targets are defined. The current Mediatek Makefile is coupled to legacy `CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE*` and `CONFIG_BUILD_ARM64_DTB_OVERLAY_IMAGE*` options; the old defconfig selects `Image.gz-dtb` and appended DTB/DTBO names. This cannot simply be copied into a Kleaf 6.18 target.
- Keep the MT6781 and fleur hardware description as a separate device-porting task, not as an architecture-core backport. The public Android-mainline MediaTek DTS inventory currently surfaced by the official tree does not list MT6781; therefore no upstream MT6781 DTS has been identified in this audit. This is not proof that no downstream or vendor source exists.

### Confirmed DTS defects / unresolved correctness issues

1. `mt6781.dts` includes `<generated/autoconf.h>` directly. This is a legacy config-coupling point and must be reconciled with the pinned 6.18 DTS preprocessing/build rules; do not retain it without proving that the new build intentionally supports it.
2. CPU nodes 6 and 7 are declared as `arm,cortex-a75`, while the device's confirmed CPU topology is six Cortex-A55 plus two Cortex-A76. The compatible strings are therefore inconsistent with the hardware identity and must be corrected to Cortex-A76 in the device DTS port. The CPU node unit-addresses also do not match their `reg` values: for example `cpu@001` has `reg = <0x0100>`, and `cpu@100` has `reg = <0x0400>`. Resolve the unit-addresses and MPIDR affinity mapping against the live flattened device tree before changing the identifiers or values.
3. The static `memory` node declares only `reg = <0 0x40000000 0 0x3e605000>`, ending at `0x7e605000`. This does not describe the reported 8-GiB device memory by itself. It may be a partial/bootloader-adjusted map or may rely on additional runtime memory nodes; inspect the live FDT and reserved-memory map before porting it.
4. The SoC DTS contains many MediaTek-private compatibles, vendor power/idle states, firmware carveouts and driver-specific properties. These must be mapped individually to 6.18 drivers and YAML bindings; deleting unknown nodes or translating them mechanically would risk losing modem, SSPM/SCP, DRAM, display, GPU, camera, audio, storage and connectivity functionality.
5. The fleur overlay contains legacy framebuffer/ATAG-style display properties and vendor touchscreen/fingerprint includes. Preserve their behavior until the receiving 6.18 display/input drivers and bootloader contract are identified; do not treat these properties as generic upstream bindings.

### Gate result

**Stage 1 is NOT APPROVED yet.** The source-side architecture/Kbuild disposition is now clear, but the device-tree correctness gate remains open. Required evidence before approval:

- Live CPU compatible/reg and CPU-map values from `/proc/device-tree` (or `/sys/firmware/fdt`), plus per-CPU topology and MIDR evidence.
- All live memory nodes and the full `reserved-memory` map, not only the source DTS fragment.
- Current boot partition/boot-header layout and the actual DTB/DTBO selected by the bootloader.
- Confirmation of the Android release and vendor module/KMI arrangement for the intended 6.18 target.

No kernel source file or DTS was modified in this second pass. This is deliberate: the CPU affinity and memory map must not be rewritten from inference. The next safe action is to reconcile the live FDT and boot layout, then prepare a clean 6.18 device-DT/Kleaf integration. The 6.12 fallback remains a subsystem-specific exception, not a second mixed base.

### References

- Official ACK 6.18 pinned release tag: https://android.googlesource.com/kernel/common/+/refs/tags/android17-6.18-2026-12_r1
- Official AOSP kernel build guidance (Kleaf and modern build workflow): https://source.android.com/docs/setup/build/building-kernels
- Official Kleaf implementation guidance: https://android.googlesource.com/kernel/build/+/refs/heads/master/kleaf/docs/impl.md
- Official Android-mainline MediaTek DTS inventory: https://android.googlesource.com/kernel/common/+/android-mainline/arch/arm64/boot/dts/mediatek/
