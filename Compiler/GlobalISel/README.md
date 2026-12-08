# GlobalISel

## Purpose

GlobalISel is LLVM's instruction-selection pipeline. It lowers LLVM IR into machine-specific intermediate representations and ultimately selects target AArch64 instructions. GlobalISel replaces the SelectionDAG instruction-selection path; the two paths should not be treated as complementary passes that run together.

## MEYS Status

- An independent experiment was performed on branch `test/meys-v8.2-globalisel`.
- GitHub Actions run `48133199367` completed successfully.
- Strict AArch64 tests for Cortex-A55 and Cortex-A76 passed with `-O0`, `-fglobal-isel`, and `-global-isel-abort=1`.
- A full kernel build with `-fglobal-isel` also succeeded, while ThinLTO and Machine Outliner were retained.
- This experiment was based on V8.2. It is not the same as the V8.3 baseline; porting it to V8.3 must be performed in a separate build.

## Important Note About Fallback

The strict test disables fallback and checks GlobalISel support for specific probes. The full kernel build allows fallback for unsupported operations. Therefore, a successful full build does not mean that all kernel code was generated exclusively by GlobalISel.

## Runtime Status and Limitations

- The audit checks compiler capability, not runtime speed or stability.
- No performance gain, latency reduction, or power-efficiency improvement has been established.
- Device boot and runtime testing must be confirmed separately.

## Build Reference

- GitHub Actions: https://github.com/mmm13921/fleur-overclock/actions/runs/48133199367
- Branch: `test/meys-v8.2-globalisel`
- Commit: `ef459d648194d2ea3cb68413742fa7fde9eeab1e`
