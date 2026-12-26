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
- Use the existing EAS implementation as the scheduler baseline while removing HMP, Hybrid, VSMT, and WALT paths as requested.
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

The Linux 6.6-based EEVDF backport is being validated stage by stage on the Linux 4.19.325 / MT6781 target. Stage 1 introduced virtual-time accounting and eligibility; Stage 2 added bounded virtual-lag and weight-change accounting. Stage 3 adds virtual deadlines, an augmented vruntime-ordered red-black tree, earliest-eligible-deadline selection, deadline-aware wakeup preemption, and RUN_TO_PARITY. The Linux 4.19 augmented-rbtree API is used rather than copying the newer Linux 6.6 API. Stage 4 removes the legacy CFS latency/min-granularity/wakeup-granularity controls and the old period-based slice calculation. EEVDF request length is controlled by sched_base_slice (normalized default 750000 ns; range 0..4000000000 ns), exposed even when CONFIG_SCHED_DEBUG is disabled. HRTICK, wakeup buddy selection, and SCHED_OTHER RR interval now use EEVDF slice state. Later stages remain responsible for SMP/Android validation and performance testing. Each stage is built and boot-tested independently before merge into MEYS V9.1.
