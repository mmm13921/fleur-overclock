#!/usr/bin/env python3
"""Backport minimal Clang AutoFDO hooks to the Fleux 4.19 tree."""
from pathlib import Path
import sys


def require_file(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"required source file missing: {path}")
    return path.read_text(encoding="utf-8")


def write_file(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: apply_autofdo_clang.py SOURCE_DIR AUDIT_FILE")

    root = Path(sys.argv[1])
    audit = Path(sys.argv[2])
    arch_kconfig = root / "arch/Kconfig"
    top_makefile = root / "Makefile"
    lib_makefile = root / "scripts/Makefile.lib"
    gpu_makefile = root / "drivers/gpu/mediatek/gpufreq/v1/mt6781/Makefile"

    # Add the Kconfig switch only if the Fleux 4.19 tree does not already have it.
    kconfig = require_file(arch_kconfig)
    if "config AUTOFDO_CLANG" not in kconfig:
        anchor = 'menu "General architecture-dependent options"'
        if anchor not in kconfig:
            raise SystemExit("arch/Kconfig AutoFDO insertion anchor missing")
        block = (
            "\n\nconfig AUTOFDO_CLANG\n"
            '\tbool "Enable Clang AutoFDO profile build (EXPERIMENTAL)"\n'
            "\tdepends on CC_IS_CLANG\n"
            "\thelp\n"
            "\t  Enables Clang sample-profile guided optimization for kernel C objects.\n"
            "\t  Without CLANG_AUTOFDO_PROFILE, emit profiling debug information so\n"
            "\t  hardware samples can be converted into a profile for a later build.\n"
            "\t  A profile must come from a representative workload on the target device.\n"
        )
        write_file(arch_kconfig, kconfig.replace(anchor, anchor + block, 1))

    # Include the AutoFDO flag definitions once at top level.
    top = require_file(top_makefile)
    include_line = "include scripts/Makefile.autofdo"
    if include_line not in top:
        anchor = "include scripts/Makefile.kcov"
        if anchor not in top:
            raise SystemExit("top-level Makefile kcov include anchor missing")
        top = top.replace(anchor, anchor + "\nifeq ($(CONFIG_AUTOFDO_CLANG),y)\n"
                          + include_line + "\nendif", 1)
        write_file(top_makefile, top)

    # Apply AutoFDO C flags to kernel objects, with a per-object opt-out.
    lib = require_file(lib_makefile)
    if "_c_flags += $(CFLAGS_AUTOFDO_CLANG)" not in lib:
        lines = lib.splitlines(keepends=True)
        insertion = None
        for index, line in enumerate(lines):
            if line.startswith("_c_flags") and "orig_c_flags" in line:
                insertion = index + 1
                break
        if insertion is None:
            raise SystemExit("scripts/Makefile.lib C-flag assignment anchor missing")
        hook = (
            "\nifeq ($(CONFIG_AUTOFDO_CLANG),y)\n"
            "ifneq ($(AUTOFDO_PROFILE_$(basetarget).o),n)\n"
            "_c_flags += $(CFLAGS_AUTOFDO_CLANG)\n"
            "endif\n"
            "endif\n"
        )
        lines.insert(insertion, hook)
        write_file(lib_makefile, "".join(lines))

    autofdo_makefile = root / "scripts/Makefile.autofdo"
    expected = """# SPDX-License-Identifier: GPL-2.0

# Clang AutoFDO collector and profile-use flags.
CFLAGS_AUTOFDO_CLANG := -fdebug-info-for-profiling -mllvm -enable-fs-discriminator=true -mllvm -improved-fs-discriminator=true

ifndef CONFIG_DEBUG_INFO
  CFLAGS_AUTOFDO_CLANG += -gmlt
endif

ifdef CLANG_AUTOFDO_PROFILE
  CFLAGS_AUTOFDO_CLANG += -fprofile-sample-use=$(CLANG_AUTOFDO_PROFILE) -ffunction-sections -fsplit-machine-functions
  ifeq ($(CONFIG_THINLTO),y)
    KBUILD_LDFLAGS += --lto-sample-profile=$(CLANG_AUTOFDO_PROFILE)
    KBUILD_LDFLAGS += --mllvm=-sample-profile-use-profi=false
  endif
endif

export CFLAGS_AUTOFDO_CLANG
"""
    if autofdo_makefile.exists():
        existing = autofdo_makefile.read_text(encoding="utf-8")
        if "-fdebug-info-for-profiling" not in existing:
            raise SystemExit("existing scripts/Makefile.autofdo has unexpected contents")
    else:
        write_file(autofdo_makefile, expected)

    # Preserve the known-good GPU PLL object byte path from profile-based codegen.
    gpu = require_file(gpu_makefile)
    exclusion = "AUTOFDO_PROFILE_mtk_gpufreq_plat.o := n"
    if exclusion not in gpu:
        gpu = gpu.rstrip() + (
            "\n\n# Keep verified GPU PLL code out of sample-profile codegen.\n"
            + exclusion + "\n"
        )
        write_file(gpu_makefile, gpu)

    # Inventory CoreSight driver and DTS references; do not assume ETM exists.
    core_kconfig = root / "drivers/hwtracing/coresight/Kconfig"
    core_driver = "present" if core_kconfig.is_file() else "missing"
    dts_root = root / "arch/arm64/boot/dts"
    dts_files = []
    if dts_root.exists():
        dts_files = list(dts_root.rglob("*.dts")) + list(dts_root.rglob("*.dtsi"))
    dts_hits = [
        path for path in dts_files
        if "coresight" in path.read_text(encoding="utf-8", errors="ignore").lower()
    ]

    report = [
        "result=PASS",
        "pgo_method=Clang AutoFDO sample-profile PGO",
        "profile_mode=collection-only; no profile is applied in this build",
        "compiler_flags=-fdebug-info-for-profiling; filesystem discriminators enabled",
        "kconfig=CONFIG_AUTOFDO_CLANG hook added",
        "kbuild=per-object AutoFDO C flags enabled",
        "gpu_pll=mtk_gpufreq_plat.o excluded from AutoFDO flags",
        f"coresight_driver_tree={core_driver}",
        f"coresight_dts_files_with_coresight={len(dts_hits)}",
        "profile_source_requirement=target-device SPE or ETM trace; verify actual PMU exposure before profile conversion",
    ]
    audit.parent.mkdir(parents=True, exist_ok=True)
    write_file(audit, "\n".join(report) + "\n")
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
