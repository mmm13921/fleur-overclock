# Fleux V12 BPF integration kit

This directory contains the BPF hand-off package for the original Fleux V12 / Linux 4.19.325 source line.

## Base

- Kernel family: Fleux V12, Linux 4.19.325, ARM64
- Expected source revision recorded by the MEYS build pipeline: `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9`
- Existing implementation reference: [BPF integration commit](https://github.com/mmm13921/fleur-overclock/commit/67e2b37ae73fb5ead84d37d1899e92124d22c2c8)

## Files

- `0001-fleux-v12-skmsg-proto-init.patch`: the narrow `net/core/skmsg.c` compatibility change used by the BPF stream-parser path.
- `bpf.config`: Kconfig fragment for the Android-compatible BPF baseline.
- `apply-and-check.sh`: applies the source patch (if applicable), merges the config fragment, and checks the resulting configuration.

## Important scope clarification

Fleux V12 already contains the Linux 4.19 BPF core implementation. This package does **not** transplant a newer BPF core from a newer Linux release. It enables the existing 4.19 BPF facilities and carries the small stream-parser source compatibility fix used in the MEYS integration.

The selected options cover BPF syscall, cgroup BPF, ARM64 JIT, perf/kprobe/BPF events, stream parser, traffic classifier/action and UDP diagnostics. Unprivileged BPF is disabled by default and BPFILTER is disabled.

This package does not provide Android userspace `bpfloader`, BPF ELF objects, bpffs init/mount rules, or SELinux policy. BTF/CO-RE and BPF LSM are not claimed.

## Apply

From the root of a clean Fleux V12 source tree:

```sh
git apply --check /path/to/fleux-v12/0001-fleux-v12-skmsg-proto-init.patch
git apply /path/to/fleux-v12/0001-fleux-v12-skmsg-proto-init.patch
```

If the patch does not apply cleanly, do not use `--reject` or force it. Check whether the target tree already contains the equivalent `prot` declaration/fix. Then merge `bpf.config` into the build configuration using the project's normal `merge_config.sh` flow and run `olddefconfig`.

## Validation

A successful `git apply --check` and Kconfig audit do not prove Android runtime compatibility. Build the kernel, inspect the final `.config`, and test the ROM's BPF loader, ELF objects, bpffs and SELinux policy on-device.

The patch has been separated from MEYS scheduler, EEVDF, filesystem, GPU and modem changes so it can be reviewed independently.
