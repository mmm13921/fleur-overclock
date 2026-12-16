#!/usr/bin/env bash
set -Eeuo pipefail

SOURCE_URL="https://gitlab.com/daliboss/fleux.git"
SOURCE_REF="v13"
EXPECTED_SOURCE_COMMIT="19fb30ded8c5f0dfe5ed0c4d7b0308ea8b8639fc"
WORKSPACE="${GITHUB_WORKSPACE:-$PWD}"
SRC_DIR="$WORKSPACE/kernel-src"
OUT_DIR="$WORKSPACE/out"
ARTIFACT_DIR="$WORKSPACE/artifacts"
TOOLCHAIN_DIR="${TOOLCHAIN_DIR:-/usr/lib/llvm-24}"
AK3_COMMIT="41f04bdb4ee30a44e429c2c1131d5e8bb32b15f1"

test -x "$TOOLCHAIN_DIR/bin/clang"
mkdir -p "$ARTIFACT_DIR"
git clone --depth=1 --branch "$SOURCE_REF" "$SOURCE_URL" "$SRC_DIR"
git -C "$SRC_DIR" submodule sync --recursive
git -C "$SRC_DIR" submodule update --init --depth=1 --recursive

actual="$(git -C "$SRC_DIR" rev-parse HEAD)"
[[ "$actual" == "$EXPECTED_SOURCE_COMMIT" ]] || {
  echo "Unexpected Fleux V13 commit: $actual (expected $EXPECTED_SOURCE_COMMIT)" >&2
  exit 2
}

# Compatibility only: compile the optional SUSFS ioctl case only when the
# checked-out SUSFS headers actually expose that command. No scheduler edits.
python3 - "$SRC_DIR/drivers/kernelsu/supercall/dispatch.c" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1])
if p.is_file():
    s = p.read_text()
    token = "case CMD_SUSFS_SET_PRIORITY_UID_FILTER:"
    if s.count(token) == 1 and "#ifdef CMD_SUSFS_SET_PRIORITY_UID_FILTER" not in s:
        pos = s.index(token)
        start = s.rfind("\n", 0, pos) + 1
        brace = s.find("{", pos)
        if brace < 0:
            raise SystemExit("Malformed SUSFS priority UID case")
        depth = 0
        end = -1
        for i in range(brace, len(s)):
            if s[i] == "{":
                depth += 1
            elif s[i] == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        if end < 0:
            raise SystemExit("Unbalanced SUSFS priority UID case")
        line_end = s.find("\n", end)
        line_end = len(s) if line_end < 0 else line_end + 1
        block = s[start:line_end]
        s = s[:start] + "#ifdef CMD_SUSFS_SET_PRIORITY_UID_FILTER\n" + block + "#endif /* CMD_SUSFS_SET_PRIORITY_UID_FILTER */\n" + s[line_end:]
        p.write_text(s)
        print("Guarded optional SUSFS priority UID ioctl")
    elif s.count(token) > 1:
        raise SystemExit("Ambiguous SUSFS priority UID ioctl cases")
    else:
        print("No optional SUSFS priority UID ioctl case to guard")
PY

export PATH="$TOOLCHAIN_DIR/bin:$PATH"
export ARCH=arm64
export SUBARCH=arm64
export KBUILD_BUILD_USER="Meys"
export KBUILD_BUILD_HOST="fleux13-stock"
make -C "$SRC_DIR" O="$OUT_DIR" fleur_defconfig CC=clang LD=ld.lld LLVM=1 LLVM_IAS=1
make -C "$SRC_DIR" O="$OUT_DIR" olddefconfig CC=clang LD=ld.lld LLVM=1 LLVM_IAS=1

# Reapply the existing MEYS compiler optimization profile only. No CPU,
# scheduler, frequency, capacity or topology patches are run in this build.
if [[ -x "$WORKSPACE/scripts/apply_compiler_optimizations.sh" ]]; then
  bash "$WORKSPACE/scripts/apply_compiler_optimizations.sh" "$SRC_DIR" "$OUT_DIR"
elif [[ -x "$WORKSPACE/scripts/apply_compiler_profile.sh" ]]; then
  bash "$WORKSPACE/scripts/apply_compiler_profile.sh" "$SRC_DIR" "$OUT_DIR"
else
  echo "Existing MEYS compiler optimization profile script not found; refusing to silently drop compiler changes." >&2
  exit 3
fi

make -C "$SRC_DIR" -j"$(nproc)" O="$OUT_DIR" CC=clang LD=ld.lld LLVM=1 LLVM_IAS=1 CLANG_TRIPLE=aarch64-linux-gnu- CROSS_COMPILE=aarch64-linux-gnu- CROSS_COMPILE_ARM32=arm-linux-gnueabi-

IMAGE="$OUT_DIR/arch/arm64/boot/Image.gz-dtb"
test -s "$IMAGE"
cp "$IMAGE" "$ARTIFACT_DIR/Image.gz-dtb"
cp "$OUT_DIR/.config" "$ARTIFACT_DIR/kernel.config"
{
  echo "build=MEYS V8.9"
  echo "source=$SOURCE_URL"
  echo "source_ref=$SOURCE_REF"
  echo "source_commit=$actual"
  echo "device=fleur / MT6781"
  echo "scheduler=unmodified Fleux V13"
  echo "custom_scheduler_patches=none"
  echo "walt_hmp_hybrid_vsmt_eevdf_capacity_margin_overrides=not applied"
  echo "compiler_optimizations=preserved from the existing MEYS compiler configuration and workflow"
  echo "gpu_oc=not applied"
  echo "filesystem_or_cpuidle_patches=not applied"
  echo "susfs_compatibility=optional ioctl compile guard only"
} > "$ARTIFACT_DIR/build-manifest.txt"

AK_DIR="$RUNNER_TEMP/AnyKernel3"
mkdir -p "$AK_DIR"
git -C "$AK_DIR" init
git -C "$AK_DIR" remote add origin https://github.com/osm0sis/AnyKernel3.git
git -C "$AK_DIR" fetch --depth=1 origin "$AK3_COMMIT"
git -C "$AK_DIR" checkout --detach FETCH_HEAD
rm -rf "$AK_DIR/.git" "$AK_DIR/.github"
cp "$WORKSPACE/scripts/anykernel_fleux13_stock.sh" "$AK_DIR/anykernel.sh"
cp "$ARTIFACT_DIR/Image.gz-dtb" "$ARTIFACT_DIR/kernel.config" "$ARTIFACT_DIR/build-manifest.txt" "$AK_DIR/"
(
  cd "$AK_DIR"
  zip -r9 "$ARTIFACT_DIR/MEYS-V8.9-Fleux13-Stock-AnyKernel3.zip" META-INF tools LICENSE anykernel.sh Image.gz-dtb kernel.config build-manifest.txt
)
unzip -t "$ARTIFACT_DIR/MEYS-V8.9-Fleux13-Stock-AnyKernel3.zip"
sha256sum "$ARTIFACT_DIR/MEYS-V8.9-Fleux13-Stock-AnyKernel3.zip" > "$ARTIFACT_DIR/MEYS-V8.9-Fleux13-Stock-AnyKernel3.zip.sha256"
