# MEYS 6.18 — Stage 3: MT6781 Hardware and Device-Tree Port

Date: 2026-12-20  
Branch: `MEYS-6.18`  
Target: Android 17+ ACK 6.18, immutable common commit `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`

## Objective

Execute Stage 3 as one integrated, reproducible CI audit. The workflow pins ACK r3, the Fleur device-tree reference and the MT6781 reference kernel, then inventories device DTS, compatible strings, ACK source/schema literal matches, reserved-memory candidates, subsystem source trees and boot/build integration references.

## Pinned inputs

- ACK manifest: `46a1a5274ff0b40419952c861a8958bba5f28cfc`
- ACK common: `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`
- Fleur device tree: `45289f6f6e94fc90870d27477d42a89c735fcff5`
- MT6781 reference kernel: `9996b68a1808b38f2f9e7798b26479e721bc2a84`

## Integrated automation

- Workflow: `.github/workflows/meys-6.18-stage3-full.yml`
- Analyzer: `scripts/run-mt6781-stage3-full.py`
- Outputs: integrated Markdown report, compatible-map JSON, reserved-memory candidate TSV, subsystem inventory TSV and boot-chain reference TSV.
- ACK is checked out at the immutable target commit; comparison sources are detached at immutable commits.
- Compatible hits are search leads only. They do not prove binding compliance, register-level support, Kconfig dependencies, firmware ABI or KMI compatibility.
- The analyzer reports unresolved facts rather than guessing MPIDR values, carveout ownership or dynamic memory addresses.

## Source reconciliation report

Detailed, source-pinned discrepancy findings are recorded in [MEYS-6.18-STAGE3-REFERENCE-RECONCILIATION.md](MEYS-6.18-STAGE3-REFERENCE-RECONCILIATION.md). Key blockers include the A75-vs-A76 CPU compatible mismatch, the 998.02 MiB reference DTS memory node versus the 8 GiB live FDT bank, unresolved MPIDR affinity, MT6781 SSPM-based CPU DVFS, and ADSP reserved-memory firmware ownership.

## Device facts carried forward

The captured live FDT evidence identifies six Cortex-A55 and two Cortex-A76 cores, an 8 GiB RAM bank at 0x40000000, and fixed/dynamic reserved-memory entries. The live FDT labels the A76 nodes as A75. MPIDR affinity and reserved-memory consumer ownership remain unverified. These facts must be checked against raw device evidence before DTS integration.

## Acceptance gates for an actual port

1. Confirm MPIDR affinity and CPU topology against live hardware.
2. Trace every fixed and dynamic reserved-memory region to its actual driver/firmware consumer.
3. Review each compatible against ACK `of_device_id` tables, binding schemas, Kconfig/Makefile dependencies, register definitions and firmware ABI.
4. Reconstruct MT6781 SoC DTS and Fleur board DTS/overlays; do not copy the legacy vendor DTS wholesale.
5. Integrate the device DTS in an isolated ACK/Kleaf target and run preprocessing, dtc, dt-schema and dtbs_check.
6. Verify boot, vendor_boot, dtbo, bootconfig, AVB, module loading and KMI with actual device artifacts.
7. Perform controlled runtime tests for CPU, memory, storage, display/input, USB, audio, modem, thermal and suspend/resume.

## Status semantics

The integrated workflow generates static evidence only. It does not complete DTS integration, driver porting, boot-chain compatibility or runtime validation. Stage 3 must not be called fully passed until all acceptance gates succeed, including controlled device boot and runtime tests. A host-side build or DTS syntax check is not a device boot test.

## References

- Android 17 ACK release: https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds
- Android kernel build/Kleaf: https://source.android.com/docs/setup/build/building-kernels
- Device Tree bindings: https://docs.kernel.org/devicetree/
- Fleur device-tree reference: https://github.com/mt6781-devs/android_device_xiaomi_fleur
- MT6781 kernel reference: https://github.com/mt6781-devs/android_kernel_xiaomi_mt6781
