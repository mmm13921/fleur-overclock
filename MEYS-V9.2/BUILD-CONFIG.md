# MEYS V9.2 — build configuration and CI evidence

## Boot-confirmed source

- Branch: `test/meys-v9.2-cpu-software`
- Commit: `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`
- Workflow: [run 51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325)
- Artifact: [AnyKernel3 artifact 17859822303](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17859822303)
- Package SHA-256: `5d2755dfe6f17713d6635df1e20389213290d3dbe561cd90b255e3608d93ebf5`

## Toolchain and build

| Item | Verified value |
|---|---|
| Architecture | ARM64 |
| Compiler | Clang 24 |
| Linker | LLD 24 |
| LTO | Clang ThinLTO |
| Kernel image | `Image.gz-dtb` |
| Package | AnyKernel3 ZIP |
| Device target | `fleur` |
| Local version | `-MEYS-V9.2` |

## Configuration assertions in the workflow

| Kconfig symbol | Expected state |
|---|---|
| `CONFIG_NR_CPUS` | `8` |
| `CONFIG_ARM64_LSE_ATOMICS` | `y` |
| `CONFIG_CPU_FREQ_GOV_SUGOV_EXT` | `y` |
| `CONFIG_LTO_CLANG` | `y` |
| `CONFIG_THINLTO` | `y` |
| `CONFIG_DEFAULT_CFQ` | `y` |
| `CONFIG_MQ_IOSCHED_DEADLINE` | `y` |
| `CONFIG_SCHED_WALT` | not enabled in this experiment |
| `CONFIG_CPU_FREQ_GOV_WALT` | not enabled in this experiment |
| `CONFIG_SCHED_HMP` | not enabled in this experiment |
| `CONFIG_SCHED_HMP_PLUS` | not enabled in this experiment |
| `CONFIG_SCHED_VSMT` | not enabled in this experiment |

These are branch-specific configuration assertions. They must not be generalized to every MEYS branch or treated as proof that an independent scheduler redesign is present.

## Packaging

The workflow downloads the project's V8.8 AnyKernel3 base, replaces the kernel image, includes the generated `.config`, updates the installer display string to MEYS V9.2, writes a build manifest, validates installer scripts and ZIP contents, and uploads the ZIP plus checksum.

## Evidence levels

- Source commit: verified.
- CI workflow completion: verified successful.
- Kernel compilation: verified successful.
- AnyKernel3 packaging and upload: verified successful.
- Device boot: user-confirmed for this exact build.
- Long-term stability, game frame pacing, thermals and battery behavior: not established by the CI run or boot confirmation alone.
