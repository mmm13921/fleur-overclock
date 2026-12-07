# MEYS V8.1 ThinLTO experiment

The Fleux V12 Linux 4.19.325 source already contains the Clang LTO/ThinLTO Kconfig and Kbuild implementation. This test enables the existing implementation rather than adding duplicate or incompatible LTO code.

- CONFIG_ARCH_SUPPORTS_LTO_CLANG and CONFIG_ARCH_SUPPORTS_THINLTO are selected by ARM64.
- CONFIG_LTO_CLANG selects the LLVM bitcode compilation path.
- CONFIG_THINLTO selects -flto=thin and the LLD ThinLTO cache.
- Build is pinned to Clang/LLD 23.1.7.
- FTRACE_MCOUNT_RECORD, KASAN and linker compatibility constraints are enforced by Kconfig.
- The MT6781 GPU PLL object remains excluded from the experimental global CPU tuning flags.

Acceptance requires successful final vmlinux/Image link, module link where applicable, a valid packaged AnyKernel3 ZIP, and device boot validation. This experiment does not claim a performance gain before matched on-device measurements.
