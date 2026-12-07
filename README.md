# MEYS Kernel — Redmi Note 11S 4G (fleur)

Custom Fleux-based kernel project for MediaTek MT6781 / Helio G96.

## Latest experimental track — MEYS V8.0 / Android BPF

- BPF implementation archive: [BPF/](BPF/README.md)
- Successful BPF kernel build: [run 47862582480](https://github.com/mmm13921/fleur-overclock/actions/runs/47862582480)
- BPF source commit: `67e2b37ae73fb5ead84d37d1899e92124d22c2c8`
- V8.0 build branch: `feature/meys-v8.0-bpf`
- V8.0 workflow: [build-meys-v8.0.yml](.github/workflows/build-meys-v8.0.yml)
- V8.0 is a fresh compile based on the successful BPF-enabled V7.9 commit. Build/boot/runtime evidence must be tracked separately.

The BPF kernel integration enables and audits supported Linux 4.19 BPF features. Android userspace components (bpfloader, ELF objects, bpffs setup and SELinux policy) remain ROM-side and require runtime validation.

## Project knowledge

- [Current project state](knowledge/current-state.md)
- [Knowledge index](knowledge/README.md)
- [Build baselines](knowledge/build-baselines.md)
- [Build history](knowledge/history.md)
- [Mandatory preflight](knowledge/preflight.md)
- [Documentation index](docs/README.md)
- [Virtual-core design, patch snapshot and validation](virtual-core/README.md)
- [VSMT software scheduler design and validation](VSMT/README.md)
- [Patch archive](patches/README.md)
- [Persistent debug archive](debug/README.md)

## Project rules

- Every kernel patch/change must be committed and followed by an experimental GitHub Actions build.
- Keep source audit, compile, packaging, artifact upload, device boot and runtime validation as separate evidence levels.
- Preserve rollback points; never promote an experimental build without explicit user confirmation.
- Preserve existing filesystem, Project ID, FUSE, modem, scheduler, WALT/HMP/EEVDF and GPU layers unless requested.
- Current source reference: Fleux. **Based on Fleux** — https://github.com/daliboss/Fleux.

## Device

- Redmi Note 11S 4G / `fleur`; MediaTek MT6781 / Helio G96.
- HyperOS 1 / Android 13; Linux 4.19.325 kernel family.
