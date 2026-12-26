# MEYS Kernel

**A custom Android kernel project for the Redmi Note 11S 4G (`fleur`)**

MEYS is a device-focused kernel engineering project for the MediaTek MT6781 platform. Its development emphasizes reproducible builds, traceable source changes, controlled experimentation, and validation on physical hardware.

---

## Device platform

| Item | Specification |
|---|---|
| Device | Redmi Note 11S 4G |
| Device codename | `fleur` |
| SoC | MediaTek MT6781 |
| Commercial platform name | Helio G96 |
| CPU topology | 6× Cortex-A55 + 2× Cortex-A76 |
| Android baseline | Android 13 / HyperOS 1 |
| Kernel family | Linux 4.19 |

## Project objectives

- **Performance:** investigate CPU scheduling, memory management, and platform behavior with measurable tests.
- **Responsiveness:** prioritize predictable latency and consistent frame pacing under interactive workloads.
- **Stability:** preserve device-critical functionality and maintain known-good rollback points.
- **Reproducibility:** record every source change in Git and build from an identifiable commit.
- **Transparency:** distinguish compilation success from installation, boot, and runtime validation.

## Current development

The active development line is **MEYS V9.2**.

The repository maintains version-specific documentation and experimental work separately. Consult the [V9.2 documentation](MEYS-V9.2/README.md) for the current baseline, configuration, change history, and experiment status.

Useful project records:

- [V9.2 change log](MEYS-V9.2/CHANGELOG.md)
- [Build configuration and CI checks](MEYS-V9.2/BUILD-CONFIG.md)
- [Experimental development tracks](MEYS-V9.2/EXPERIMENTAL-TRACKS.md)
- [Repository directory map](REPOSITORY-MAP.md)
- [Build baselines](knowledge/build-baselines.md)
- [Build history](knowledge/history.md)

## Build and verification

Kernel changes follow a traceable workflow:

1. Inspect the target source and configuration.
2. Apply a focused change and commit it to Git.
3. Run the matching GitHub Actions workflow against that exact commit.
4. Compile the kernel and package a flashable **AnyKernel3 ZIP**.
5. Verify the uploaded artifact and record its checksum.
6. Test installation and boot on the target device.
7. Perform runtime checks before treating the change as validated.

A successful CI run proves that the configured build completed. It does **not** by itself prove that the ZIP installs, that the device boots, or that a feature works correctly at runtime.

[View GitHub Actions builds](https://github.com/mmm13921/fleur-overclock/actions)

## Engineering principles

- Every requested kernel modification must be committed and followed by a build.
- Build artifacts must be traceable to their exact source commit.
- Flashable ZIP packaging is required for a device-testable release.
- Experimental changes remain experimental until device validation is confirmed.
- Existing device-critical behavior—including storage, modem, thermal protection, and power-management paths—is preserved unless a change is explicitly requested and reviewed.
- Performance claims must be supported by measurements rather than configuration labels alone.
- Keep original diagnostic records intact; add corrections and status updates as separate records.

## Repository layout

This repository contains kernel development records, build automation, configuration references, test results, and project documentation. Start with the [repository map](REPOSITORY-MAP.md) to navigate the available material.

## Scope

MEYS targets the Redmi Note 11S 4G platform. Compatibility with other devices or chipsets is not implied. Experimental builds may contain regressions and should only be installed with a tested recovery and a known-good rollback package available.

## Source provenance and licensing

MEYS-specific code, documentation, build automation, configuration, and test records are maintained under the MEYS project identity. The kernel tree also contains inherited upstream and third-party material; its original authorship, copyright notices, licenses, and required attributions remain in force. See [SOURCE-PROVENANCE.md](SOURCE-PROVENANCE.md) for the recorded source origin and attribution policy.

---

**Project:** MEYS Kernel  
**Maintainer identity:** `meysamd51`  
**Target:** Redmi Note 11S 4G (`fleur`)  
**Platform:** MediaTek MT6781
