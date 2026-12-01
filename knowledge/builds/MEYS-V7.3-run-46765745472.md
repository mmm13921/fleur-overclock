# MEYS V7.3 — run record

Updated: 2026-12-02

## Current execution
- Workflow: MEYS V7.3 Build, run #175.
- Actions: https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472
- Branch: `fs-4.14-port`.
- Head commit: `f6e4a834310f2dd0f7a9164b3f3aa50246b57cdf` (`fix: allow MEYS-V7.3 build label`).
- Last checked: workflow `in_progress`; job is at **Build MEYS V7**. Checkout, dependencies and checksum-verified Clang installation passed. AnyKernel3 packaging, release and artifact upload are pending; artifact list is empty.
- **No successful build, release, boot or stability claim is made.**

## Build identity
- Device: Redmi Note 11S 4G / `fleur` / MT6781 / Helio G96; HyperOS 1 / Android 13.
- Source: Fleux V12, ref `v12`, pinned commit `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9`.
- Profile: `meys-v12-build62-walt-full-mt6781`; label: `MEYS-V7.3`.
- Intended kernel string: `4.19.325-MEYS-V7.3` (`LOCALVERSION=-MEYS-V7.3`).
- Toolchain: Android Clang r563880c; AnyKernel3 base commit `41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1`.

## Build-pipeline inventory (not runtime proof)
- Additive Fleur 4.14.186 filesystem import of missing files only; retain existing Fleux 4.19 VFS/F2FS/ext4 files.
- Official Fleur 4.19.191 filesystem mount compatibility; F2FS Project ID/quota; FUSE passthrough coherency.
- HMP/EAS/Hybrid; Fleur-native HMP and WALT demand accounting; WALT controls and dedicated governor; schedutil remains default.
- EEVDF layer 1 and legacy cleanup; this is not a claim of a complete Linux 6.18 scheduler transplant.
- Conservative and Ondemand governors; runtime capacity-margin interface with stock default 1280 (verify final audit and proc node).
- Mali-G57 GPU governor interface and top OPP patch to 1003 MHz; native thermal clamps retained.
- DPMAIF/CLDMA PM safety guards; cgroup v2/cpuset helpers.

## Capacity monitor
The user requested a Capacity monitor with V7.3. The run has no artifact yet. Its exact script name, sampling fields and inclusion in the AnyKernel3 ZIP remain **unverified**. Inspect the completed artifact before documenting a path or claiming it is packaged.

## Release gates
1. Compile and source/config audits pass.
2. AnyKernel3 ZIP is produced and integrity/checksum verified.
3. GitHub Release `meys-v7.3` contains ZIP and SHA-256.
4. Inspect artifact contents and verify the Capacity monitor.
5. User confirms boot and runtime behavior before promotion.

## Baseline and naming
The last documented device-confirmed scheduler rollback point remains Build 132, run 46352247078, commit `92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`. Keep V7.3 FS/modem work separate from core-pair experiments. For subsequent V7.3-path builds retain `MEYS-V7.3` / `4.19.325-MEYS-V7.3` unless the user changes it.
