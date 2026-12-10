# MEYS BOLT PROFILE BASE profile collection

This build is a **BOLT profile base**, not yet a BOLT-optimized kernel. It keeps the V8.8 scheduler, HMP/EAS, GPU, filesystem, modem and compiler changes. The only link-stage addition is retained ELF relocation metadata (`--emit-relocs`); the flashable kernel image is not rewritten by BOLT in this stage.

## Required sequence

1. Build and flash the MEYS BOLT PROFILE BASE Profile Base AnyKernel3 ZIP.
2. Confirm the device boots and keep the exact build's `vmlinux-bolt-profile-base.elf.gz` artifact.
3. On the device, collect a representative kernel workload profile. If the device's `perf` supports kernel sampling, run this from a root shell while reproducing normal use / COD Mobile:
   ```sh
   perf record -a -e cycles:k -F 99 -g -o /sdcard/Download/MEYS-BOLT-PROFILE-perf.data -- sleep 600
   ```
   The command records kernel-mode cycle samples for ten minutes. Run the workload during that interval. If kernel-mode sampling is denied or unsupported, do not substitute a userspace-only profile.
4. Provide both `MEYS-BOLT-PROFILE-perf.data` and the matching `vmlinux-bolt-profile-base.elf.gz`. The build ID must match.
5. Convert the sample-only profile with `perf2bolt -ba` and inspect coverage before any BOLT rewrite. A profile with branch-stack data is preferable when the device PMU supports it.

## Safety boundary

BOLT changes post-link code layout. This profile-base build does **not** apply BOLT to the flashable image. The Android arm64 image regeneration and boot validation path must be separately verified before producing an optimized ZIP. Never use a profile from another kernel build or another device state.
