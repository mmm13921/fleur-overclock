# MEYS V9.2 — project overview

**Device:** Redmi Note 11S 4G (`fleur`), MediaTek MT6781 / Helio G96  
**Kernel family:** Linux 4.19.325  
**Current boot-confirmed baseline:** `test/meys-v9.2-cpu-software` at `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`  
**User validation:** boot successful, confirmed 2026-12-25.

## Current baseline

- GitHub Actions: [run 51814186325](`https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325`) — completed successfully.
- Flashable package: [AnyKernel3 artifact 17859822303](`https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17859822303`).
- ZIP: `MEYS.V9.2-AnyKernel3.zip`.
- SHA-256: `5d2755dfe6f17713d6635df1e20389213290d3dbe561cd90b255e3608d93ebf5`.
- Compiler/linker: Clang 24 / LLD 24; ThinLTO.
- Device boot: confirmed by the user for this exact branch head and build.

This commit is the default starting point for the next V9.2 change. Do not silently reset the baseline to the earlier `164230d` CPU-effective build.

## V9.2 scope

The currently boot-confirmed CPU-software line includes the following evidenced changes:

1. ARM64 `clear_page()` checks `DCZID_EL0.DZP`. It retains the `DC ZVA` path when permitted and uses ordinary pair stores when DC ZVA is prohibited.
2. `CONFIG_ARM64_LSE_ATOMICS=y` is explicitly enabled in `fleur_defconfig`.
3. The tested build configuration includes `CONFIG_DEFAULT_CFQ=y` and `CONFIG_MQ_IOSCHED_DEADLINE=y`.
4. The build configuration enables `CONFIG_CPU_FREQ_GOV_SUGOV_EXT=y`, `CONFIG_NR_CPUS=8`, `CONFIG_LTO_CLANG=y`, and `CONFIG_THINLTO=y`.
5. The CI workflow builds with Clang 24 / LLD 24, checks the expected configuration, builds `Image.gz-dtb`, packages AnyKernel3 and uploads the ZIP and checksum.
6. In this isolated CPU-software experiment, the workflow explicitly verifies that WALT, WALT governor, HMP, HMP_PLUS and VSMT are not enabled.

These points describe the exact boot-confirmed CPU-software branch. They do not mean every separate V9.2 experiment has been merged into it.

## Navigation

- [Detailed change log](CHANGELOG.md)
- [Build configuration and CI checks](BUILD-CONFIG.md)
- [Separate experimental tracks and their status](EXPERIMENTAL-TRACKS.md)
- [Repository-wide branch audit](../repository-audit/branch-deltas.md)
- [Full first-build-to-current Git ledger](../ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md)

## Baseline policy

- New V9.2 work starts from `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`.
- Every kernel-source change must be committed before a new Actions build.
- A successful build, a flashable ZIP, a successful boot and runtime validation are separate evidence levels.
- Do not merge an independent experimental branch into this baseline without source review, build validation and explicit boot confirmation.
- Keep thermal/LVTS protections and the device's required Fleux filesystem/modem defaults intact.
