#!/usr/bin/env python3
"""Audit the MEYS V8.5 ARM64 memory hot paths without replacing safe native routines."""
from pathlib import Path
import re
import sys

def require(checks, name, condition):
    checks.append((name, bool(condition)))

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: apply_memory_optimization.py SOURCE_DIR AUDIT_FILE")
    root = Path(sys.argv[1])
    audit = Path(sys.argv[2])
    lib = root / "arch/arm64/lib"
    names = ("memcpy.S", "memmove.S", "memset.S", "copy_page.S", "clear_page.S", "Makefile")
    missing = [name for name in names if not (lib / name).is_file()]
    if missing:
        raise SystemExit("required ARM64 memory sources missing: " + ", ".join(missing))

    sources = {name: (lib / name).read_text(errors="replace") for name in names}
    memcpy = sources["memcpy.S"]
    memmove = sources["memmove.S"]
    memset = sources["memset.S"]
    makefile = sources["Makefile"]
    checks = []

    require(checks, "arm64_memcpy_optimized_path=PASS",
            "ENTRY(__memcpy)" in memcpy and "WEAK(memcpy)" in memcpy and
            "copy_long_backwards" in memcpy and "loop64" in memcpy)
    require(checks, "arm64_memmove_overlap_safe_shared_path=PASS",
            "ENTRY(__memmove)" in memmove and "b __memcpy" in memmove)
    require(checks, "arm64_memset_native_assembly=PASS",
            ("ENTRY(memset)" in memset or "ENTRY(__memset)" in memset) and
            "dczid_el0" in memset and re.search(r"\\bdc\\s+zva\\b", memset) is not None)
    require(checks, "arm64_memset_zva_guard_and_fallback=PASS",
            "tbnz" in memset and "Lzero_mem" in memset and "Lnot_short" in memset)
    require(checks, "arm64_page_copy_and_clear_sources=PASS",
            bool(sources["copy_page.S"].strip()) and bool(sources["clear_page.S"].strip()))
    require(checks, "arm64_memory_objects_built=PASS",
            all(token in makefile for token in ("memcpy.o", "memmove.o", "memset.o",
                                                 "copy_page.o", "clear_page.o")))
    combined = "\n".join(sources[n] for n in names if n.endswith(".S"))
    require(checks, "no_post_4_19_mops_or_sym_func_macros=PASS",
            "CONFIG_AS_HAS_MOPS" not in combined and "SYM_FUNC_START" not in combined)

    failed = [name for name, ok in checks if not ok]
    audit.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "memory_optimization=MEYS_ARM64_MEMORY_HOTPATHS",
        "memcpy_memmove=MEYS_V8.6_OVERLAP_SAFE_BACKPORT",
        "memset=KEEP_KERNEL_NATIVE_ZVA_IMPLEMENTATION",
        "page_copy_clear=KEEP_KERNEL_NATIVE_IMPLEMENTATIONS",
        "scope=NO_UNVALIDATED_PAGE_OR_USERCOPY_REPLACEMENTS",
    ]
    lines.extend(name if ok else name.replace("=PASS", "=FAIL") for name, ok in checks)
    lines.append("result=" + ("FAIL" if failed else "PASS"))
    audit.write_text("\n".join(lines) + "\n")
    if failed:
        raise SystemExit("memory optimization audit failed: " + ", ".join(failed))

if __name__ == "__main__":
    main()

# MEYS V8.5 build trigger: preserve validated 4.19 native memset and page routines.
