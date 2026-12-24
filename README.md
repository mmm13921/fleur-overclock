# MEYS V9.0 Kernel

**MEYS V9.0** is an independent, device-focused Android kernel project for:

- Redmi Note 11S 4G — `fleur`
- POCO M4 Pro 4G — `fleur` family variants where device configuration is compatible
- SoC: MediaTek MT6781 / Helio G96
- Kernel base: Linux 4.19.325

## Project status

The `meys-v9` branch contains the imported kernel source and the MEYS V9.0 integration work. The current integration includes scheduler, EEVDF, CPU capacity-margin, Android eBPF compatibility, and build-configuration work. These changes are still being validated against the target source tree.

A source audit passing does not mean that the kernel has compiled or booted. The latest build attempt stopped in the MediaTek unified-power/energy-model headers; the compile issue is being investigated.

## Design direction

- Keep the kernel device-specific and preserve the MT6781 hardware stack.
- Use the Fleux EAS implementation as the scheduler baseline while removing HMP, Hybrid, VSMT, and WALT paths as requested.
- Keep CPU capacity and scheduler tunables functional rather than exposing placeholder sysfs values.
- Preserve the existing GPU, display, touch, storage, modem, and power-management integration unless a change is explicitly required and validated.
- Support separate Clang/LLVM and GCC AArch64 build paths; LLVM-only flags are isolated from GCC.
- Default optimization level is `-O3`; select `MEYS_OPT_LEVEL=2` or `3` at build time.
- LLVM ThinLTO is the primary tested LTO path. GCC builds use the kernel's non-Clang LTO configuration; Clang ThinLTO and GCC compilation are separate build modes, not simultaneous compilers for one object.
- LLVM GlobalISel is an opt-in experiment (`MEYS_ENABLE_GLOBAL_ISEL=1`), not enabled by default because this LLVM/AArch64 optimized-build combination reports incomplete support.
- Instruction scheduling and code-generation tuning use each compiler's native passes. Dead-code elimination is provided by the normal `-O3` optimization pipeline rather than a fabricated standalone flag.
- Validate both toolchains through dedicated GitHub Actions builds before treating either path as release-ready.

## Build

The source is built through GitHub Actions using the `fleur_defconfig` configuration. Build results and validation reports are published with the corresponding workflow run.

## Source provenance and licensing

This branch imports the Fleux V15 kernel source as its upstream starting point. MEYS-specific changes are maintained as separate commits in this repository. Original copyright notices, license texts, and required source attribution remain part of the source tree.

The kernel is distributed under the licenses stated in `COPYING` and the individual source files.


## EEVDF backport status

Stage 1 adds Linux 6.6-based virtual-time accounting and entity eligibility groundwork. Stage 2 adds bounded virtual-lag tracking and weight-change accounting for fairness, including use of the sched_entity Android KABI reserves. CFS task selection remains active until the later EEVDF core stage is implemented and boot-tested. Each stage is built and boot-tested independently before it is merged into the MEYS V9.1 main branch.
