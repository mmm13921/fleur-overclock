#!/usr/bin/env python3
"""Validate an AArch64 vmlinux as an LLVM BOLT profile-collection base."""
from pathlib import Path
import shutil
import subprocess
import sys

def find_tool(name: str, toolchain: Path) -> str:
    candidates = [
        toolchain / "bin" / name,
        toolchain / "bin" / f"{name}-24",
        Path("/usr/bin") / name,
        Path("/usr/bin") / f"{name}-24",
    ]
    for candidate in candidates:
        if candidate.is_file() and candidate.stat().st_mode & 0o111:
            return str(candidate)
    found = shutil.which(name) or shutil.which(f"{name}-24")
    if found:
        return found
    raise SystemExit(f"required BOLT tool not found: {name}")

def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: apply_bolt_profile_base.py VMLINUX TOOLCHAIN_DIR AUDIT_FILE")
    vmlinux = Path(sys.argv[1])
    toolchain = Path(sys.argv[2])
    audit = Path(sys.argv[3])
    if not vmlinux.is_file() or vmlinux.stat().st_size == 0:
        raise SystemExit("unstripped vmlinux is missing or empty")
    readelf = shutil.which("readelf")
    if not readelf:
        raise SystemExit("readelf is required for ELF validation")
    header = subprocess.check_output([readelf, "-h", str(vmlinux)], text=True)
    if "AArch64" not in header:
        raise SystemExit("vmlinux is not an AArch64 ELF")
    sections = subprocess.check_output([readelf, "-SW", str(vmlinux)], text=True)
    reloc_sections = [line.strip() for line in sections.splitlines()
                      if ".rela.text" in line or ".rela.init.text" in line]
    if not reloc_sections:
        raise SystemExit("AArch64 text relocation sections are missing; BOLT needs --emit-relocs")
    bolt = find_tool("llvm-bolt", toolchain)
    perf2bolt = find_tool("perf2bolt", toolchain)
    bolt_version = subprocess.check_output([bolt, "--version"], text=True).strip().splitlines()[0]
    perf2bolt_version = subprocess.check_output([perf2bolt, "--version"], text=True).strip().splitlines()[0]
    cfg_log = audit.with_suffix(".bolt-cfg-check.log")
    with cfg_log.open("w") as stream:
        subprocess.run([bolt, str(vmlinux), "-o", "/dev/null", "--print-cfg",
                        "--print-only=start_kernel"], check=True, text=True,
                       stdout=stream, stderr=subprocess.STDOUT)
    if cfg_log.stat().st_size == 0:
        raise SystemExit("BOLT CFG parser produced no validation output")
    build_id = subprocess.check_output([readelf, "-n", str(vmlinux)], text=True)
    if "Build ID" not in build_id:
        raise SystemExit("vmlinux has no build-id; perf profile matching would be unsafe")
    audit.parent.mkdir(parents=True, exist_ok=True)
    audit.write_text(
        "bolt_mode=PROFILE_BASE_ONLY\n"
        "architecture=AArch64\n"
        f"vmlinux_bytes={vmlinux.stat().st_size}\n"
        f"llvm_bolt={bolt_version}\n"
        f"perf2bolt={perf2bolt_version}\n"
        f"relocation_sections={len(reloc_sections)}\n"
        "cfg_parse=start_kernel PASS\n"
        "build_id=present\n"
        "profile=NOT_YET_COLLECTED\n"
        "kernel_image_rewritten=NO\n"
        "result=PASS\n"
    )
    cfg_log.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
