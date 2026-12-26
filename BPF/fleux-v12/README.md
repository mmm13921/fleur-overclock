# MEYS BPF integration kit

This directory contains the MEYS-maintained BPF hand-off package for the V12 / Linux 4.19.325 ARM64 kernel source line.

## Base reference

- Upstream source repository: https://gitlab.com/daliboss/fleux
- Source revision recorded by the MEYS V12 build pipeline: `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9`
- Existing BPF integration record: [source commit](https://github.com/mmm13921/fleur-overclock/commit/67e2b37ae73fb5ead84d37d1899e92124d22c2c8)

## Package contents

- `0001-fleux-v12-skmsg-proto-init.patch`: narrow `net/core/skmsg.c` compatibility hunk for the BPF stream-parser path.
- `bpf.config`: Android-oriented BPF Kconfig fragment.
- `apply-and-check.sh`: guarded helper to apply the source hunk, merge the config fragment, run `olddefconfig`, and audit required options.

## Scope

The pinned upstream V12 source already contains the Linux 4.19 BPF core implementation. This package does **not** transplant a newer BPF core. It enables the existing 4.19 BPF facilities and carries the small stream-parser source compatibility adjustment used by the MEYS integration.

The config fragment covers BPF syscall, cgroup BPF, ARM64 JIT, perf/kprobe/BPF events, stream parser, traffic classifier/action, UDP diagnostics, and unprivileged-BPF default-off. BPFILTER remains disabled.

Android userspace components are not included: `bpfloader`, BPF ELF objects, bpffs init/mount/pinning, and SELinux policy remain ROM-side work. BTF/CO-RE and BPF LSM are not claimed.

## Usage

Copy this directory to a location accessible from the clean V12 kernel source tree, create the kernel output directory and its initial `.config`, then run:

```sh
/path/to/fleux-v12/apply-and-check.sh /path/to/fleux-v12/source /path/to/kernel-output
```

The helper is deliberately guarded. It skips the patch if the initialized declaration is already present and refuses to force a patch when the source context differs. If `git apply --check` fails, inspect `sk_psock_init()` in the exact source revision instead of using `--reject` or forcing the patch.

## Validation status

The config and patch package have been committed to this repository. The patch has **not** been checked against a freshly fetched copy of the exact pinned upstream V12 source revision, and this package has not been independently compiled from a clean V12 checkout. The recipient must run the helper, inspect the final `.config`, compile, and test Android BPF runtime on the target ROM before treating it as validated.

This directory is intentionally isolated from MEYS scheduler, EEVDF, filesystem, GPU, modem, and other unrelated changes.
