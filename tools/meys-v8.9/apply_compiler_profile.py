#!/usr/bin/env python3
"""Apply the boot-tested MEYS V8.9 AArch64 compiler profile to Kbuild source files."""
from pathlib import Path
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_compiler_profile.py SOURCE_ROOT AUDIT_FILE")

root = Path(sys.argv[1]).resolve()
audit = Path(sys.argv[2]).resolve()
arch_make = root / "arch/arm64/Makefile"
gpu_make = root / "drivers/gpu/mediatek/gpufreq/v1/mt6781/Makefile"
defconfig = root / "arch/arm64/configs/fleur_defconfig"

for path in (arch_make, gpu_make, defconfig):
    if not path.is_file():
        raise SystemExit(f"required MEYS compiler-profile source is missing: {path}")

source = arch_make.read_text()
marker = "# MEYS V9.0: boot-tested V8.9 AArch64 LLVM compiler profile."
block = """# MEYS V9.0: boot-tested V8.9 AArch64 LLVM compiler profile.
# Keep the common ARM64 ISA for the mixed Cortex-A55/A76 cluster.
# SIMD auto-vectorization remains disabled for kernel SIMD-context safety.
KBUILD_CFLAGS += -O3 -mtune=generic -fno-vectorize -fno-slp-vectorize
KBUILD_CFLAGS += -fglobal-isel -Wno-error=global-isel -fbasic-block-address-map
KBUILD_CFLAGS += -mllvm -enable-misched -mllvm -misched-regpressure=true -mllvm -misched-cluster=true
KBUILD_CFLAGS += -mllvm -regalloc=greedy -mllvm -split-spill-mode=speed
KBUILD_CFLAGS += -mllvm -aarch64-enable-ccmp=true -mllvm -aarch64-enable-early-ifcvt=true
KBUILD_CFLAGS += -mllvm -aarch64-enable-condopt=true -mllvm -aarch64-enable-cond-br-tune=true
KBUILD_CFLAGS += -mllvm -aarch64-enable-gisel-ldst-postlegal=true
LDFLAGS_vmlinux += --lto-basic-block-address-map
"""
if marker not in source:
    anchor = "KBUILD_CFLAGS\\t+= -fno-asynchronous-unwind-tables\\n"
    if source.count(anchor) != 1:
        raise SystemExit("could not find unique ARM64 Kbuild compiler-flags insertion point")
    source = source.replace(anchor, anchor + "\\n" + block, 1)
    arch_make.write_text(source)
else:
    start = source.index(marker)
    end = source.find("\\n\\n", start)
    if end < 0:
        end = len(source)
    current = source[start:end]
    for line in block.rstrip().splitlines():
        if line not in current:
            raise SystemExit(f"incomplete existing compiler profile; missing: {line}")

gpu = gpu_make.read_text()
required_gpu_exclusions = (
    "CFLAGS_REMOVE_mtk_gpufreq_plat.o += -O3 -mtune=generic -fno-vectorize -fno-slp-vectorize",
    "CFLAGS_REMOVE_mtk_gpufreq_plat.o += -fglobal-isel -Wno-error=global-isel -fbasic-block-address-map",
    "CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -enable-misched -mllvm -misched-regpressure=true -mllvm -misched-cluster=true",
    "CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -regalloc=greedy -mllvm -split-spill-mode=speed",
    "CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -aarch64-enable-ccmp=true -mllvm -aarch64-enable-early-ifcvt=true",
    "CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -aarch64-enable-condopt=true -mllvm -aarch64-enable-cond-br-tune=true",
    "CFLAGS_REMOVE_mtk_gpufreq_plat.o += -mllvm -aarch64-enable-gisel-ldst-postlegal=true",
    "CFLAGS_REMOVE_mtk_gpufreq_plat.o += -flto=thin -fvisibility=default -fsplit-lto-unit",
)
missing = [line for line in required_gpu_exclusions if line not in gpu]
if missing:
    raise SystemExit("GPU PLL baseline exclusions missing: " + "; ".join(missing))

cfg = defconfig.read_text()
for symbol in ("CONFIG_LTO_CLANG=y", "CONFIG_THINLTO=y"):
    if symbol not in cfg:
        raise SystemExit(f"ThinLTO config missing from fleur_defconfig: {symbol}")

for flag in (
    "-O3", "-mtune=generic", "-fno-vectorize", "-fno-slp-vectorize",
    "-fglobal-isel", "-fbasic-block-address-map", "-mllvm -enable-misched",
    "-mllvm -regalloc=greedy", "-mllvm -split-spill-mode=speed",
    "-mllvm -aarch64-enable-ccmp=true",
    "-mllvm -aarch64-enable-early-ifcvt=true",
    "-mllvm -aarch64-enable-condopt=true",
    "-mllvm -aarch64-enable-cond-br-tune=true",
    "-mllvm -aarch64-enable-gisel-ldst-postlegal=true",
    "--lto-basic-block-address-map",
):
    if flag not in source:
        raise SystemExit(f"compiler profile audit missing flag: {flag}")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(
    "result=PASS\\n"
    "compiler_profile=MEYS_V8.9_AARCH64\\n"
    "optimization=-O3\\n"
    "cpu_tune=generic_for_mixed_A55_A76\\n"
    "global_isel=enabled_with_llvm_fallback\\n"
    "instruction_scheduling=enabled\\n"
    "register_allocation=greedy_with_speed_spill_splitting\\n"
    "branch_optimization=ccmp_early_ifcvt_condopt_cond_br_tune\\n"
    "globalisel_postlegalizer_load_store=enabled\\n"
    "propeller_metadata=basic_block_address_map_only_no_profile_guided_relayout\\n"
    "thinlto=CONFIG_LTO_CLANG_and_CONFIG_THINLTO\\n"
    "vectorization=disabled\\n"
    "isa=common_ARM64_baseline_unchanged\\n"
    "gpu_pll=mtk_gpufreq_plat.o_excluded_from_all_MEYS_compiler_flags_and_ThinLTO\\n"
    "runtime_performance=requires_device_benchmark\\n"
)
print(audit.read_text(), end="")
