# MEYS Kernel — Complete Change Inventory Since Build #6

> Scope: changes made in this repository after the Build #6 baseline, including V9.2 integration work and separate V9.2 experiments. This is an inventory of source/configuration/workflow edits, not a claim that every experiment is merged, compiled, or boot-tested.

## 1. Baseline and comparison

- Device: Xiaomi Redmi Note 11S 4G (`fleur`), MediaTek MT6781.
- Kernel line: MEYS V9.2, Linux 4.19.325.
- Build #6 baseline commit: `164230d863b926a826efee162f9d80ee0286ee99`.
- Boot status of baseline: confirmed by the user.
- Main repository: https://github.com/mmm13921/fleur-overclock
- Baseline commit: https://github.com/mmm13921/fleur-overclock/commit/164230d863b926a826efee162f9d80ee0286ee99

The phrase “since Build #6” means changes introduced after that exact commit. Features already present in Build #6 are not repeated as new changes.

## 2. Current V9.2 CPU-software integration branch

Branch: `test/meys-v9.2-cpu-software`  
Reviewed head: `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`  
Comparison: https://github.com/mmm13921/fleur-overclock/compare/164230d863b926a826efee162f9d80ee0286ee99...d425e53f2998d3fc83bba5f05a060a5d5831ba5f

The branch is 10 commits ahead of Build #6. The final diff against Build #6 contains three changed files.

### 2.1 ARM64 page-zeroing fallback

File: `arch/arm64/lib/clear_page.S`  
Commit: `456bd30ef372b39b22a7b88b3f8cd3b9cf858002`  
Title: `arm64: backport DC ZVA prohibited fallback from MT6789`

Changes:
- Reads `DCZID_EL0`.
- Tests bit 4 (DZP) to detect whether `DC ZVA` is prohibited.
- Keeps the existing `DC ZVA` loop when the instruction is permitted.
- Adds a fallback that clears each 64-byte block using four `STNP` pair-store instructions.
- Advances to the page boundary and returns.
- This is a safe-path/compatibility fallback intended for CPUs where DC ZVA is unavailable; it is not a proven general speedup.

Reference source used for comparison: https://github.com/LineageOS/android_kernel_xelex_mt6789/blob/lineage-24.0/arch/arm64/lib/clear_page.S

Validation status: this change was committed, but the available Actions record did not establish a successful completed build and device boot for this exact revision. Treat it as unverified until the build and phone test both pass.

### 2.2 Explicit ARM64 LSE atomics configuration

File: `arch/arm64/configs/fleur_defconfig`  
Commit: `06de8d2b9e4ef75bae66ff964d43ea3daf6f5f5b`  
Title: `arm64: explicitly enable runtime-patched LSE atomics`

Added:
```config
CONFIG_ARM64_LSE_ATOMICS=y
```

This explicitly requests the kernel's existing ARM64 LSE atomic support and alternatives/runtime patching. It does not add LSE instructions to a CPU that does not implement them. The generated build configuration still needs to be checked to confirm the option survives Kconfig resolution.

### 2.3 I/O scheduler configuration in the CPU-software branch

File: `arch/arm64/configs/fleur_defconfig`

Added in this branch:
```config
CONFIG_DEFAULT_CFQ=y
CONFIG_MQ_IOSCHED_DEADLINE=y
```

Intent:
- Select CFQ as the default for the legacy single-queue scheduler path, if that Kconfig choice is available and selected.
- Build the MQ deadline scheduler for blk-mq devices.

Important qualification: legacy single-queue and blk-mq are different paths. The selected scheduler is determined by the queue type, available schedulers, Kconfig, and runtime state. These two lines do not prove that every storage device is using CFQ or mq-deadline. Validate the generated `.config` and each device's `queue/scheduler` at runtime.

### 2.4 V9.2 GitHub Actions workflow repair and branch trigger

File: `.github/workflows/meys-v92-build.yml`

Commits:
- `bdb09e5922b29451e9b720e2913210b4d763009d` — adds `test/meys-v9.2-cpu-software` to the workflow's push branch filter.
- `c766bb312177dc60edad3decdd2c5d9dfba01076` — attempted to add configuration assertions, but introduced malformed/duplicated workflow content.
- `d425e53f2998d3fc83bba5f05a060a5d5831ba5f` — restores the clean V9.2 workflow and retains the intended branch trigger/configuration checks.

The repaired workflow checks the resolved build configuration for:
- `CONFIG_ARM64_LSE_ATOMICS=y`
- `CONFIG_DEFAULT_CFQ=y`
- `CONFIG_MQ_IOSCHED_DEADLINE=y`

The malformed intermediate workflow content was removed by the repair commit. The repaired workflow retains the existing kernel compile and AnyKernel3 packaging pipeline. The workflow file itself is CI/build infrastructure, not kernel runtime code.

## 3. Separate V9.2 ARM64 errata experiment — not merged

Branch: `test/meys-v9.2-arm64-backports`  
Latest documented commit: `dd336e89370a879b668b63fabd517bf625c8b69c`  
Comparison: https://github.com/mmm13921/fleur-overclock/compare/164230d863b926a826efee162f9d80ee0286ee99...dd336e89370a879b668b63fabd517bf625c8b69c

This is a separate experimental branch. Its changes must not be described as included in the CPU-software branch or the stable V9.2 baseline.

### 3.1 Files changed

- `arch/arm64/Kconfig`
- `arch/arm64/kernel/cpu_errata.c`
- `arch/arm64/include/asm/tlbflush.h`
- `arch/arm64/configs/fleur_defconfig`
- `docs/arm64-errata-backport.md`
- `.github/workflows/meys-v92-build.yml` (branch trigger only)

### 3.2 Errata/configuration additions

Commits:
- `87e3a5d7a32e130b09feff5307f444076001dca3` — adds proposed A55/A76 errata entries and a shared repeat-TLBI capability.
- `ab38cb8b89dc58697fedb110249497de7ae4af35` — adds the proposed Cortex-A76 4193800 / CVE-2025-10263 entry.
- `dd336e89370a879b668b63fabd517bf625c8b69c` — updates the validation documentation.

Proposed entries:
- Cortex-A55 erratum 2441007.
- Cortex-A76 erratum 1286807, with the code matching the stated r0p0 through r3p0 range.
- Cortex-A76 erratum 4193800, associated in the patch with CVE-2025-10263.

Implementation changes:
- Adds `ARM64_WORKAROUND_REPEAT_TLBI` as a shared capability.
- Connects the new errata entries to that capability.
- Changes the TLBI alternative guards in `tlbflush.h` from the Falkor-specific config guard to the shared capability guard.
- Enables the proposed options in `fleur_defconfig`.
- Adds a document describing the experiment and required validation.

**Important:** these are proposed backports, not confirmed fixes. Exact erratum identifiers, affected MIDR revisions, workaround semantics, and interaction with the 4.19 implementation require verification against authoritative ARM documentation and the relevant upstream kernel history. This branch has not been confirmed as build- and boot-tested. Do not merge it into the working kernel until that audit and device validation are complete.

## 4. Separate V9.2 CPU-effective branch

Branch: `test/meys-v9.2-cpu-effective`  
Difference from Build #6: one commit, the `clear_page.S` change described in section 2.1.  
Comparison: https://github.com/mmm13921/fleur-overclock/compare/164230d863b926a826efee162f9d80ee0286ee99...test/meys-v9.2-cpu-effective

This branch is the direct branch on which the DC ZVA fallback commit was first made. It is not a separate additional code change beyond section 2.1.

## 5. Separate MEYS-V9.2 branch — I/O scheduler Kconfig redesign

Branch: `MEYS-V9.2`  
The comparison against Build #6 reports two commits ahead and three behind; it is not a clean descendant of the Build #6 commit. Therefore, its changes are recorded separately and must not be silently combined with the CPU-software branch.

Files reported changed against the Build #6 comparison:
- `block/Kconfig.iosched`
- `arch/arm64/configs/fleur_defconfig`

### 5.1 `block/Kconfig.iosched`

The branch replaces the older scheduler menu and options with a simplified configuration:
- Defines `IOSCHED_NOOP` as a built-in legacy fallback.
- Adds a choice for the default legacy single-queue scheduler, with `DEFAULT_NOOP`.
- Sets `DEFAULT_IOSCHED` to `noop` when selected.
- Defines `MQ_IOSCHED_DEADLINE` as a tristate with default enabled.
- Defines `MQ_IOSCHED_KYBER` as a tristate with default enabled.
- Removes the older legacy CFQ/deadline choice and the BFQ-related Kconfig entries from this file.

### 5.2 `fleur_defconfig`

The branch adds/uses:
```config
CONFIG_MQ_IOSCHED_DEADLINE=y
CONFIG_MQ_IOSCHED_KYBER=y
CONFIG_IOSCHED_NOOP=y
```

This is materially different from the CFQ-default lines in the CPU-software branch. Do not combine these competing scheduler configurations without first deciding which branch's Kconfig design is authoritative and checking the full block-layer implementation.

## 6. Repository-level work on `main`

The main branch contains repository/CI/documentation work after the Build #6 point, but it is not a direct descendant of Build #6 (the comparison reports a diverged history). The following user-created items are distinct from kernel runtime changes:

- `.github/workflows/meys-v92-build.yml` — V9.2 build workflow.
- `.github/workflows/publish-meys-v9-release.yml` — V9 release publishing workflow.
- `.github/workflows/publish-meys-v9.1.yml` — V9.1 publishing workflow.
- `.github/workflows/release-meys-v9.yml` — V9 release workflow.
- `Fleux 16 Patch/MEYS-Fleux16-EEVDF-Backport.patch` — saved EEVDF backport patch.
- `ali changes/README.md` — placeholder folder documentation.

The patch file is a stored patch artifact. Its presence does not mean it has been applied to the V9.2 kernel.

## 7. Separate MEYS-6.18 source line

Branch: `MEYS-6.18`.

This branch is a separate Linux 6.18 source line and has a heavily diverged history relative to the Build #6 V9.2 baseline. A direct compare against Build #6 reports a very large number of changed files because it includes the different kernel source lineage and upstream source-tree changes. Those differences must not be misrepresented as individual MEYS V9.2 edits. This branch is therefore tracked separately and is not included in the V9.2 patch inventory above.

## 8. Changes intentionally not counted as new post-Build-#6 edits

The following were already present in the Build #6 baseline or are previous project decisions, so they are not counted as newly introduced by this post-Build-#6 audit:
- Existing compiler/toolchain setup and previously accepted compiler optimizations.
- Existing GlobalISel/ThinLTO and previously integrated scheduler work.
- Existing V9.2 CPU-effective baseline behavior.
- Existing modem/filesystem defaults and thermal protections.

Previously discussed but not represented as a new committed source diff in the reviewed V9.2 branches are not listed as implemented changes.

## 9. Validation and integration status

| Item | Repository status | Build/boot status |
|---|---|---|
| Build #6 baseline | Existing baseline commit | User-confirmed boot |
| DC ZVA fallback | Committed to V9.2 CPU branches | Not confirmed built and booted in the available record |
| LSE atomics config | Committed to CPU-software branch | Generated config/build must be checked |
| CFQ + MQ deadline config | Committed to CPU-software branch | Scheduler Kconfig/runtime behavior requires validation |
| CPU-software workflow repair | Committed | Latest run outcome must be checked separately |
| ARM64 errata experiment | Separate branch only | Not validated; do not merge |
| MEYS-V9.2 scheduler Kconfig redesign | Separate branch | Not validated against CPU-software branch |
| MEYS-6.18 source line | Separate kernel line | Not part of V9.2 integration |

## 10. References

- Build #6 baseline: https://github.com/mmm13921/fleur-overclock/commit/164230d863b926a826efee162f9d80ee0286ee99
- CPU-software branch: https://github.com/mmm13921/fleur-overclock/tree/test/meys-v9.2-cpu-software
- ARM64 errata experiment: https://github.com/mmm13921/fleur-overclock/tree/test/meys-v9.2-arm64-backports
- CPU-effective branch: https://github.com/mmm13921/fleur-overclock/tree/test/meys-v9.2-cpu-effective
- MEYS-V9.2 branch: https://github.com/mmm13921/fleur-overclock/tree/MEYS-V9.2
- MEYS-6.18 branch: https://github.com/mmm13921/fleur-overclock/tree/MEYS-6.18
- Linux CPUFreq documentation: https://docs.kernel.org/admin-guide/pm/cpufreq.html
- ARM DCZID_EL0 register reference: https://support.arm.com/documentation/ddi0601/2024-06/AArch64-Registers/DCZID-EL0--Data-Cache-Zero-ID-Register?lang=en

---
This document is an evidence-based inventory of the branches and commits inspected for this audit. It is not a claim that every historical commit in every divergent branch has been individually reviewed line by line. In particular, imported Linux 6.18 source history and unverified errata experiments remain clearly separated from the V9.2 integration changes.
