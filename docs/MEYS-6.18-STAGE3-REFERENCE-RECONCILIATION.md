# MEYS 6.18 — Stage 3 reference reconciliation findings

Date: 2026-12-20  
Branch: `MEYS-6.18`

## Exact comparison sources

- ACK common: `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`
- MT6781 reference kernel: `9996b68a1808b38f2f9e7798b26479e721bc2a84`
- Fleur device-tree reference: `45289f6f6e94fc90870d27477d42a89c735fcff5`
- Live device evidence: Stage 1 uploaded FDT and evidence capture; CPU MIDR reports 6x A55 and 2x A76.

## Confirmed inconsistencies — do not transplant the legacy DTS as-is

### CPU identity

The reference `arch/arm64/boot/dts/mediatek/mt6781.dts` declares CPUs 0–5 as `arm,cortex-a55`, but declares CPUs 6–7 as `arm,cortex-a75`. The captured device MIDR evidence identifies CPUs 6–7 as Cortex-A76. The reference CPU compatible strings are therefore not authoritative for the target device.

The reference file also uses CPU `reg` values `0x0000, 0x0100, ... 0x0700`. The Stage 1 evidence did not directly establish MPIDR_EL1 affinity values. Do not copy those values into a new ACK DTS until MPIDR affinity and the firmware CPU_ON topology are verified.

The reference DTS lists little-cluster capacity 427 and big-cluster capacity 1024, which agrees with the captured device capacity evidence, but agreement on capacity does not validate the rest of the CPU node or OPP data.

### RAM map

The reference DTS memory node declares:

`reg = <0 0x40000000 0 0x3e605000>`

This is 1,046,499,328 bytes (998.02 MiB), whereas the captured live FDT reports an 8 GiB bank at base 0x40000000 with size 0x200000000. The discrepancy is material. The legacy DTS memory node must not be used as the target memory map. Investigate bootloader/LK memory fixups, SKU/DRAM configuration, reserved carveouts and the exact running DTB before producing the ACK memory node.

### CPU DVFS and SSPM dependency

The reference has MT6781-specific CPU DVFS code under `drivers/misc/mediatek/base/power/cpufreq_v1/src/mach/mt6781/`, including platform logic and OPP tables. It also contains `drivers/cpufreq/sspm-cpufreq.c`, which sends CPU DVFS commands through the SSPM IPI interface and uses a CSRAM WFI slot. This is not equivalent to merely enabling generic `cpufreq-dt`.

The MT6781 platform implementation references regulator rails, PLL programming, frequency hopping and SoC-specific DVFS state. Those parts require a fresh 6.18 design using documented clock, regulator, OPP and firmware interfaces; blindly backporting 4.19 internals is unsafe. The source OPP ceilings (2.0 GHz little and 2.05 GHz big) are reference data, not verified safe 6.18 operating points.

### ADSP reserved-memory consumer

The MT6781 ADSP driver registers `mediatek,reserve-memory-adsp_share` through `RESERVEDMEM_OF_DECLARE`, reads the assigned physical base/size and exports shared-memory addresses to the ADSP firmware. This proves that the carveout has a real firmware consumer. It does not prove that the legacy size or dynamically assigned address is correct for the current device/firmware. ADSP reserved-memory allocation must be resolved with the matching firmware and live FDT.

### Legacy reserved-memory requests

The reference SoC DTS contains dynamic requests, including:
- SSPM share: 0x110000 or 0x510000 depending on build configuration.
- ION carveout: 0xc000 by default (the FPGA configuration is different).
- ADSP share: 0x1000000.
- Connectivity reserve: 0x500000.
- Wi-Fi shared DMA pool: 0x600000.
- SCP share: 0x00320000.
- SSMR reusable CMA: 0x10000000 with a constrained allocation range.

These are source-tree declarations, not proof of the allocations used by the running phone. The Stage 1 live FDT contains a different set of fixed and dynamic reserved regions. Each region must be mapped to its actual SSPM/SCP/ADSP/connectivity/Wi-Fi/graphics/modem consumer before porting.

### Clock and board peripherals

The reference has an MT6781-specific clock controller source (`drivers/clk/mediatek/clk-mt6781.c`) with an `of_device_id` table for topckgen, infracfg, apmixed, audio, camera, image, MFG, display, MDP and related blocks. The Fleur overlay additionally references board-specific touch, fingerprint, charger/charge-pump, Type-C, camera, audio, display-panel, GPS and GPIO functions. These require individual driver, binding, clock/reset, regulator, pinctrl and firmware audits. A generic MediaTek clock driver match is not proof that the full MT6781 clock tree is supported.

## Porting disposition

| Subsystem | Evidence status | Disposition |
|---|---|---|
| CPU topology | MIDR known; MPIDR unverified; reference big-core compatible wrong | Reconstruct only after MPIDR/PSCI validation |
| RAM | 8 GiB live FDT vs 998.02 MiB reference DTS | Blocked; use live boot evidence, resolve full map |
| CPU OPP/DVFS | MT6781 vendor OPP/SSPM path identified | Redesign for ACK 6.18; no blind backport |
| Clock tree | MT6781 driver and match table identified | Per-controller binding and ACK driver audit required |
| ADSP memory | Exact reserved-memory consumer identified | Firmware and allocation ABI required |
| SSPM/SCP | Shared-memory and IPI dependencies present | Firmware protocol and ownership required |
| Fleur peripherals | Board overlay references multiple vendor devices | Per-device driver/binding audit required |
| Boot chain | A/B, vendor_boot, dtbo and firmware partitions observed in Stage 1 | Need exact image headers, DTB selection and AVB/module evidence |

## Required next implementation gates

1. Obtain direct MPIDR affinity from the running phone (for example via a kernel interface or privileged register capture), and establish CPU_ON/PSCI affinity mapping.
2. Reconcile the live FDT RAM and reserved-memory map with LK/preloader and firmware memory ownership. Do not choose between the 8 GiB and legacy 998 MiB declarations by guesswork.
3. Identify the exact vendor kernel configuration and firmware set used by the installed phone; trace SSPM, SCP, ADSP, modem, connectivity, display and GPU interfaces.
4. For each required block, inspect ACK 6.18 driver match tables, schema, Kconfig, register definitions and dependency graph. Port only interfaces that can be supported without carrying incompatible 4.19 internals.
5. Create the ACK DTS in a separate integration patch after the above facts are resolved. Run CPP, dtc, dt-schema and dtbs_check against the pinned ACK source.
6. Build a device-specific ACK/Kleaf target, verify module/KMI and boot image integration, then test on hardware with a known recovery path.

## Decision

This reconciliation identifies concrete reasons why a direct DTS/driver transplant would be unsafe. It is an engineering audit, not a completed device port. Stage 3 remains blocked at hardware integration and runtime validation; no bootable MT6781 ACK 6.18 image is claimed.
