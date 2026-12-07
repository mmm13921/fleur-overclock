# BPF — Android eBPF integration for MEYS

## Current implementation

The BPF work was integrated into the Fleux V12 / Linux 4.19.325 kernel build pipeline on branch `feature/android-bpf-v7.9`.

- Successful Actions run: [47862582480](https://github.com/mmm13921/fleur-overclock/actions/runs/47862582480)
- Source commit: [67e2b37ae73fb5ead84d37d1899e92124d22c2c8](https://github.com/mmm13921/fleur-overclock/commit/67e2b37ae73fb5ead84d37d1899e92124d22c2c8)
- Build label: `MEYS V7.9`
- Artifact: `MEYS-V7.9` (contains AnyKernel3 ZIP, kernel image/config, manifest and audits)
- Build result: `success`; BPF config audit: `result=PASS`
- Device boot and Android runtime BPF validation: **not yet confirmed**

## Kernel-side scope

The patcher enables and audits the Linux BPF options supported by this 4.19 tree, including BPF syscall, cgroup BPF, ARM64 JIT, BPF events, kprobe events, stream parser, classifier/action integration and related networking hooks. Unprivileged BPF is disabled by default. `BPFILTER` is explicitly disabled because Android's BPF loader path is userspace-driven.

A compatibility fix declares the protocol pointer locally in `sk_psock_init()` before the existing `saved_destroy` use. The patcher checks its source anchor before applying the edit.

## Android userspace boundary

Kernel support does not provide the complete Android BPF stack by itself. ROM-side components remain separate:
- Android `bpfloader` and its init integration
- BPF ELF objects and their version/ABI compatibility
- bpffs mounting and pinning
- SELinux policy and permissions for BPF maps/programs
- Runtime verification on the target ROM

BTF/CO-RE and BPF LSM support are not claimed by this work.

## Source files

- [Kernel patcher snapshot](apply_android_bpf.py)
- [Technical notes](android-ebpf.md)

## V8.0 continuation

The next clean build branch is `feature/meys-v8.0-bpf`, based on the successful BPF commit above. Its requested public version is exactly `MEYS V8.0`. V8.0 remains a build candidate until its compile, AnyKernel packaging and artifact upload are verified; device boot/runtime status must be recorded separately.

## Evidence rule

A passing source audit and successful CI build establish kernel-side integration and packaging only. They do not prove device boot, Android BPF loader compatibility, or runtime operation.
