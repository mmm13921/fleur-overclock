# MEYS 6.18 Stage 2 — ACK Base Import and Build-System Preparation

## Objective

Prepare and validate a clean, reproducible Android 17 GKI/ACK 6.18 baseline before any MT6781 vendor-driver porting.

## Immutable source baseline

- Repository: https://android.googlesource.com/kernel/common
- Tag: `android17-6.18-2026-12_r3`
- Annotated tag object: `1ac894c7a48da71752dfdb26c0a9bc25a1d8fd5a`
- Commit: `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`
- Git tree: `d1ac4ee6415db0f7da02a88d9082858e41a6201b`
- Release: Android 17 / Linux 6.18.39
- Official release list: https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds

Do not substitute r1/r2, kernel.org vanilla 6.18, or a mixture of files from unrelated ACK tags.

## Non-destructive source layout

The existing Fleux/MEYS 4.19 tree on `MEYS-6.18` remains the reference source and must stay recoverable. The ACK source is checked out into a separate clean `ack-r3-workspace/` on the Actions runner. It is not overlaid onto 4.19 and is not yet committed as a second full kernel tree in the GitHub branch. The branch stores the reproducible import recipe and audit records.

## Pinned manifest and build system

- Manifest repository: https://android.googlesource.com/kernel/manifest
- Manifest branch: `common-android17-6.18`
- Manifest commit: `46a1a5274ff0b40419952c861a8958bba5f28cfc`
- `default.xml` blob: `36a7fcc4482efec1c8b326d17601b22639b9d5a2`
- The manifest provides `kernel/build` at `build/kernel`, Kleaf/Bazel wrapper `tools/bazel`, and ACK source at `common`.
- Local manifest override pins `kernel/common` to immutable commit `e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d`.

## Work sequence and acceptance criteria

- [x] Record the pre-import MEYS branch HEAD: `48b53721cda29f1a5e7a01ccebb85ffc92c663eb`.
- [x] Pin exact ACK r3 commit and expected Git tree.
- [x] Pin kernel manifest repository commit and local override for the common source.
- [x] Add an import-verification script checking ACK commit/tree, manifest commit, Kleaf wrapper/build source, and ARM64 GKI defconfig.
- [x] Add the Actions workflow to sync the complete manifest workspace without modifying the existing 4.19 source.
- [x] Complete a successful manifest sync and immutable-source verification in Actions run `50579707427`.
- [x] Confirm the official Kleaf target `//common:kernel_aarch64_dist` is queryable.
- [x] Upload source identity and resolved manifest artifact.
- [x] Change the workflow so a push to `MEYS-6.18` runs the clean GKI baseline build and retains its console log and distribution outputs.
- [ ] Complete the clean `tools/bazel run //common:kernel_aarch64_dist` build.
- [ ] Review the build log, distribution contents, and actual toolchain/project revisions; record reproducibility result.

## Successful import run

GitHub Actions run: https://github.com/mmm13921/fleur-overclock/actions/runs/50579707427

- Job `import-and-verify`: completed successfully.
- Manifest initialization/sync: success.
- Immutable ACK source and Kleaf verification: success.
- GKI distribution target query: success.
- Artifact upload: success.
- Artifact name: `meys-6.18-stage2-source-record`
- Artifact ID: `17347770903`
- Artifact SHA-256: `cbdfbc279dde81a67fcd68dc8400393c62b547e510de02d1198061b8bc5feea9`
- Build step in this run: skipped because the original workflow input defaulted to false. This run is not evidence of a successful kernel compile.

## Baseline build execution

The workflow was updated in commit `d10e6a7c359b8a20386106831368af81268dbcce`. It now always queries the official target and, on a push to `MEYS-6.18`, executes:

```sh
tools/bazel run //common:kernel_aarch64_dist -- --destdir="$GITHUB_WORKSPACE/ack-r3-dist"
```

The build console is captured as `ack-r3-build.log`; the artifact upload retains the log, resolved manifest, source verification record, and distribution directory. The resulting Actions run must be checked before declaring this stage complete.

## Explicit exclusions

This stage does not claim MT6781 support, fleur bootability, device-specific DTB/DTBO correctness, module KMI compatibility, or a flashable kernel. No MT6781 vendor driver, DTS, or scheduler patch is mixed into the clean ACK baseline. Device integration belongs to later stages after this clean baseline is established.

## References

- Official Android 17 / 6.18 r3 release: https://source.android.com/docs/core/architecture/kernel/gki-android17-6_18-release-builds
- Pinned kernel manifest: https://android.googlesource.com/kernel/manifest/+/refs/heads/common-android17-6.18/default.xml
- Official kernel build instructions: https://source.android.com/docs/setup/build/building-kernels
- Kleaf documentation: https://android.googlesource.com/kernel/build/+/refs/heads/main-kernel-2026/kleaf/docs/kleaf.md

## Current stage decision

**Stage 2 is not complete until the clean baseline build succeeds and its output is inspected.** Source import and target discovery are confirmed; compile validation is the remaining gate.
