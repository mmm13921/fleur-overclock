# MEYS 6.18 Stage 2 — ACK Base Import and Build-System Preparation

## Objective

Prepare a clean, reproducible Android 17 GKI/ACK 6.18 baseline before any MT6781 vendor-driver porting.

## Immutable source baseline

- Repository: `https://android.googlesource.com/kernel/common`
- Tag: `android17-6.18-2026-12_r3`
- Tag object: `1ac894c7a48da71752dfdb26c0a9bc25a1d8fd5a`
- Commit: `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`
- Release version: Android 17 / Linux 6.18.39
- Official release list: https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds

Do not substitute r1/r2, kernel.org vanilla 6.18, or a mixture of files from unrelated ACK tags.

## Non-destructive source layout

The existing Fleux/MEYS 4.19 tree on `MEYS-6.18` is the reference source and must remain recoverable. The ACK source must be imported as a separate clean tree or isolated base branch. Never overlay the ACK tree onto the 4.19 vendor tree in place.

## Work sequence

1. Capture current branch HEAD and full tree identity before importing.
2. Retrieve the exact r3 ACK tag and verify the resolved commit equals `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`.
3. Import the complete ACK source tree without MT6781 modifications.
4. Import/use the matching Kleaf build definitions and manifest/toolchain revisions from the same source release.
5. Record all revisions, toolchain identities, source checksums and import method.
6. Run the clean baseline GKI build through the official Kleaf target and preserve complete logs and artifacts.
7. Do not start MT6781 driver integration until the clean baseline's build result is known.

## Acceptance criteria

- [ ] Complete ACK r3 source tree is present and verifiable.
- [ ] Fleux/MEYS 4.19 source remains intact and independently recoverable.
- [ ] Kleaf/Bazel files and build manifest are pinned to the same release.
- [ ] Source tag and commit identities are verified.
- [ ] Clean baseline build has been run; outcome and logs are recorded.
- [ ] No vendor driver, DTS or scheduler patches have been mixed into the clean baseline.

A successful build is not presumed. If build fails, fix the build environment or source-import problem before porting device code.

## Explicit exclusions

This stage does not claim MT6781 support, fleur bootability, device-specific DTB/DTBO correctness, module KMI compatibility, or a flashable kernel. Those are later integration and validation stages.

## Reference documentation

- ACK source model and compatibility: https://source.android.com/docs/core/architecture/kernel/android-common
- Android 17 / 6.18 release builds: https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds
- Kleaf: https://android.googlesource.com/kernel/build/+/refs/heads/main-kernel-2026/kleaf/docs/kleaf.md
