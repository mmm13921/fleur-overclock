# Android eBPF support — MEYS V7.9

## Scope

This build enables the native Linux 4.19 eBPF implementation already present in Fleux V12. It does not import a newer kernel's BPF core or replace the verifier/JIT. The build patch is configuration-focused and keeps the existing kernel source and ABI baseline intact. The ARM64 JIT-only setting follows Android's 4.19 conditional requirements.

## Enabled capabilities

- BPF syscall, maps, verifier and program loading
- cgroup-attached eBPF programs
- ARM64 eBPF JIT and JIT-only execution, matching the Android 4.19 ARM64 conditional config
- BPF traffic classifier/action support (`NET_CLS_BPF`, `NET_CLS_ACT`)
- BPF perf-event and kprobe tracing
- BPF stream parser support
- Android network-accounting prerequisites: BPF netfilter match and UDP socket diagnostics
- Unprivileged BPF disabled by default

The build fails if any required option is removed by Kconfig dependency resolution or if the expected native BPF source files are missing.

## Deliberately not enabled

- BPFILTER: remains disabled; Android's BPF loader does not require the userspace bpfilter daemon
- BPF LSM: not needed for Android's standard BPF loader and would expand the security-hook surface
- BTF/CO-RE compatibility: this 4.19 vendor kernel is not being represented as a modern CO-RE kernel
- Userspace `bpfloader`, `libbpf_android`, system image objects under `/system/etc/bpf`, and SELinux policy: these belong to the ROM, not the kernel AnyKernel ZIP

## ROM boot relevance

eBPF is not a universal prerequisite for the kernel to boot Android. It is required by Android services and network accounting on ROMs that use the eBPF framework. A kernel-side config alone cannot guarantee ROM boot: the ROM must also contain compatible BPF ELF objects, loader, filesystem pinning setup, and SELinux rules.

## Device validation

After flashing and booting, inspect:

```sh
zcat /proc/config.gz | grep -E 'CONFIG_(BPF|CGROUP_BPF|BPF_SYSCALL|BPF_JIT|BPF_EVENTS|NETFILTER_XT_MATCH_BPF|INET_UDP_DIAG)'
ls -ld /sys/fs/bpf
dmesg | grep -iE 'bpf|ebpf'
```

On Android, inspect `logcat -b all | grep -i bpf` for loader/verifier errors. Successful compilation and config audit do not prove that a particular ROM's BPF objects load successfully; that requires a real boot with that ROM.


## MEYS V8.0 build

This document is included in the MEYS V8.0 AnyKernel3 package. The V8.0 workflow publishes its verified ZIP as the repository's latest release only after the build and artifact checks pass.
