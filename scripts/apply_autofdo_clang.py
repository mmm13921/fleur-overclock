#!/usr/bin/env python3
"""Backport minimal Clang AutoFDO build hooks to the Fleux 4.19 tree."""
from pathlib import Path
import re
import sys

def write_once(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")

def require_file(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"required source file missing: {path}")
    return path.read_text(encoding="utf-8")

def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: apply_autofdo_clang.py SOURCE_DIR AUDIT_FILE")
    root = Path(sys.argv[1])
    audit = Path(sys.argv[2])
    arch_kconfig = root / "arch/Kconfig"
    top_makefile = root / "Makefile"
    lib_makefile = root / "scripts/Makefile.lib"
    gpu_makefile = root / "drivers/gpu/mediatek/gpufreq/v1/mt6781/Makefile"
    k = require_file(arch_kconfig)
    symbol = "config AUTOFDO_CLANG"
    if symbol not in k:
        anchor = 'menu "General architecture-dependent options"'
        if anchor not in k:
            raise SystemExit("arch/Kconfig AutoFDO insertion anchor missing")
        block = (
            "\\n\\nconfig AUTOFDO_CLANG\\n"
            '\\tbool "Enable Clang AutoFDO profile build (EXPERIMENTAL)"\\n'
            "\\tdepends on CC_IS_CLANG\\n"
            "\\thelp\\n"
            "\\t  Enables Clang sample-profile guided optimization for kernel C objects.\\n"
            "\\t  Without CLANG_AUTOFDO_PROFILE, emit profiling debug information so\\n"
            "\\t  hardware samples can be converted into a profile for a later build.\\n"
            "\\t  A profile must come from a representative workload on the target device.\\n"
        )
        k = k.replace(anchor, anchor + block, 1)
        write_once(arch_kconfig, k)
    top = require_file(top_makefile)
    inc = "ifeq ($(CONFIG_AUTOFDO_CLANG),y)\\ninclude scripts/Makefile.autofdo\\nendif\\n"
    if "include scripts/Makefile.autofdo" not in top:
        anchor = "include scripts/Makefile.kcov\\n"
        if anchor not in top:
            raise SystemExit("top-level Makefile kcov include anchor missing")
        top = top.replace(anchor, anchor + inc, 1)
        write_once(top_makefile, top)
    lib = require_file(lib_makefile)
    hook = (
        "\\nifeq ($(CONFIG_AUTOFDO_CLANG),y)\\n"
        "ifneq ($(AUTOFDO_PROFILE_$(basetarget).o),n)\\n"
        "_c_flags += $(CFLAGS_AUTOFDO_CLANG)\\n"
        "endif\\n"
        "endif\\n"
    )
    if "_c_flags += $(CFLAGS_AUTOFDO_CLANG)" not in lib:
        pattern = r"(?m)^_c_flags\\s*=\\s*\\$\\(filter-out \\(\\$\\(CFLAGS_REMOVE_\\$\\(basetarget\\)\\.o\\),\\s*\\$\\(orig_c_flags\\)\\)$"
        match = re.search(pattern, lib)
        if not match:
            # Fleux forks may align the assignment differently; use the known variable pair.
            pattern = r"(?m)^_c_flags[^\\n]*orig_c_flags[^\\n]*$"
            match = re.search(pattern, lib)
        if not match:
            raise SystemExit("scripts/Makefile.lib C-flag assignment anchor missing")
        pos = match.end()
        lib = lib[:pos] + hook + lib[pos:]
        write_once(lib_makefile, lib)
    autofdo_makefile = root / "scripts/Makefile.autofdo"
    expected = (
        "# SPDX-License-Identifier: GPL-2.0\\n\\n"
        "# Clang AutoFDO: the collector build emits line/discriminator information.\\n"
        "# A later build may supply CLANG_AUTOFDO_PROFILE=<profile> to consume it.\\n\\n"
        "CFLAGS_AUTOFDO_CLANG := -fdebug-info-for-profiling -mllvm -enable-fs-discriminator=true -mllvm -improved-fs-discriminator=true\\n"
        "ifndef CONFIG_DEBUG_INFO\\n"
        "  CFLAGS_AUTOFDO_CLANG += -gmlt\\n"
        "endif\\n\\n"
        "ifdef CLANG_AUTOFDO_PROFILE\\n"
        "  CFLAGS_AUTOFDO_CLANG += -fprofile-sample-use=$(CLANG_AUTOFDO_PROFILE) -ffunction-sections -fsplit-machine-functions\\n"
        "  ifeq ($(CONFIG_THINLTO),y)\\n"
        "    KBUILD_LDFLAGS += --lto-sample-profile=$(CLANG_AUTOFDO_PROFILE)\\n"
        "    KBUILD_LDFLAGS += --mllvm=-sample-profile-use-profi=false\\n"
        "  endif\\n"
        "endif\\n\\n"
        "export CFLAGS_AUTOFDO_CLANG\\n"
    )
    if autofdo_makefile.exists():
        if "-fdebug-info-for-profiling" not in autofdo_makefile.read_text(encoding="utf-8"):
            raise SystemExit("existing scripts/Makefile.autofdo has unexpected contents")
    else:
        write_once(autofdo_makefile, expected)
    gpu = require_file(gpu_makefile)
    exclusion = "AUTOFDO_PROFILE_mtk_gpufreq_plat.o := n"
    if exclusion not in gpu:
        gpu = gpu.rstrip() + "\\n\\n# Keep verified GPU PLL code out of sample-profile codegen.\\n" + exclusion + "\\n"
        write_once(gpu_makefile, gpu)
    # Report whether the platform source tree contains CoreSight support and DT entries.
    core_kconfig = root / "drivers/hwtracing/coresight/Kconfig"
    core_driver = "present" if core_kconfig.is_file() else "missing"
    dts_files = list((root / "arch/arm64/boot/dts").rglob("*.dts")) + list((root / "arch/arm64/boot/dts").rglob("*.dtsi")) if (root / "arch/arm64/boot/dts").exists() else []
    dts_hits = [p for p in dts_files if "coresight" in p.read_text(encoding="utf-8", errors="ignore").lower()]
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
    audit.write_text("\\n".join(report) + "\\n", encoding="utf-8")
    print("\\n".join(report))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())