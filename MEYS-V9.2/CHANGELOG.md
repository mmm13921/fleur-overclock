# MEYS V9.2 — detailed change log

This log describes the changes that are evidenced in the boot-confirmed CPU-software line. Independent experiments are listed separately in [EXPERIMENTAL-TRACKS.md](EXPERIMENTAL-TRACKS.md).

## Baseline inherited from the earlier V9.2 CPU-effective build

- Earlier user-confirmed reference: `test/meys-v9.2-cpu-effective`, commit `164230d863b926a826efee162f9d80ee0286ee99`.
- That older boot confirmation remains a historical milestone. The current baseline is the newer CPU-software commit listed below.

## Changes after the earlier CPU-effective reference

Comparison: `164230d863b926a826efee162f9d80ee0286ee99` → `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`.

- The branch is 10 commits ahead and 0 commits behind the earlier CPU-effective reference.
- The GitHub compare result identifies three changed paths:
  - `.github/workflows/meys-v92-build.yml`: +4 / -1 lines.
  - `arch/arm64/configs/fleur_defconfig`: +3 lines.
  - `arch/arm64/lib/clear_page.S`: +16 / -1 lines.

### `arch/arm64/lib/clear_page.S`

- Read `DCZID_EL0`.
- Test bit 4 (`DZP`) to determine whether `DC ZVA` is prohibited.
- If allowed, retain the cache-line zeroing loop using `DC ZVA` and the block size reported by `DCZID_EL0`.
- If prohibited, clear the page using ordinary `STNP` pair stores in 64-byte chunks.
- This is a safe fallback/correctness path. It is not claimed as a measured FPS or throughput improvement.

### `arch/arm64/configs/fleur_defconfig`

The CPU-software branch explicitly adds:

- `CONFIG_ARM64_LSE_ATOMICS=y`
- `CONFIG_DEFAULT_CFQ=y`
- `CONFIG_MQ_IOSCHED_DEADLINE=y`

The branch's resulting configuration also verifies the expected existing settings for eight CPUs, SUGOV_EXT and ThinLTO.

### `.github/workflows/meys-v92-build.yml`

- Includes the isolated CPU-software branch in the V9.2 build trigger.
- Checks the expected V9.2 config values before compiling.
- Builds the ARM64 `Image.gz-dtb` with Clang 24 / LLD 24 and ThinLTO.
- Packages the image into a flashable AnyKernel3 ZIP based on the project's V8.8 installer base.
- Validates the ZIP and uploads the package and SHA-256 checksum as Actions artifacts.
- Explicitly checks that WALT, WALT governor, HMP, HMP_PLUS and VSMT are not enabled in this experiment.

## Current boot-confirmed point

- Branch: `test/meys-v9.2-cpu-software`
- Commit: `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`
- Actions run: [51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325)
- Artifact: [17859822303](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17859822303)
- ZIP SHA-256: `5d2755dfe6f17713d6635df1e20389213290d3dbe561cd90b255e3608d93ebf5`
- Status: CI success, AnyKernel3 package produced, and device boot explicitly confirmed by the user.

