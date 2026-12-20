# MEYS 6.18 — Stage 1: ARM64, Boot and Device Tree Audit

Date: 2026-12-20  
Working branch: `MEYS-6.18`  
Source baseline: Fleux V15-derived vendor Linux 4.19.325  
Target priority: official Android Common Kernel `android17-6.18-2026-12_r3`; 6.12 is a documented fallback only when a specific subsystem cannot be ported cleanly to 6.18.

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

- Official ACK 6.18 pinned release tag: https://android.googlesource.com/kernel/common/+/refs/tags/android17-6.18-2026-12_r3
- Official AOSP kernel build guidance (Kleaf and modern build workflow): https://source.android.com/docs/setup/build/building-kernels
- Official Kleaf implementation guidance: https://android.googlesource.com/kernel/build/+/refs/heads/master/kleaf/docs/impl.md
- Official Android-mainline MediaTek DTS inventory: https://android.googlesource.com/kernel/common/+/android-mainline/arch/arm64/boot/dts/mediatek/


## Third-pass: exact ACK 6.18 comparison (2026-12-20)

### Pinned target correction

The project target is Android 17 and later. The correct baseline should be the newest published release tag at the time of this pass, not the earlier r1 tag recorded above:

- Tag: `android17-6.18-2026-12_r3`
- Annotated tag object: `1ac894c7a48da71752dfdb26c0a9bc25a1d8fd5a`
- Commit: `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`
- Official source: https://android.googlesource.com/kernel/common/+/refs/tags/android17-6.18-2026-12_r3
- Official release build information: https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds

Use this exact immutable tag for all subsequent comparisons. Do not mix r1/r2/r3 source files.

### Directly verified ACK architecture files

The following files were opened in the exact r3 Gitiles tree:

| ACK 6.18 path | Blob SHA | Result |
|---|---|---|
| `arch/arm64/Makefile` | `e6a49fa37340156936dde0045219e58716f338f8` | ACK architecture build logic differs materially from the 4.19 vendor file |
| `arch/arm64/boot/Makefile` | `b5a08333bc57b5d25f768103573f09a5af73514e` | ACK builds Image/compressed Image and optional FIT; no legacy Image.gz-dtb target |
| `arch/arm64/boot/dts/mediatek/` | tree `d3041b31d3320bcf24f96eceac26372b501bc63b` | MT6781 and fleur DTS are absent from this directory |
| `arch/arm64/boot/dts/` | tree `f141349f821a33e1185b2e14346efb04b11f932e` | MediaTek DTS subtree is part of ACK, but does not contain MT6781 |

ACK `arch/arm64/Makefile` defines `BOOT_TARGETS := Image vmlinuz.efi image.fit`, chooses `Image.gz` unless EFI zboot is enabled, and routes FIT generation through the boot Makefile. The vendor 4.19 Makefile instead adds MTK platform/project exports, legacy appended-DTB config handling, and explicit `Image-dtb` / `Image.gz-dtb` targets. These vendor mechanisms must not be copied into ACK 6.18.

ACK `arch/arm64/boot/Makefile` has explicit targets for Image, Image.bz2, Image.gz, Image.lz4, Image.lzma, Image.lzo, Image.zst, Image.xz and image.fit. The device packaging workflow must consume the correct kernel Image and separately built DTB/DTBO outputs according to the actual boot-chain layout; it must not assume a vendor-combined Image.gz-dtb.

### Critical MT6781 support gap

The exact r3 ACK MediaTek DTS directory contains MT6755, MT6779, MT6795/6797, MT818x, MT819x and other platforms, but no `mt6781.dts`, `mt6781.dtsi`, or fleur board DTS. This is now a confirmed gap in this pinned ACK tree, not merely an unverified search result.

Therefore:
- Do not add the old 5,347-line vendor `mt6781.dts` unchanged.
- Do not assume MT6779 or MT6797 DTS is binary- or register-compatible with MT6781.
- Reuse only individually verified generic MediaTek infrastructure, binding schemas and drivers whose register layout, clocks, resets, interrupts, power domains and firmware interfaces match MT6781.
- Build a new MT6781 SoC description and fleur board description in the target tree, with a binding-by-binding review and DT schema validation.
- Vendor-only SSPM/SCP, modem, EMI/DRAM, GPU, camera, audio and power blocks remain separate porting work; the existence of a compatible node in the 4.19 tree is not evidence of a 6.18 driver.

### Stage 1 implementation decisions

1. The ACK r3 copies of architecture Kconfig/Makefiles are authoritative. Treat the current 4.19 ARM64 architecture files as reference-only; do not merge vendor architecture build logic into them.
2. The new build entry point must be a dedicated ACK/Kleaf target based on the official r3 source. The existing MEYS V9.0 legacy workflows are not suitable.
3. The first target-tree DT work is a new MT6781 DTS design, not a blind copy. Its dependencies include CPU topology/MPIDR, PSCI, GIC, timer, interrupt-controller, clocks, pinctrl, interconnect, regulators, PMIC, storage and reserved-memory.
4. The board-specific fleur overlay must be layered on the new SoC DTS only after each binding and external firmware dependency is mapped.
5. The A76 correction is accepted as a device-owner hardware fact, but the CPU node `reg` values and `cpu-map` remain unapproved until MPIDR evidence is supplied.
6. Memory and reserved-memory values remain unapproved until the live FDT and bootloader carveouts are captured.

### Current gate

**Stage 1 is not yet approved.** The source-side ACK comparison now confirms the architecture build-flow differences and the absence of MT6781 DTS in ACK r3. The remaining blockers are the device-specific CPU/MPIDR and memory/reserved-memory evidence, plus the first clean target-tree DTS skeleton and schema validation. No experimental boot image should be flashed before those are resolved.


## Fourth pass: provisional CPU topology source fragment (2026-12-20)

A first source-side artifact has now been added:

- `arch/arm64/boot/dts/mediatek/mt6781-cpus-ack.dtsi`
- Commit: `e5da634fed2ceecce6218074dab68fb8d382c4a5`

The fragment:
- Corrects CPUs 6 and 7 from the old vendor `arm,cortex-a75` string to `arm,cortex-a76`.
- Keeps CPUs 0–5 as Cortex-A55.
- Rewrites the CPU node unit-addresses so they match the existing `reg` cells (`0x0` through `0x700`).
- Expresses the six-plus-two cluster topology using the CPU map.
- Retains PSCI as the enable method.
- Deliberately omits vendor idle states, OPP tables, dynamic power coefficients, capacity values and thermal links until their 6.18 bindings and hardware data are validated.

**Integration status: provisional / not included by a board DTS.** The existing vendor `reg` cells are carried forward as a hypothesis, not certified MPIDR values. This fragment must not be used to build or flash a boot image until CPU affinity is verified. It is a clean source artifact to continue the port, not a claim that CPU bring-up is solved.

### Remaining Stage 1 gates

The following cannot be truthfully derived from public specifications or the old DTS alone:
- Actual MPIDR affinity values observed by the running firmware.
- Complete DRAM bank map and bootloader-reserved ranges.
- SSPM/SCP/ADSP/modem/secure-world carveouts and CMA constraints.
- Actual boot partition/header arrangement and DTBO selection.

These are hardware/bootloader facts, not values that can safely be invented. Until a trustworthy dump or exact vendor boot artifacts are available, the new SoC DTS must leave those sections uncommitted rather than guessing.

### Stage 1 status after fourth pass

- ACK 6.18 r3 baseline pinned: **done**.
- ARM64 architecture/build-flow comparison: **done**.
- Confirmed lack of MT6781 DTS in ACK r3: **done**.
- Provisional CPU topology fragment: **added, not MPIDR-verified**.
- Memory/reserved-memory reconstruction: **blocked by unavailable device evidence**.
- Board DTS, binding validation and boot-chain integration: **not yet done**.

**Stage 1 remains open and is not approved.** No build-ready or flashable kernel is claimed.


### Automated CPU-fragment checks added

The branch now also contains:
- `scripts/validate-mt6781-cpu-dtsi.py`: checks all eight CPU nodes, A55/A76 split, unique `reg`, unit-address consistency, PSCI declaration and 6+2 cpu-map.
- `.github/workflows/meys-6.18-stage1-dt-check.yml`: runs the static check and compiles the provisional include with `dtc` on GitHub Actions.

The workflow has been committed but its Actions execution has not yet been observed in this session. Even a passing result validates DTS syntax and internal consistency only; it cannot validate live MPIDR affinity, bootloader memory reservations, firmware carveouts or bootability.


### CI first-run diagnosis

The first Actions attempt (`50577462539`) failed before job steps began because repository policy requires every action to be pinned to a full commit SHA. The workflow was corrected to pin `actions/checkout` to `11bd71901bbe5b1630ceea73d27597364c9af683` (v4.2.2). A successful rerun has not been observed; therefore the DTS static check and `dtc` compile remain pending CI confirmation.


## Formal substage review and handoff (2026-12-20)

The user requested approval of the Stage 1 substages so work can proceed to Stage 2. Approval is scoped carefully:

| Stage 1 substage | Decision | Scope |
|---|---|---|
| 1. Source inventory and baseline identification | APPROVED | Existing 4.19.325/Fleux-derived tree and relevant architecture/DT files inventoried. |
| 2. Immutable Android 17 ACK 6.18 baseline selection | APPROVED | Use tag `android17-6.18-2026-12_r3`, commit `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`. |
| 3. ARM64 Kbuild/Kconfig comparison | APPROVED | Legacy vendor build logic identified as non-portable; ACK architecture files are authoritative. |
| 4. Legacy Image.gz-dtb / DTB build-flow audit | APPROVED | New pipeline must use ACK/Kleaf and the correct separated kernel/DTB/DTBO artifacts. |
| 5. MT6781 support-gap identification | APPROVED | No MT6781/fleur DTS exists in the pinned ACK r3 MediaTek DTS subtree; new platform DTS work is required. |
| 6. Provisional 6+2 CPU topology fragment | APPROVED WITH LIMITATION | Static source shape is present: 6x A55, 2x A76, PSCI and cpu-map. This does not certify MPIDR affinity. |
| 7. CPU MPIDR mapping and live CPU bring-up | DEFERRED | Must be resolved during device-specific platform integration; no guessed affinity accepted. |
| 8. DRAM and reserved-memory reconstruction | DEFERRED | Requires trustworthy bootloader/live FDT or vendor boot artifacts; not inferred from installed RAM size. |
| 9. Board DTS, dt-schema and boot-chain validation | DEFERRED | Requires SoC/board bindings and the actual boot partition/DTBO arrangement. |
| 10. Actions execution of the new static DTS workflow | PENDING | First attempt failed before job steps due to unpinned action policy; checkout is now SHA-pinned, but a successful run is not yet verified. |

### Stage 1 approval decision

**APPROVED FOR HANDOFF TO STAGE 2 — source-baseline preparation only.**

This approval closes the architecture/source audit substage and authorizes importing/preparing the clean ACK base. It does NOT certify a complete MT6781 Device Tree, successful device boot, working vendor hardware, or a flashable kernel. Deferred device-specific items remain mandatory acceptance criteria before any boot image or kernel release.

### Stage 2 definition

Stage 2 is the clean base-tree import and build-system preparation:

1. Import the complete pinned ACK source tree from `android17-6.18-2026-12_r3` (not r1/r2 and not a loose mixture of upstream Linux files).
2. Preserve the existing Fleux/MEYS 4.19 source as an immutable reference; do not overwrite or delete it.
3. Establish the matching Kleaf/Bazel build definitions and pinned build environment from the same ACK release manifest.
4. Record source commit, tag object, toolchain/manifest revisions and checksums.
5. Produce a clean baseline GKI build without MT6781 vendor patches first; record all outputs and failures.
6. Only after the clean baseline is reproducible, begin adding the MT6781 platform and driver port in later stages.

Stage 2 acceptance:
- Complete ACK tree present at a clearly isolated path or clean base branch.
- Original 4.19 source preserved and independently addressable.
- Build tools and manifest revisions pinned.
- Baseline build attempted and results recorded; no claim of success without a completed Actions run and verified artifacts.

The prior draft plan mentioned r2; this handoff supersedes it and pins r3 consistently.


## Third-pass remediation review (2026-12-20)

### Corrections completed in source

1. Corrected the stale r1 reference in the opening baseline declaration. The project baseline is r3 only: `android17-6.18-2026-12_r3`, commit `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`.
2. The provisional CPU fragment now uses consistent CPU node unit-addresses matching the literal `reg` cells. The old vendor DTS used inconsistent labels such as `cpu@001` with `reg = <0x0100>`; the new fragment corrects the textual mismatch.
3. Strengthened `scripts/validate-mt6781-cpu-dtsi.py` to check `#address-cells = <1>` and `#size-cells = <0>` in addition to the 8 CPU nodes, 6+2 compatible split, unique reg values, unit-address consistency, PSCI declaration and cpu-map membership.
4. Added `scripts/capture-mt6781-stage1-evidence.sh`, a read-only Android shell collector for live CPU topology/MIDR properties, live FDT CPU `reg` values, memory and reserved-memory nodes, bootconfig/cmdline, and boot-related partition names. It does not modify the device.
5. The Stage 1 GitHub Actions workflow now has a SHA-pinned checkout action. A new run was observed after the validator correction: run ID `50577715124`. At report time, the job had started and checkout was in progress; the validator and dtc steps had not yet run. Therefore no CI pass is claimed.

### Technical disposition of formerly unapproved items

| Item | Updated result | Why |
|---|---|---|
| CPU node names vs reg formatting | SOURCE-CORRECTED | New fragment has matching hexadecimal unit-address and reg values. |
| CPU node count and 6+2 core-type split | STATICALLY SPECIFIED | 6x A55 and 2x A76 are consistent with the device's published specifications. |
| cpu-map cluster membership | STATICALLY SPECIFIED | The fragment maps cpu0..cpu5 to cluster0 and cpu6..cpu7 to cluster1. |
| CPU MPIDR affinity values | NOT HARDWARE-APPROVED | ARM64 requires each reg to encode the CPU's actual MPIDR affinity. Matching the node name to reg is not proof. One-cell reg is valid only when the relevant upper MPIDR affinity bits are zero. |
| DRAM and reserved-memory layout | NOT HARDWARE-APPROVED | The source's fixed memory node and carveout sizes are not authoritative proof of the live memory map. The Device Tree Specification requires the OS to exclude reserved regions; incorrect ranges can corrupt memory ownership. |
| Boot chain and partition placement | NOT HARDWARE-APPROVED | Source Makefiles do not reveal the active boot/vendor_boot/dtbo layout, header version, signing or bootloader constraints on the user's installed device. |
| DTS schema validation | PENDING | dtc syntax compilation is not equivalent to dt-schema validation against ACK 6.18 schemas. |
| End-to-end boot validation | PENDING | Requires a complete device image and controlled test on the actual device; no such result exists. |

### Why these items cannot be honestly marked approved yet

The ARM CPU binding requires `reg` to match MPIDR_EL1 affinity bits; for a one-cell /cpus address format, the low 24 MPIDR bits are encoded and upper affinity bits must be zero. The public device specification confirms the A76/A55 core types but does not publish per-core MPIDR values. See the ARM CPU binding: https://github.com/torvalds/linux/blob/master/Documentation/devicetree/bindings/arm/cpus.yaml

The Device Tree Specification defines `/reserved-memory` as memory excluded from normal OS use. The vendor DTS carveout declarations cannot be approved without confirming the live ranges and firmware ownership: https://github.com/devicetree-org/devicetree-specification/blob/main/source/chapter3-devicenodes.rst

### Read-only evidence collection

Run `scripts/capture-mt6781-stage1-evidence.sh` from the phone's Android shell. Review and redact identifying values before sharing the output. This supplies the missing runtime evidence; it does not flash or change anything.

### Revised Stage 1 gate

**Source-audit substage: APPROVED. Device-specific boot/DTS acceptance: OPEN.**

The project may prepare the clean ACK base in Stage 2, but the CPU fragment must remain provisional and must not be included in a bootable fleur DTS until MPIDR, memory map, reserved-memory and boot-chain evidence have been reviewed. No flashable build is authorized by this report.


### CI follow-up after the third-pass review

The SHA-pinned checkout and package-install steps completed successfully in run `50577715124`. The Python validator then failed with a SyntaxError caused by a literal escaped newline accidentally inserted into its final print statement. This was a real test failure and is not being hidden or counted as a pass.

The validator output line has been corrected in commit `0dc1764f8f87b8d3a065d8a64f7edb23d10fc0af`. The workflow also now checks the read-only evidence collector with `sh -n`. A new push run was queued: `50577774066`. Its validator and dtc results remain pending until the run completes.


---

## Final consolidated Stage 1 approval register (2026-12-20)

This register supersedes earlier interim status statements in this report, including the pending CI notes for runs `50577715124` and `50577774066`. The latest authoritative CPU static-check run is `50577795361`, on commit `48e63f2e2c0503fc7ca938ac87fa940d4dcfb0cb`; its job completed with conclusion `success`.

### Approval tags

| ID | Substage / acceptance item | Final tag | Evidence and boundary |
|---|---|---|---|
| S1-01 | Inventory of the Fleux/MEYS 4.19.325 ARM64, boot and DTS source files listed in this report | **[APPROVED]** | Files and legacy integration points were inspected and inventoried. This is an audit, not a port. |
| S1-02 | Pin Android 17 ACK 6.18 release baseline | **[APPROVED]** | Exact tag `android17-6.18-2026-12_r3`, commit `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`. |
| S1-03 | Compare ARM64 Makefile, Kconfig, boot Makefile and architecture build integration | **[APPROVED]** | Exact ACK r3 files were compared; ACK build logic is authoritative, old vendor logic is reference-only. |
| S1-04 | Audit legacy `Image.gz-dtb` and appended-DTB/DTBO assumptions | **[APPROVED]** | Legacy vendor target is not accepted as the ACK/Kleaf build contract. |
| S1-05 | Verify MT6781/fleur DTS absence from pinned ACK r3 MediaTek DTS subtree | **[APPROVED]** | Exact pinned subtree inspection confirms a device-DTS support gap. |
| S1-06 | Record device CPU type split: six A55 and two A76 | **[APPROVED]** | Accepted as the device hardware topology; this does not verify MPIDR values. |
| S1-07 | Add provisional CPU DTS fragment with 8 nodes, A55/A76 compatibles, PSCI and 6+2 cpu-map | **[APPROVED WITH LIMITATION]** | Source artifact exists and is not included by a board DTS. Its `reg` values remain hypotheses copied from the old DTS. |
| S1-08 | Static CPU DTS consistency validator | **[APPROVED]** | Python validator passed in Actions run `50577795361`; checks internal structure, not live hardware affinity. |
| S1-09 | Evidence collector shell syntax | **[APPROVED]** | `sh -n` passed in Actions run `50577795361`. Runtime collection on the phone has not yet been performed/reviewed. |
| S1-10 | Provisional DTS syntax compilation with `dtc` | **[APPROVED]** | DTS include compiled successfully in Actions run `50577795361`; this is syntax validation only. |
| S1-11 | Actual CPU MPIDR affinity and one-cell address validity | **[BLOCKED — DEVICE EVIDENCE REQUIRED]** | Must match live MPIDR affinity; node-name/reg agreement alone is insufficient. |
| S1-12 | CPU bring-up and PSCI operation on the actual device | **[NOT TESTED]** | Requires a complete integrated device tree and controlled boot test. |
| S1-13 | Complete DRAM bank map and memory node reconstruction | **[BLOCKED — DEVICE EVIDENCE REQUIRED]** | Existing source memory node is not sufficient proof of the complete live map. |
| S1-14 | SSPM/SCP/ADSP/modem/secure-world reserved-memory and CMA ranges | **[BLOCKED — DEVICE EVIDENCE REQUIRED]** | Firmware ownership and exact carveouts must be established from live FDT/vendor evidence. |
| S1-15 | Full MT6781 SoC DTS reconstruction | **[NOT COMPLETED]** | Only the provisional CPU fragment exists; clocks, GIC, timers, pinctrl, interconnect, regulators, PMIC and other hardware blocks remain to be ported and reviewed. |
| S1-16 | Fleur board DTS and panel/touch/fingerprint/peripheral integration | **[NOT COMPLETED]** | The board overlay has not been ported into ACK r3. |
| S1-17 | ACK 6.18 dt-schema / `dt_binding_check` / `dtbs_check` validation | **[NOT RUN]** | The standalone `dtc` check is not a substitute for schema validation. Linux documentation requires the schema checks for binding conformance. |
| S1-18 | Boot/vendor_boot/DTBO partition mapping and boot header verification | **[BLOCKED — DEVICE EVIDENCE REQUIRED]** | Installed device boot layout and bootloader contract have not been captured. |
| S1-19 | Vendor firmware, modules, KMI and hardware-driver compatibility | **[NOT COMPLETED]** | This requires a separate inventory and subsystem port; Stage 1 has not validated it. |
| S1-20 | End-to-end boot, runtime peripheral validation and flashable image | **[NOT TESTED]** | No complete device image or successful device boot exists from this Stage 1 work. |

### Final decision

**[APPROVED FOR STAGE 2 — CLEAN ACK BASE PREPARATION ONLY]**

The source inventory, pinned ACK baseline, ARM64/legacy-build audit, MT6781 support-gap finding, provisional CPU fragment's static structure, and the three checks in Actions run `50577795361` are approved within the boundaries above.

**Stage 1 is not approved as a complete MT6781 device port.** The device-specific items tagged BLOCKED, NOT COMPLETED, NOT RUN or NOT TESTED remain open and must not be relabelled approved without their required evidence. In particular, the provisional CPU fragment must not be integrated into a bootable fleur DTS or flashed until MPIDR, memory/reserved-memory and boot-chain facts are verified.

### Latest automated evidence

- Workflow run: https://github.com/mmm13921/fleur-overclock/actions/runs/50577795361
- Commit tested: `48e63f2e2c0503fc7ca938ac87fa940d4dcfb0cb`
- Job: `cpu-dts-static-check`
- Conclusion: `success`
- Successful steps: checkout, install dtc, CPU topology validator, evidence collector `sh -n`, provisional DTS compilation.

### Required next evidence

Run `scripts/capture-mt6781-stage1-evidence.sh` on the actual phone and review the redacted output. The collector is read-only. Its output is required to close the MPIDR, memory/reserved-memory and partition-inventory gates; schema and boot validation still require the completed ACK-side DTS integration.


## Fifth pass: raw live FDT binary inspection (2026-12-20)

The user supplied the raw binary exported from `/sys/firmware/fdt`. It was read directly from the attached file and parsed as a Flattened Device Tree (FDT), not inferred from the earlier text collector output.

### FDT integrity and root properties

- FDT magic: `0xd00dfeed`.
- FDT version: 17.
- Total blob size: 220,317 bytes.
- Root `compatible`: `mediatek,MT6781`.
- Root `model`: `MT6781`.
- The live memory node is named `memory` (not `memory@40000000`), with `device_type = "memory"`.
- Its `reg` is two address cells followed by two size cells: base `0x0000000040000000`, size `0x0000000200000000` (8 GiB). The live FDT therefore advertises one 8-GiB bank starting at 1 GiB, ending at `0x240000000`.

This corrects the earlier text-only interpretation that the full live memory map was still unknown. The live FDT does supply the memory node and its advertised bank. It does not by itself prove that every physical DRAM byte is usable by Linux after bootloader/firmware reservations.

### CPU tree: what the raw FDT proves

The live `/cpus` node has `#address-cells = <1>` and `#size-cells = <0>`. It contains eight CPU nodes, each with `enable-method = "psci"`:

| Node name | `reg` cell | Live compatible |
|---|---:|---|
| `cpu@000` | `0x000` | `arm,cortex-a55` |
| `cpu@001` | `0x100` | `arm,cortex-a55` |
| `cpu@002` | `0x200` | `arm,cortex-a55` |
| `cpu@003` | `0x300` | `arm,cortex-a55` |
| `cpu@100` | `0x400` | `arm,cortex-a55` |
| `cpu@101` | `0x500` | `arm,cortex-a55` |
| `cpu@102` | `0x600` | `arm,cortex-a75` |
| `cpu@103` | `0x700` | `arm,cortex-a75` |

The `cpu-map` phandles place six CPU nodes under `cluster0` and two under `cluster1`. This is consistent with the Linux topology and MIDR evidence for a 6+2 cluster arrangement. The MIDR evidence identifies CPUs 0–5 as Cortex-A55 and CPUs 6–7 as Cortex-A76, so the two live FDT A75 compatibles are incorrect for the actual big-core implementation.

**MPIDR is still not directly measured.** The raw FDT exposes the `reg` cells that firmware supplied; it does not independently prove those cells match the hardware MPIDR_EL1 affinity values. Linux logical CPU topology and cpu-map cluster membership are useful cross-checks, but do not replace a direct MPIDR read or authoritative boot-firmware mapping. Therefore the provisional `mt6781-cpus-ack.dtsi` remains unapproved for integration: its A55/A76 split and cluster count are supported, but its `reg` values are not yet certified.

### Raw reserved-memory findings

The parent `/reserved-memory` has `#address-cells = <2>`, `#size-cells = <2>` and an empty `ranges` property. The raw FDT contains the following fixed regions (64-bit base and size decoded from the four-cell `reg` values):

| Node | Base | Size | Notes |
|---|---:|---:|---|
| `mblock-25-mediatek,reserve-memory-adsp` | `0x56000000` | `0x720000` | no-map |
| `mblock-24-ap_md_c_smem` | `0x8c000000` | `0x016a0000` | no-map |
| `mblock-23-ap_md_nc_smem` | `0x8e000000` | `0x700000` | no-map |
| `mblock-22-md_mem_usage` | `0xae000000` | `0x10000000` | compatible `mediatek,md_mem_usage` |
| `mblock-21-ccci_tag_mem` | `0xbff70000` | `0x10000` | no-map |
| `mblock-20-SCP-reserved` | `0x9fc00000` | `0x300000` | no-map |
| `mblock-19-SPM-reserved` | `0x77ff0000` | `0x10000` | no-map |
| `mblock-18-framebuffer` | `0x7c010000` | `0x01df0000` | framebuffer |
| `mblock-17-minirdump` | `0x4d0f0000` | `0x10000` | no-map |
| `mblock-16-pstore` | `0x4d010000` | `0xe0000` | no-map |
| `mblock-15-aee_debug_kinfo` | `0x4d000000` | `0x10000` | no-map |
| `mblock-14-PICACHU` | `0x5ff00000` | `0x80000` | no-map |
| `mblock-13-tee_ree_reserved` | `0x7de00000` | `0xc00000` | no-map |
| `mblock-12-tee-log-reserved` | `0xbfc00000` | `0x20000` | no-map |
| `mblock-11-tee-reserved` | `0x70000000` | `0x5c00000` | no-map |
| `mblock-10-SSPM-reserved` | `0x7eec0000` | `0x100000` | no-map |
| `mblock-9-tee-secmem` | `0x7ea00000` | `0x400000` | no-map |
| `mblock-8-atf-log-reserved` | `0xbfe00000` | `0x40000` | no-map |
| `mblock-7-atf-ramdump-reserved` | `0xbff80000` | `0x80000` | no-map |
| `mblock-6-atf-reserved` | `0x4ce00000` | `0x200000` | no-map |
| `mblock-5-log_store` | `0x7efc0000` | `0x40000` | log store |
| `mblock-4-gz-log` | `0x7ee00000` | `0x41000` | GZ log |
| `mblock-3-gz` | `0x7f000000` | `0x1000000` | no-map |
| `mblock-2-dramc-rk1` | `0x23ffff000` | `0x1000` | 64-bit address |
| `mblock-1-dramc-rk0` | `0x13ffff000` | `0x1000` | 64-bit address |

The raw FDT also has dynamic reserved-memory requests. These have `size`, `alignment`, and `alloc-ranges` rather than a fixed `reg`; their final physical placement must not be invented from the request:

| Node | Requested size | Alignment | Allocation constraint |
|---|---:|---:|---|
| `reserve-memory-sspm_share` | `0x510000` | `0x10000` | base `0x40000000`, span `0x60000000` |
| `ion-carveout-heap` | `0xc000` | `0x1000` | base `0x40000000`, span `0x80000000` |
| `reserve-memory-adsp_share` | `0x420000` | `0x1000` | base `0x40000000`, span `0x40000000` |
| `consys-reserve-memory` | `0x500000` | `0x1000000` | base `0x40000000`, span `0x80000000` |
| `wifi-reserve-memory` | `0x600000` | `0x1000000` | base `0x40000000`, span `0x80000000` |
| `reserve-memory-scp_share` | `0x320000` | `0x1000000` | base `0x50000000`, span `0x40000000` |
| `ssmr-reserved-cma_memory` | `0x20000000` | `0x1000000` | raw property is singular `alloc-range`, base `0xc0000000`, span `0x10000000`; requires driver/allocator semantic review |

The raw FDT has two DRAMC rank-register regions above 4 GiB, which is why the parent uses two address cells. The `zone-movable-cma-memory` node is present but has no properties in the captured FDT.

### Important corrections to the earlier text evidence interpretation

The raw binary is the more authoritative representation of the exact live FDT bytes and exposes discrepancies with the earlier text capture summary:

- `mblock-22-md_mem_usage` is `0x10000000` (256 MiB), not 1 MiB.
- `ion-carveout-heap` requests `0xc000` (48 KiB), not 12 MiB.
- The memory node is named `memory`, not `memory@40000000`; the earlier collector's loop did not enumerate it as a node.
- The raw tree contains dynamic allocation constraints, phandles and parent cell declarations that were not printed by the earlier collector.

These differences must be treated as parser/collection interpretation errors in the earlier text summary, not silently merged into the new DTS. The raw FDT values above are the current evidence record. Before using any vendor carveout, inspect the matching 4.19 driver/firmware consumer and confirm whether the runtime FDT has already been rewritten by boot firmware.

### Source-side follow-up

The read-only evidence collector was improved in commit `a53d92b4d65f859a28f95db5696e1b6bda7425c8` to:
- enumerate the `memory` node as well as `memory@*`;
- print reserved-memory parent cell declarations and ranges;
- print dynamic `alloc-ranges` and singular `alloc-range` properties;
- print reusable/phandle properties;
- list exposed CPU identification registers and attempt to read `mpidr_el1` if the kernel exports it.

The collector update has not yet been rerun on the phone. Its shell syntax and runtime output must be checked before treating the added fields as available evidence.

### Revised Stage 1 evidence status

- Live FDT integrity and root identity: **[APPROVED]**.
- Live memory node and advertised 8-GiB bank: **[APPROVED AS FDT EVIDENCE]**.
- Fixed reserved-memory ranges listed above: **[CAPTURED; CONSUMER/OWNERSHIP REVIEW REQUIRED]**.
- Dynamic reserved-memory requests and allocation windows: **[CAPTURED; FINAL PLACEMENT NOT ESTABLISHED]**.
- Six-plus-two cluster grouping and A55/A76 identity: **[SUPPORTED BY COMBINED FDT + LINUX MIDR/TOPOLOGY EVIDENCE]**.
- CPU MPIDR affinity and validity of the eight `reg` cells: **[BLOCKED]**.
- Board DTS, complete SoC DTS, binding schema checks, boot-chain integration and runtime boot: **[OPEN]**.

This raw FDT pass closes the request for a live memory-node capture, but it does not close CPU affinity or boot-chain gates. No DTS source has been changed from these raw values yet; the next source edit must wait for a reviewed MPIDR mapping and a driver-by-driver audit of reserved-memory consumers.
