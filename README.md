# MEYS 6.18 — MT6781 Android 17+ Kernel Port

Target device: Redmi Note 11S 4G (`fleur`), MediaTek MT6781 / Helio G96.

**Target kernel:** Android 17 Common Kernel (ACK), Linux 6.18.

## Current source state — important

The current branch HEAD still contains the imported Fleux Linux 4.19.325 source tree. The top-level `Makefile` declares:

```make
VERSION = 4
PATCHLEVEL = 19
SUBLEVEL = 325
```

The Android 17 ACK r3 baseline has been synchronized and built in a temporary GitHub Actions workspace, but that does **not** mean the ACK source has already replaced this branch's tracked source tree. Do not describe this branch as a Linux 6.18 kernel source until the actual ACK source import is committed and the top-level version is verified.

## Progress

- Stage 1: live hardware/FDT evidence captured and documented. This is an audit completion, not a complete hardware port.
- Stage 2: pinned Android 17 ACK r3 baseline build succeeded in CI. The baseline source is not yet the committed source tree on this branch.
- Stage 3: hardware, device-tree, and driver reconciliation is in progress. The current Actions run is still executing; its inventory is not yet approved.
- Driver porting, device-tree reconstruction, platform integration, and target-device validation remain outstanding.

## Implementation policy

- All kernel implementation changes must be committed directly to their real source files: C, headers, Kconfig, Makefiles, DTS/DTSI, and binding files as appropriate.
- Build-time patching of kernel source by scripts is prohibited.
- Scripts may be used for read-only audits, evidence collection, and tests. They must not rewrite source files during a build.
- Do not copy legacy MT6781 drivers into ACK 6.18 without API, ABI, firmware, binding, and dependency review.
- Do not invent memory regions, MPIDR mappings, clock rates, interrupt mappings, or reserved-memory sizes.
- A successful generic GKI build is not evidence that the MT6781 device port is complete or bootable.

## Build and evidence

GitHub Actions is used for reproducible audits and builds. Each implementation batch must be committed before its corresponding build. Reports and artifacts must identify the exact source commit.

## Source provenance and licensing

Preserve upstream copyright notices, license texts, and required attribution from Android Common Kernel, MediaTek, Xiaomi, and device-tree sources. The kernel is distributed under `COPYING` and the licenses in individual source files.
