#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0
set -euo pipefail
readonly EXPECTED_COMMIT="e017c5a74dea82b2d6bef285f27d4bc4cb5d0b3d"
readonly EXPECTED_TREE="d1ac4ee6415db0f7da02a88d9082858e41a6201b"
readonly EXPECTED_MANIFEST_COMMIT="46a1a5274ff0b40419952c861a8958bba5f28cfc"
fail() { echo "ERROR: $*" >&2; exit 1; }
[[ -d .repo ]] || fail "Run from root of a repo-synced Android kernel workspace."
[[ -d common/.git ]] || fail "common/ is missing; ACK source was not synced."
actual_commit="$(git -C common rev-parse HEAD)"
actual_tree="$(git -C common rev-parse 'HEAD^{tree}')"
manifest_commit="$(git -C .repo/manifests rev-parse HEAD)"
printf 'ACK_TAG=android17-6.18-2026-12_r3\nACK_EXPECTED_COMMIT=%s\nACK_ACTUAL_COMMIT=%s\nACK_EXPECTED_TREE=%s\nACK_ACTUAL_TREE=%s\nMANIFEST_EXPECTED_COMMIT=%s\nMANIFEST_ACTUAL_COMMIT=%s\n' "$EXPECTED_COMMIT" "$actual_commit" "$EXPECTED_TREE" "$actual_tree" "$EXPECTED_MANIFEST_COMMIT" "$manifest_commit"
[[ "$actual_commit" == "$EXPECTED_COMMIT" ]] || fail "ACK commit mismatch."
[[ "$actual_tree" == "$EXPECTED_TREE" ]] || fail "ACK tree mismatch."
[[ "$manifest_commit" == "$EXPECTED_MANIFEST_COMMIT" ]] || fail "Kernel manifest commit mismatch."
[[ -x tools/bazel ]] || fail "tools/bazel is missing or not executable."
[[ -f build/kernel/kleaf/bazel.sh ]] || fail "Pinned kernel/build Kleaf source is missing."
[[ -f common/BUILD.bazel ]] || fail "ACK common BUILD.bazel is missing."
[[ -f common/arch/arm64/configs/gki_defconfig ]] || fail "ARM64 GKI defconfig is missing."
{
 echo "MEYS_STAGE2_SOURCE_IMPORT=PASS"
 echo "ACK_TAG=android17-6.18-2026-12_r3"
 echo "ACK_COMMIT=$actual_commit"
 echo "ACK_TREE=$actual_tree"
 echo "MANIFEST_COMMIT=$manifest_commit"
 echo "KLEAF_WRAPPER=$(readlink tools/bazel || echo tools/bazel)"
 echo "KLEAF_BUILD_SOURCE=$(git -C build/kernel rev-parse HEAD)"
 echo "COMMON_SOURCE=$(git -C common rev-parse HEAD)"
 echo "GKI_DEFCONFIG=common/arch/arm64/configs/gki_defconfig"
 echo "DIST_TARGET=//common:kernel_aarch64_dist"
} > stage2-source-verification.txt
repo manifest -r -o stage2-resolved-manifest.xml
echo "Resolved manifest saved to stage2-resolved-manifest.xml"
