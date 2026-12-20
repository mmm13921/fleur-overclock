# MEYS 6.18 — Stage 3: MT6781 Hardware and Device-Tree Port

Date: 2026-12-20  
Working branch: `MEYS-6.18`  
Target kernel: Android 17+ ACK `android17-6.18-2026-12_r3`  
Immutable ACK commit: `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`

## Objective

Prepare a complete, evidence-backed MT6781/fleur hardware integration plan for the clean ACK 6.18 baseline. Stage 3 begins with source inventory and compatibility discovery. It does not mechanically copy the vendor DTS or drivers, and it does not claim that the device is bootable.

The Stage 2 ACK import/build remains isolated from the existing Fleux/MEYS 4.19 reference tree. The ACK source is re-synced at its immutable revision in the audit workflow.

## Stage 3 work breakdown and gates

| Substage | Scope | Acceptance gate |
|---|---|---|
| 3.1 | Pin and inventory the MEYS vendor source, fleur device tree, newer MT6781 reference kernel and exact ACK r3 tree | Reproducible source IDs, file inventories and compatible-string search report |
| 3.2 | Reconstruct the MT6781 SoC DTS from the live FDT and verified hardware descriptions | CPU MPIDR mapping, interrupt/timer/PSCI, clocks/resets, pinctrl, regulators, interconnect and power domains reviewed |
| 3.3 | Reconstruct the fleur board DTS/overlays | Panel, touch, fingerprint, USB/charger, battery, storage, audio, camera and board peripherals mapped to documented bindings |
| 3.4 | Audit memory and firmware ownership | Every fixed/dynamic reserved-memory region linked to its real consumer; CMA and allocation semantics verified |
| 3.5 | Map hardware drivers and firmware interfaces | Per-block ACK driver/binding availability, vendor delta, firmware dependency, Kconfig/Makefile and KMI impact documented |
| 3.6 | Add device DTS/Kleaf integration in a separate ACK worktree | DTS preprocessing, dt-schema, dtbs_check and target build pass without modifying generic GKI defaults improperly |
| 3.7 | Verify boot-chain integration | boot/vendor_boot/dtbo header, image format, DTB/DTBO selection, modules and bootconfig requirements confirmed |
| 3.8 | Controlled device validation | First boot, console/log review, CPU/memory, storage, display/input, modem/connectivity, thermal and suspend/resume tests |

Each substage is separately reviewed. Do not start implementation in a later substage while the preceding gate has unresolved critical hardware facts.

## Pinned comparison sources for substage 3.1

These repositories are comparison/evidence sources, not alternative kernel bases:

1. **Target ACK source**
   - Repository: https://android.googlesource.com/kernel/common
   - Tag: `android17-6.18-2026-12_r3`
   - Commit: `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`
   - Android 17 / Linux 6.18.39.

2. **Fleur device-tree reference**
   - Repository: https://github.com/mt6781-devs/android_device_xiaomi_fleur
   - Branch observed: `lineage-23.2`
   - Pinned commit: `45289f6f6e94fc90870d27477d42a89c735fcff5`
   - This is a device-tree/userspace integration reference, not the Android 17 kernel target.

3. **Newer MT6781 kernel reference**
   - Repository: https://github.com/mt6781-devs/android_kernel_xiaomi_mt6781
   - Branch observed: `lineage-23.2`
   - Pinned commit: `9996b68a1808b38f2f9e7798b26479e721bc2a84`
   - Sparse checkout of DTS, MediaTek drivers, common peripheral drivers, dt-bindings and binding schemas.
   - Treat as a downstream comparison source. A matching driver or DTS fragment is not automatically ACK-compatible.

4. **MEYS/Fleux reference**
   - Existing `MEYS-6.18` branch source, retaining the current vendor 4.19.325 material for evidence and comparison only.
   - No old architecture Makefiles, Kconfig, image rules or vendor DTS is to be copied wholesale into ACK.

## Existing device evidence carried into Stage 3

The raw live FDT supplied for the device has already been parsed and recorded in the Stage 1 report:

- Root compatible: `mediatek,MT6781`.
- One advertised RAM bank: base `0x40000000`, size `0x200000000` (8 GiB).
- Eight CPU nodes and 6+2 cluster map; CPU MIDR evidence identifies six Cortex-A55 and two Cortex-A76.
- The live FDT labels the two A76 nodes as A75; this mismatch must be corrected in the new DTS.
- CPU `reg` values are captured, but direct MPIDR affinity validation is still outstanding.
- Fixed reserved-memory ranges and dynamic allocation requests are captured. Dynamic final addresses and firmware ownership are not established.
- The raw FDT and its corrections are documented in `docs/MEYS-6.18-STAGE1-ARM64-BOOT-DT-AUDIT.md`.

These facts are evidence inputs, not permission to copy all nodes into ACK. Every memory carveout and hardware node requires consumer/binding review.

## Substage 3.1 automation

Workflow: `.github/workflows/meys-6.18-stage3-hardware-audit.yml`  
Script: `scripts/audit-mt6781-stage3.sh`

The workflow:
- checks out the MEYS reference branch without changing it;
- syncs the exact ACK r3 manifest/source and verifies the common commit;
- fetches the two pinned fleur/MT6781 comparison repositories;
- inventories SoC/board DTS paths and source revisions;
- extracts compatible strings from the MEYS MT6781/fleur DTS and searches the selected ACK binding/driver directories for literal matches;
- uploads the resulting inventory and compatible-search report as `meys-6.18-stage3-source-audit`.

A literal string match is only a discovery lead. It does not prove that the binding schema is complete, the driver supports MT6781 registers, or the firmware ABI is compatible. Manual source and binding review remains mandatory.

## Safety and source-integrity rules

- Keep ACK r3 as the only target base. Do not mix 6.12, vanilla kernel.org 6.18, or unrelated ACK release files into this tree.
- Do not overwrite or overlay the Fleux 4.19 source.
- Do not copy the 5,347-line vendor `mt6781.dts` wholesale.
- Do not assume MT6779/MT6795/MT6797 compatibility from family resemblance or similar compatible strings.
- Do not infer MPIDR values from Linux CPU numbers or DTS node names.
- Do not guess reserved-memory addresses, remove unknown carveouts, or convert dynamic allocation requests into fixed `reg` values without tracing consumers.
- Do not claim bootability or create a flashable image before boot-chain and device tests pass.
- All implementation changes must be committed and tested in isolated ACK workspaces.

## Current status

**Stage 3 STARTED — substage 3.1 source-inventory automation committed.**

Not yet complete:
- the Stage 3.1 Actions run and generated report;
- manual binding/driver compatibility review;
- MPIDR confirmation;
- reserved-memory consumer ownership analysis;
- any MT6781/fleur DTS or driver implementation in ACK.

The next approval decision is based on the Stage 3.1 inventory artifact and its source-pinned findings. No device source has been merged into ACK at this kickoff point.

## References

- Android 17 ACK 6.18 release: https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds
- Android kernel build/Kleaf guidance: https://source.android.com/docs/setup/build/building-kernels
- Linux Device Tree bindings and schema validation: https://docs.kernel.org/devicetree/
- Fleur device-tree reference: https://github.com/mt6781-devs/android_device_xiaomi_fleur/tree/lineage-23.2
- MT6781 downstream kernel comparison: https://github.com/mt6781-devs/android_kernel_xiaomi_mt6781/tree/lineage-23.2
