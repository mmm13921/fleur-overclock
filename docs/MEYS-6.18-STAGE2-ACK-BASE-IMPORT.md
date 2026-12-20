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


## Implementation record — 2026-12-20

### Immutable source identities

- ACK tag: `android17-6.18-2026-12_r3`
- ACK commit: `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`
- ACK tree: `d1ac4ee6415db0f7da02a88d9082858e41a6201b`
- Annotated tag object: `1ac894c7a48da71752dfdb26c0a9bc25a1d8fd5a`
- Kernel manifest repository: `https://android.googlesource.com/kernel/manifest`
- Manifest branch: `common-android17-6.18`
- Pinned manifest commit: `46a1a5274ff0b40419952c861a8958bba5f28cfc`
- Manifest `default.xml` blob: `36a7fcc4482efec1c8b326d17601b22639b9d5a2`
- Manifest selects `kernel/build` at `build/kernel`, linking Kleaf's `bazel.sh` to `tools/bazel`, and the common kernel at `common`. The local manifest override pins only `common` to the immutable r3 tag; all other projects are resolved from the pinned manifest and their exact revisions are captured in `repo manifest -r` output.

### Source-side files committed

1. `ci/ack-r3-local-manifest.xml` — pins the common kernel project to the exact r3 tag.
2. `scripts/verify-ack-r3-import.sh` — verifies the checked-out common commit and tree, manifest commit, Kleaf wrapper, build source and ARM64 GKI defconfig; records exact identities and exports a resolved manifest.
3. `.github/workflows/meys-6.18-stage2-ack-import.yml` — retrieves the ACK/manifest workspace in GitHub Actions, checks immutable identities, queries the ARM64 Kleaf distribution target, and offers an optional resource-intensive clean baseline build.

### Important source-layout decision

The upstream ACK tree is **not copied over or committed on top of the existing Fleux/MEYS 4.19 tree**. The workflow checks it out into a separate `ack-r3-workspace/` directory on the runner. This avoids destructive overlay, duplicate full kernel history, and GitHub repository-size/large-file problems. The MEYS branch retains the original 4.19 reference tree and the exact import recipe. The complete ACK source is materialized in the isolated build workspace when the workflow runs; it is not yet a persistent second source tree inside the GitHub branch.

### Current execution status

- [x] Record the existing MEYS-6.18 branch HEAD before Stage 2 implementation: `48b53721cda29f1a5e7a01ccebb85ffc92c663eb`.
- [x] Pin the exact ACK r3 commit and expected Git tree.
- [x] Pin the kernel manifest repository commit and local override for the common source tag.
- [x] Add an import-verification script.
- [x] Add a workflow to sync and verify the source and Kleaf target.
- [ ] Execute the import workflow and confirm the complete checkout.
- [ ] Capture the resolved manifest and all actual toolchain/build-project revisions.
- [ ] Run the clean `//common:kernel_aarch64_dist` build and retain its logs/artifacts.
- [ ] Confirm the baseline build is reproducible.

**Stage 2 is in progress, not complete.** The source import/build workflow has been committed, but no successful source sync or baseline build is claimed until GitHub Actions reports it. The optional build input defaults to false for the first pass; the first run validates the pinned source checkout and Kleaf target before spending time/resources on a full build.

### References

- Official Android 17 / 6.18 r3 release and SHA: https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds
- Pinned kernel manifest branch and project layout: https://android.googlesource.com/kernel/manifest/+/refs/heads/common-android17-6.18/default.xml
- Official kernel build instructions: https://source.android.com/docs/setup/build/building-kernels
