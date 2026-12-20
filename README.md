# MEYS 6.18 — MT6781 Android 17+ Kernel Port

Target device: Redmi Note 11S 4G (`fleur`), MediaTek MT6781 / Helio G96.

**Target kernel:** Android 17 Common Kernel (ACK), Linux 6.18.39.

## Current source state

The repository root contains the imported Android 17 ACK common kernel source. The import is recorded in `docs/MEYS-6.18-ACK-SOURCE-IMPORT.md`. This is a generic ACK baseline, not a bootable MT6781 device kernel.

## Progress

- Stage 1: live hardware/FDT evidence captured and documented. CPU MIDR evidence identifies six Cortex-A55 and two Cortex-A76 cores. MPIDR affinity and complete memory ownership are not yet verified.
- Stage 2: pinned Android 17 ACK r3 baseline build succeeded in CI, and ACK source replacement was committed to this branch.
- Stage 3: reference-source reconciliation and driver-gap inventory completed. An initial evidence-based MT6781/Fleur DTS bring-up foundation is now committed at `arch/arm64/boot/dts/mediatek/mt6781-fleur.dts`, with a DTB compile workflow. **The hardware port remains incomplete:** peripheral drivers, dynamic carveout allocation windows, clocks/resets, pinctrl, regulators, power domains, DVFS/SSPM and firmware consumers still require porting and validation.

## Stage 3 implementation blockers

1. Complete the initial SoC/Fleur DTS foundation by validating the DTB, reconciling dynamic reserved-memory allocation windows and firmware carveout consumers, and then adding the missing board peripheral nodes.
2. Port MT6781 clock/reset, pinctrl, regulator, power-domain, IOMMU/interconnect and other required platform support against ACK 6.18 APIs and current DT bindings.
3. Reimplement or adapt MT6781 CPU DVFS/OPP and SSPM interfaces with verified firmware ABI; do not transplant legacy 4.19 internals or enable generic cpufreq-dt as a substitute.
4. Integrate SCP, ADSP, connectivity and modem shared-memory/firmware interfaces with verified carveout ownership.
5. Integrate Fleur board peripherals and required vendor modules, then validate Kconfig, module dependencies and GKI/KMI constraints.
6. Build DTBs and the device kernel, run dt-schema/dtbs_check and platform-specific checks, then perform controlled device boot and runtime validation.

## Implementation policy

- All kernel implementation changes must be committed directly to their real source files: C, headers, Kconfig, Makefiles, DTS/DTSI and binding files as appropriate.
- Build-time patching of kernel source by scripts is prohibited.
- Scripts may be used for read-only audits, evidence collection and tests. They must not rewrite source files during a build.
- Do not copy legacy MT6781 drivers into ACK 6.18 without API, ABI, firmware, binding and dependency review.
- Do not invent memory regions, MPIDR mappings, clock rates, interrupt mappings or reserved-memory sizes.
- A successful generic GKI build or static audit is not evidence that the MT6781 device port is complete or bootable.

## Build and evidence

GitHub Actions is used for reproducible audits and builds. Each implementation batch must be committed before its corresponding build. Reports and artifacts must identify the exact source commit.

## Source provenance and licensing

Preserve upstream copyright notices, license texts and required attribution from Android Common Kernel, MediaTek, Xiaomi and device-tree sources. The kernel is distributed under `COPYING` and the licenses in individual source files.
