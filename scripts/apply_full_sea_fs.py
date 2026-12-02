#!/usr/bin/env python3
"""Replace kernel fs/ with Xiaomi SEA 4.19.191 sources, retaining 4.19.325 integration."""
from pathlib import Path
import hashlib
import io
import re
import shutil
import subprocess
import sys
import tarfile

EXPECTED = "4.19.191"
BUILD_METADATA = {"Kconfig", "Makefile", "Kbuild"}
PRESERVE_SOURCE = {Path("exec.c"), Path("open.c"), Path("read_write.c"), Path("stat.c"), Path("ext4/xattr.c"), Path("ext4/ext4.h"), Path("ext4/dir.c"), Path("ext4/inline.c")}

def run(src, args, check=True):
    p = subprocess.run(["git", "-C", str(src), *args], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    if check and p.returncode:
        raise SystemExit("git " + " ".join(args) + " failed:\n" +
                         p.stderr.decode(errors="replace"))
    return p

def require(ok, msg):
    if not ok:
        raise SystemExit("full SEA fs transplant failed: " + msg)

def clean_indent(match):
    prefix = match.group(0)
    return prefix.replace(" ", "") if "\t" in prefix else prefix

def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: apply_full_sea_fs.py SOURCE_DIR REPORT_PATH")
    src, report = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    require((src / ".git").is_dir(), "source is not a Git checkout")
    version = run(src, ["show", "FETCH_HEAD:Makefile"]).stdout.decode(errors="replace")
    m = re.search(r"(?m)^VERSION\s*=\s*(\d+)\s*\nPATCHLEVEL\s*=\s*(\d+)\s*\nSUBLEVEL\s*=\s*(\d+)", version)
    require(m is not None, "donor Makefile version is unavailable")
    donor_version = ".".join(m.groups())
    require(donor_version == EXPECTED, "donor is " + donor_version + ", expected " + EXPECTED)
    donor_sha = run(src, ["rev-parse", "FETCH_HEAD"]).stdout.decode().strip()

    listing = run(src, ["ls-tree", "-r", "--name-only", "FETCH_HEAD", "--", "fs/"]).stdout.decode()
    files = [x for x in listing.splitlines() if x.startswith("fs/")]
    require(files, "donor fs/ tree is empty")
    archive = run(src, ["archive", "--format=tar", "FETCH_HEAD", "fs/"]).stdout
    require(archive, "could not archive donor fs/")

    target = src / "fs"
    donor_paths = {x[3:] for x in files}
    preserved = {}
    for p in target.rglob("*"):
        rel = p.relative_to(target)
        if p.is_file() and (p.name in BUILD_METADATA or rel in PRESERVE_SOURCE or "susfs" in str(rel).lower() or rel.as_posix() not in donor_paths):
            preserved[rel] = p.read_bytes()

    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tf:
        members = tf.getmembers()
        require(all(m.name == "fs" or m.name.startswith("fs/") for m in members),
                "archive contains a path outside fs/")
        tf.extractall(src)

    for rel, data in preserved.items():
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

    # Adapt SEA ext4 fault callbacks to the vm_fault_t ABI used by Fleux 4.19.325.
    ext4_header = target / "ext4/ext4.h"
    ext4_inode = target / "ext4/inode.c"
    header_text = ext4_header.read_text()
    inode_text = ext4_inode.read_text()
    for symbol in ("ext4_page_mkwrite", "ext4_filemap_fault"):
        old = "extern int " + symbol + "(struct vm_fault *vmf);"
        new = "extern vm_fault_t " + symbol + "(struct vm_fault *vmf);"
        if old in header_text:
            header_text = header_text.replace(old, new, 1)
        else:
            require(new in header_text, "Fleux ext4 header has no compatible prototype: " + symbol)
        old_def = "int " + symbol + "(struct vm_fault *vmf)"
        new_def = "vm_fault_t " + symbol + "(struct vm_fault *vmf)"
        require(old_def in inode_text, "missing SEA ext4 definition: " + symbol)
        inode_text = inode_text.replace(old_def, new_def, 1)
    ext4_header.write_text(header_text)
    ext4_inode.write_text(inode_text)

    # Fleux carries the two-argument __vmalloc() API.
    ext4_super = target / "ext4/super.c"
    super_text = ext4_super.read_text()
    for old, new in (
        ("__vmalloc(size, flags, PAGE_KERNEL)", "__vmalloc(size, flags)"),
        ("__vmalloc(size, flags | __GFP_ZERO, PAGE_KERNEL)", "__vmalloc(size, flags | __GFP_ZERO)"),
    ):
        require(old in super_text, "missing SEA ext4 vmalloc call: " + old)
        super_text = super_text.replace(old, new, 1)
    ext4_super.write_text(super_text)

    # Fleux renamed ext4_sb_info.journal_bdev to s_journal_bdev.
    ext4_fsmap = target / "ext4/fsmap.c"
    if ext4_fsmap.exists():
        fsmap_text = ext4_fsmap.read_text()
        require("journal_bdev" in fsmap_text, "SEA ext4 fsmap journal field missing")
        fsmap_text = fsmap_text.replace("->journal_bdev", "->s_journal_bdev")
        ext4_fsmap.write_text(fsmap_text)

    normalized = 0
    for p in target.rglob("*"):
        if not p.is_file() or p.is_symlink() or p.name in BUILD_METADATA:
            continue
        try:
            original = p.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        cleaned = re.sub(r"(?m)^[ \t]+", clean_indent, original)
        cleaned = re.sub(r"[ \t]+(?=\r?$)", "", cleaned, flags=re.M)
        if cleaned != original:
            p.write_text(cleaned)
            normalized += 1

    copied = [p for p in target.rglob("*") if p.is_file() or p.is_symlink()]
    require(len(copied) >= 100, "copied fs/ tree is unexpectedly small")
    for rel in ("namespace.c", "super.c", "f2fs/super.c", "fuse/inode.c",
                "ext4/super.c", "Kconfig", "Makefile", "exec.c", "open.c", "read_write.c", "stat.c"):
        require((target / rel).is_file(), "required imported/compatibility file missing: fs/" + rel)
    diff_check = run(src, ["diff", "HEAD", "--check"], check=False)
    require(diff_check.returncode == 0, "imported fs/ still has whitespace errors:\n" +
            diff_check.stdout.decode(errors="replace") + diff_check.stderr.decode(errors="replace"))

    digest = hashlib.sha256()
    for p in sorted(copied, key=lambda x: str(x.relative_to(src))):
        rel = str(p.relative_to(src))
        digest.update(rel.encode())
        if p.is_file() and not p.is_symlink():
            digest.update(p.read_bytes())
        else:
            digest.update(str(p.readlink()).encode())
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join([
        "result=PASS",
        "filesystem_tree=SEA files replace matching paths; Fleux-only compatibility files retained",
        "filesystem_reference=MiCode/Xiaomi_Kernel_OpenSource sea-t-oss",
        "filesystem_reference_kernel=Linux " + donor_version,
        "filesystem_reference_commit=" + donor_sha,
        "fleux_base_kernel=Linux 4.19.325",
        "build_metadata=Fleux 4.19.325 Kconfig/Makefile/Kbuild retained",
        "compatibility_files=Fleux-only files retained when absent from SEA donor tree",
        "kernelSU_integration=Fleux 4.19.325 exec.c/open.c/read_write.c/stat.c and SUSFS files retained",
        "files_in_git_tree=" + str(len(files)),
        "files_on_disk=" + str(len(copied)),
        "files_whitespace_normalized=" + str(normalized),
        "fs_tree_sha256=" + digest.hexdigest(),
        "compatibility=compile and link validation delegated to full MEYS build",
        "device_boot_validation=required",
    ]) + "\n")
    print("FULL SEA 4.19.191 fs/ TRANSPLANT PASSED")
    print("donor=" + donor_sha)
    print("files=" + str(len(copied)))

if __name__ == "__main__":
    main()
