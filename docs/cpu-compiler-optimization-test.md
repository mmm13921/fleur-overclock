# MEYS V8.1 CPU compiler optimization experiment

This is an experimental compiler-only profile based on the successful MEYS V8.1 A55 test run.

## Enabled for this test

- LLVM/Clang 23.1.7, unchanged and checksum-pinned.
- `-O3` override for kernel C translation units.
- `-mtune=cortex-a55` for the tested A55-oriented build.
- Explicitly disabled loop and SLP vectorization to avoid compiler-generated SIMD in arbitrary kernel code.
- The normal LLVM backend register allocation, instruction scheduling, inlining, and loop optimization passes selected by `-O3`.
- MT6781 GPU PLL object is excluded from all experimental flags so its verified DDS/posdiv signature remains unchanged for the GPU image patcher.
- No `-mcpu` or `-march` change; the ARM64 ISA baseline remains unchanged.

## Not enabled

- A55 and A76 tuning cannot both be selected globally for the same shared translation unit. The A76-tuned build remains a separate, previously boot-tested comparison. A true per-core implementation would need carefully designed runtime dispatch for selected hot functions, not two conflicting global flags.
- Full LTO and ThinLTO are not enabled. The Linux 4.19 build tree used by this kernel does not expose the modern Clang LTO Kbuild/Kconfig integration; adding `-flto` alone is not a valid kernel LTO port.
- AutoFDO/PGO/Propeller are not enabled because there is no device-derived training profile or verified 4.19 integration.
- No global forced vectorization, machine-outliner, or undocumented LLVM internal flags are added.

## Validation

A successful build only proves compilation and packaging. It does not prove a performance gain. Compare against the boot-tested A55 and A76 images at matched frequency, workload, thermal state, and power mode. Record IPC, cycles, throughput, latency, temperature, and battery/power. Keep this branch experimental until stability and repeatable benchmark gains are demonstrated.
