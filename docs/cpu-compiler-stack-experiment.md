# MEYS V8.2 ThinLTO clean rebuild

This is a clean rebuild of the previously successful MEYS V8.1 ThinLTO profile, relabeled MEYS V8.2. The pinned Fleux V12 source, LLVM/Clang 23.1.7 toolchain, -O3 compiler profile, ThinLTO settings, SUGOV_EXT integration and GPU PLL exclusions are retained unchanged. Generic kernel C code continues to exclude auto-vectorization/SLP vectorization.

## Compiler profile
- LLVM/Clang 23.1.7, checksum-pinned.
- `-O3 -mtune=cortex-a76`; no `-mcpu` or `-march` override.
- LLVM's normal O3 optimization pipeline: inlining, loop transforms, instruction selection/scheduling, and register allocation.
- Automatic vectorization disabled for generic kernel code to avoid compiler-generated SIMD in contexts that may not be SIMD-safe.
- GPU PLL object keeps baseline compiler options.

## Four requested technologies: actual status

The CI audit probes compiler support and the kernel tree separately. Compiler flag acceptance is not equivalent to a working kernel integration.

- **LTO / ThinLTO:** Clang may emit ThinLTO bitcode, but this 4.19 tree must have matching Kbuild, Kconfig, linker, module and final Image integration before it can safely be enabled. The audit reports whether integration hooks are present. No bare `-flto` is injected into the kernel build.
- **PGO:** Clang instrumentation support is probed. A valid kernel profile must be collected by booting an instrumented kernel under representative CPU/game workloads and merging the resulting profile with the same compiler/build. No fabricated or generic profile is used.
- **BOLT:** Tool availability is checked. A matching linked kernel ELF with symbols plus representative perf sampling data is required; the stripped/compressed AnyKernel payload is not a suitable direct BOLT input.
- **MLGO:** Backend option availability and model presence are checked. MLGO is not activated without a compatible trained model and matching LLVM build.

## Other optimization coverage
The experiment uses Clang O3's supported loop/inlining/backend optimization pipeline and A76 instruction scheduling model. No undocumented LLVM switches, unsafe ISA extensions, forced SIMD, or speculative kernel-wide flags are added. Further candidates such as Propeller/AutoFDO, machine outlining, and per-function A55/A76 dispatch require independent compatibility and performance validation.

## Acceptance criteria
A successful build proves compilation and packaging only. Boot and repeatable on-device testing are required. Compare against the boot-tested A55 image at matched frequency, workload, thermal state and power mode; record cycles, IPC, throughput, latency, temperature and power. Keep this branch experimental until gains are reproducible.

Packaging note: compiler-stack test artifacts are packaged independently of optional SUGOV EXT audit reports; those reports are not required by this compiler-only test profile.
