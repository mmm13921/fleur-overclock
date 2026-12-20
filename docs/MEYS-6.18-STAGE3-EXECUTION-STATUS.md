# MEYS 6.18 — Stage 3 execution status

Date: 2026-12-20
Branch: `MEYS-6.18`
Base source: Android 17 ACK r3, Linux 6.18.39

## Verified repository state

- The root source is ACK Linux 6.18.39, imported in commit `fb14da26d1d550e764de3d77623aa78f5875bf4e`.
- The ACK ARM64 MediaTek DTS directory currently has 170 DTS source files and contains no MT6781/MT6785 SoC DTS or board DTS.
- The ACK MediaTek DTS Makefile originally had no MT6781 DTB target; `mt6781-fleur.dts` and its target are now committed.
- The new bring-up DTS uses live FDT MPIDR `reg` values 0x0000–0x0700 and corrects the big-core compatible to Cortex-A76 using MIDR 0x413fd0b0. Linux sysfs package IDs confirm the 6+2 cluster grouping.
- The new DTS uses the live 8 GiB RAM bank and transcribes the 25 fixed reserved-memory regions. Dynamic reservation sizes/alignment are included, but their `alloc-ranges` and firmware consumers still need reconciliation.
- The new DTS is a limited bring-up foundation, not a complete board description or a bootable device tree.
- The legacy MT6781 clock source and DVFS implementation are vendor 4.19 code. They have not been copied into ACK because their register access, clock framework, platform dependencies and SSPM firmware ABI have not yet been validated against 6.18.

## Work completed in this execution

- Corrected the repository README so it reflects the committed ACK 6.18.39 source and no longer claims the root is still Linux 4.19.325.
- Preserved the rule that source changes must be committed directly to kernel files; build-time source rewriting is prohibited.
- Reconfirmed the Stage 3 static audit workflow result `50600468360` was successful. This is an audit result only.

## Stage 3 acceptance status

| Gate | Status | Evidence / remaining work |
|---|---|---|
| ACK baseline in branch | PASS | Imported source commit verified |
| Reference and live-hardware reconciliation | PASS (audit only) | Stage 1 and Stage 3 reports |
| MT6781/Fleur initial DTS | PARTIAL | CPU MPIDR, 6+2 topology, Cortex-A76 MIDR, 8 GiB RAM and fixed carveouts are committed; dynamic allocation windows and peripheral blocks remain |
| Fleur board DTS/overlays | PARTIAL | Initial board identity and base topology committed; actual peripheral nodes and overlays remain |
| MT6781 clock/reset/pinctrl/regulator/power-domain drivers | NOT PORTED | Must be adapted to 6.18 APIs and bindings |
| CPUFreq/OPP/SSPM | BLOCKED | Firmware protocol and voltage/frequency tables need verification |
| SCP/ADSP/connectivity/modem ABI | BLOCKED | Reserved-memory ownership and firmware ABI unresolved |
| DT schema and DTB build | PENDING | Target registered and pinned-action compile workflow added; no successful run result confirmed yet |
| Device kernel build and KMI | NOT RUN | Device configuration and module set not integrated |
| Physical boot/runtime validation | NOT RUN | Requires a valid device image and recovery path |

## Why Stage 3 is not marked complete

A source import, static inventory or generic ACK build cannot establish a working MT6781 port. Creating a speculative DTS using guessed MPIDR values, copied memory carveouts or unverified peripheral addresses could produce a kernel that fails early boot or corrupts firmware-owned memory. Similarly, copying the legacy clock/DVFS code without adapting its 4.19 dependencies would not be a valid 6.18 port.

Stage 3 remains open until the required device-specific source files are implemented, compiled and validated. No claim is made that the phone can boot Linux 6.18 at this point.


## New Stage 3 implementation commits

- Initial MT6781/Fleur DTS: `c655977077700bc774cdf626c3519006d950b10e`
- DTB Makefile target: `67ae94a3481abf074471825215f8150506bad4d5`
- DTB compile workflow: `862d2e30c777b2fc75322f32b06e2924c06dd145`
- Workflow action SHA pin fix: `54fa5130230405cad47bff487935c1cd63d1a71a`
- DTS evidence and scope report: `9d7b3975b3145191ce46f7da8640c838e33127b4`

The first workflow attempt (`50607379678`) failed during runner setup because GitHub repository policy requires actions to be pinned to full commit SHAs. The workflow was corrected to use the same immutable action SHAs already used by the repository's existing workflows. A successful rerun has not yet been observed.
