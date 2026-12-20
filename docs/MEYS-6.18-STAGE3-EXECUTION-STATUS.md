# MEYS 6.18 — Stage 3 execution status

Date: 2026-12-20
Branch: `MEYS-6.18`
Base source: Android 17 ACK r3, Linux 6.18.39

## Verified repository state

- The root source is ACK Linux 6.18.39, imported in commit `fb14da26d1d550e764de3d77623aa78f5875bf4e`.
- The ACK ARM64 MediaTek DTS directory currently has 170 DTS source files and contains no MT6781/MT6785 SoC DTS or board DTS.
- The ACK MediaTek DTS Makefile has no MT6781 DTB target.
- The ACK tree therefore has no device-tree description that can currently boot this MT6781 phone.
- The reference MT6781 DTS is not safe to copy as-is: its big-core compatible is Cortex-A75 while live MIDR evidence identifies Cortex-A76; its memory node describes about 998.02 MiB while live FDT evidence reports an 8 GiB bank; MPIDR affinity and reserved-memory consumer ownership remain unresolved.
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
| MT6781 SoC DTS in ACK | BLOCKED | No MT6781 DTS exists in ACK tree; reconstruct only from validated live and source evidence |
| Fleur board DTS/overlays | BLOCKED | Board devices and exact live mappings need reconciliation |
| MT6781 clock/reset/pinctrl/regulator/power-domain drivers | NOT PORTED | Must be adapted to 6.18 APIs and bindings |
| CPUFreq/OPP/SSPM | BLOCKED | Firmware protocol and voltage/frequency tables need verification |
| SCP/ADSP/connectivity/modem ABI | BLOCKED | Reserved-memory ownership and firmware ABI unresolved |
| DT schema and DTB build | NOT RUN FOR DEVICE | No target MT6781 DTS exists yet |
| Device kernel build and KMI | NOT RUN | Device configuration and module set not integrated |
| Physical boot/runtime validation | NOT RUN | Requires a valid device image and recovery path |

## Why Stage 3 is not marked complete

A source import, static inventory or generic ACK build cannot establish a working MT6781 port. Creating a speculative DTS using guessed MPIDR values, copied memory carveouts or unverified peripheral addresses could produce a kernel that fails early boot or corrupts firmware-owned memory. Similarly, copying the legacy clock/DVFS code without adapting its 4.19 dependencies would not be a valid 6.18 port.

Stage 3 remains open until the required device-specific source files are implemented, compiled and validated. No claim is made that the phone can boot Linux 6.18 at this point.
