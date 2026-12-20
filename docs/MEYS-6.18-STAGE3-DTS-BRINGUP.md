# MEYS 6.18 — Stage 3 DTS bring-up foundation

Date: 2026-12-20
Branch: `MEYS-6.18`
Target: Redmi Note 11S 4G / Fleur / MT6781
Kernel base: Android 17 ACK r3, Linux 6.18.39

## Direct source changes

- Added `arch/arm64/boot/dts/mediatek/mt6781-fleur.dts`.
- Registered `mt6781-fleur.dtb` in `arch/arm64/boot/dts/mediatek/Makefile`.
- Added `.github/workflows/meys-6.18-stage3-dtb-check.yml` to preprocess and compile this DTB using the ACK include tree and Device Tree Compiler. The workflow does not modify kernel source at build time.

## Evidence used

### CPU topology and MPIDR values

The Stage 1 live FDT capture records these CPU `reg` values:

| Linux CPU | Live FDT reg | MIDR | Implementer/model |
|---|---:|---:|---|
| CPU0 | 0x0000 | 0x411fd050 | Cortex-A55 |
| CPU1 | 0x0100 | 0x411fd050 | Cortex-A55 |
| CPU2 | 0x0200 | 0x411fd050 | Cortex-A55 |
| CPU3 | 0x0300 | 0x411fd050 | Cortex-A55 |
| CPU4 | 0x0400 | 0x411fd050 | Cortex-A55 |
| CPU5 | 0x0500 | 0x411fd050 | Cortex-A55 |
| CPU6 | 0x0600 | 0x413fd0b0 | Cortex-A76 |
| CPU7 | 0x0700 | 0x413fd0b0 | Cortex-A76 |

The new DTS preserves the live FDT `reg` values and corrects the big-core compatible from the vendor reference's `arm,cortex-a75` to `arm,cortex-a76`, based on the captured MIDR. Linux sysfs package IDs show CPUs 0–5 in package 0 and CPUs 6–7 in package 1; the cpu-map reflects that 6+2 topology.

### RAM

The live FDT reports one memory bank:
- Base: `0x40000000`
- Size: `0x200000000` (8 GiB)

The DTS uses this live range, not the smaller legacy memory node in the old vendor source.

### Reserved memory

The 25 fixed reserved-memory regions in the new DTS are transcribed from the live FDT capture, including DRAMC, SSPM, SCP, ADSP, modem shared memory, TEE, ATF, pstore, framebuffer and logging carveouts.

The capture also reports dynamic reservation sizes/alignment for ION, ADSP shared memory, connectivity, SCP, SSPM, Wi-Fi and SSMR CMA. Those sizes are represented in the DTS. The capture did not provide the runtime `alloc-ranges` properties for those dynamic nodes, so allocation windows have deliberately not been invented. This remains a firmware-integration blocker.

## Provenance

Legacy MediaTek reference source used for SoC reference values:
- Repository: `xiaomi-mt6781-fleur-dev/android_kernel_mt6781`
- Branch: `lineage-20.0`
- Branch commit inspected: `417e0c4a92d533790e65f80eadf33e0b199ae132`
- Reference files: `arch/arm64/boot/dts/mediatek/mt6781.dts` and `arch/arm64/boot/dts/mediatek/fleur.dts`

Vendor DTS peripheral nodes were not copied wholesale. The legacy tree contains vendor-specific compatibles and driver contracts that are not implemented in the ACK 6.18 source.

## Validation state

A read-only structural audit of the committed DTS confirms:
- Exactly eight CPU nodes are present with the expected six A55 plus two A76 compatibles and live FDT `reg` values.
- All 25 fixed reserved-memory regions are inside the reported 8 GiB RAM bank.
- No overlap was found among those 25 fixed regions.
- Seven dynamic reservation nodes have the expected captured size/alignment fields.

These checks validate the authored values and arithmetic only; they do not replace Device Tree Compiler, dtbs_check or hardware validation.

- Source files committed directly to the MEYS branch: yes.
- DTB target registered: yes.
- Dedicated DTB compile workflow added: yes.
- Workflow run/result confirmed: no result is visible yet for the latest push; compilation is therefore pending.
- DT schema validation: pending.
- Full peripheral/clock/reset/pinctrl/regulator/power-domain port: pending.
- CPUFreq/OPP/SSPM firmware protocol: pending.
- SCP/ADSP/connectivity/modem runtime integration: pending.
- Device kernel build, KMI/module integration and physical boot: pending.

## Scope and safety

This DTS is an early bring-up foundation, not a complete or bootable Fleur device tree. It intentionally does not declare speculative OPP tables, clock controllers, reset controllers, pinctrl groups, regulators, power domains, peripheral devices or firmware-specific sleep states. In particular, dynamic reserved-memory allocation windows and the consumers of each firmware carveout must be reconciled before using this DTB on the phone.
