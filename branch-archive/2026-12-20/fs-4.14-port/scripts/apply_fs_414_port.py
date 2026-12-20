#!/usr/bin/env python3
"""Safely import filesystem files absent from the Linux 4.19 target.

The Fleur 4.14.186 tree is treated as a reference, never as a wholesale
replacement: overwriting VFS/F2FS/ext4 files with 4.14 implementations would
downgrade the 4.19 API and discard Android 13 storage fixes.
"""
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

REF_URL = "https://github.com/MiCode/Xiaomi_Kernel_OpenSource.git"
REF_COMMIT = "32022887f842ec64e317fc22745fedf35e982837"

def run(args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True, stdout=subprocess.PIPE,
                   stderr=subprocess.STDOUT, text=True)

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: apply_fs_414_port.py <target-kernel> <audit>")
    target = Path(sys.argv[1]).resolve()
    audit = Path(sys.argv[2]).resolve()
    workspace = Path(os.environ.get("GITHUB_WORKSPACE", Path.cwd())).resolve()
    ref = workspace / "fs-414-reference"
    if not (target / "fs").is_dir():
        raise SystemExit("target fs/ directory is missing")
    if ref.exists():
        shutil.rmtree(ref)
    ref.mkdir(parents=True)
    run(["git", "init"], cwd=ref)
    run(["git", "remote", "add", "origin", REF_URL], cwd=ref)
    run(["git", "fetch", "--depth=1", "origin", REF_COMMIT], cwd=ref)
    run(["git", "checkout", "--detach", "FETCH_HEAD"], cwd=ref)
    actual = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ref, text=True).strip()
    if actual != REF_COMMIT:
        raise SystemExit(f"4.14 reference mismatch: {actual}")
    makefile = (ref / "Makefile").read_text(errors="replace")
    if "VERSION = 4\nPATCHLEVEL = 14\nSUBLEVEL = 186" not in makefile:
        raise SystemExit("reference is not the expected Linux 4.14.186 tree")

    source = ref / "fs"
    added, existing, dirs = [], [], 0
    for root, subdirs, files in os.walk(source):
        subdirs.sort()
        files.sort()
        rel_root = Path(root).relative_to(source)
        dest_root = target / "fs" / rel_root
        dest_root.mkdir(parents=True, exist_ok=True)
        for name in files:
            src = Path(root) / name
            dst = dest_root / name
            if dst.exists():
                existing.append((src.relative_to(source).as_posix(), sha256(src), sha256(dst)))
                continue
            shutil.copy2(src, dst)
            added.append((src.relative_to(source).as_posix(), sha256(src)))
        dirs += len(subdirs)

    lines = [
        "filesystem_reference=Fleur official Xiaomi kernel",
        f"reference_repository={REF_URL}",
        f"reference_ref={REF_COMMIT}",
        "reference_kernel=Linux 4.14.186",
        "target_kernel=Fleux V12 Linux 4.19.325",
        "result=PASS",
        "strategy=additive missing-file import; never replace newer 4.19 files",
        f"reference_files={len(added) + len(existing)}",
        f"added_missing_files={len(added)}",
        f"kept_existing_4_19_files={len(existing)}",
        "existing_files=4.19 kept to preserve newer VFS and Android 13 compatibility",
        "added_file_manifest:",
    ]
    lines.extend(f"ADD {path} sha256={digest}" for path, digest in added)
    lines.append("existing_file_manifest:")
    lines.extend(f"KEEP {path} ref_sha256={ref_hash} target_sha256={target_hash}"
                 for path, ref_hash, target_hash in existing)
    audit.parent.mkdir(parents=True, exist_ok=True)
    audit.write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:10]))
    print(f"Added {len(added)} missing files; preserved {len(existing)} existing 4.19 files.")

if __name__ == "__main__":
    main()
