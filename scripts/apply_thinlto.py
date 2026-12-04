#!/usr/bin/env python3
"""Enable a guarded ThinLTO Kbuild path for the pinned Android Clang toolchain."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

BLOCK = """# MEYS experimental ThinLTO (Android Clang + LLD only).
ifeq ($(MEYS_LTO),thin)
ifneq ($(CC),clang)
$(error MEYS_LTO=thin requires Clang)
endif
# Put ThinLTO in KBUILD_CFLAGS so Linux 4.19 per-file CFLAGS_REMOVE
# exclusions are applied before modkern_cflags are appended.
KBUILD_CFLAGS += -flto=thin -fvisibility=default $(call cc-option,-fsplit-lto-unit)
KBUILD_LDFLAGS += --thinlto-cache-dir=$(objtree)/.thinlto-cache -mllvm -import-instr-limit=5
KBUILD_LDFLAGS_MODULE += -mllvm -import-instr-limit=5
endif

"""

EXCLUSIONS = {
    "kernel/Makefile": """# MEYS ThinLTO: generated bounds.s must remain native assembler text.
CFLAGS_REMOVE_bounds.o += -flto=thin
""",
    "arch/arm64/kernel/Makefile": """# MEYS ThinLTO: asm-offsets.s is a generated native-assembly interface.
CFLAGS_REMOVE_asm-offsets.o += -flto=thin
""",
    "scripts/mod/Makefile": """# MEYS ThinLTO: empty.o is inspected by llvm-objdump as a native ELF probe.
CFLAGS_REMOVE_empty.o += -flto=thin
""",
}

CC_S_C_OLD = "cmd_cc_s_c = $(CC) $(c_flags) $(DISABLE_LTO) -fverbose-asm -S -o $@ $<"
CC_S_C_NEW = "cmd_cc_s_c = $(CC) $(c_flags) -fno-lto -fverbose-asm -S -o $@ $<"


def check_toolchain():
    clang = shutil.which("clang")
    lld = shutil.which("ld.lld")
    if not clang or not lld:
        raise SystemExit("ThinLTO requires clang and ld.lld in PATH")
    with tempfile.TemporaryDirectory(prefix="meys-lto-") as td:
        src = Path(td) / "probe.c"
        obj = Path(td) / "probe.o"
        src.write_text("int meys_lto_probe(int x) { return x * 3; }\n")
        p = subprocess.run([clang, "-flto=thin", "-fvisibility=default", "-c", str(src), "-o", str(obj)],
                           text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if p.returncode:
            raise SystemExit("Clang ThinLTO compile probe failed:\n" + p.stdout)
        p = subprocess.run([lld, "--help"], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if p.returncode or "thinlto-cache-dir" not in p.stdout:
            raise SystemExit("LLD lacks ThinLTO cache support")


def ensure_block(path, block, marker):
    if not path.is_file():
        raise SystemExit("Required Kbuild file missing: " + str(path))
    data = path.read_text()
    if marker not in data:
        path.write_text(data.rstrip() + "\n\n" + block)
    if marker not in path.read_text():
        raise SystemExit("Kbuild exclusion verification failed: " + str(path))


def patch_generated_assembly(source):
    path = source / "scripts/Makefile.build"
    if not path.is_file():
        raise SystemExit("Required Kbuild rule file missing: " + str(path))
    data = path.read_text()
    if CC_S_C_OLD in data:
        data = data.replace(CC_S_C_OLD, CC_S_C_NEW, 1)
        path.write_text(data)
    elif CC_S_C_NEW not in data:
        raise SystemExit("Linux 4.19 C-to-assembly rule not found; refusing unsafe ThinLTO build")
    if CC_S_C_NEW not in path.read_text():
        raise SystemExit("Generated assembly no-LTO rule verification failed")


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: apply_thinlto.py SOURCE AUDIT")
    source, audit = Path(sys.argv[1]), Path(sys.argv[2])
    makefile = source / "Makefile"
    text = makefile.read_text()
    if "MEYS experimental ThinLTO (Android Clang + LLD only)." not in text:
        anchor = "ifdef CONFIG_LD_DEAD_CODE_DATA_ELIMINATION"
        if anchor not in text:
            raise SystemExit("Kbuild insertion anchor missing; refusing partial LTO patch")
        text = text.replace(anchor, BLOCK + anchor, 1)
        makefile.write_text(text)
    for rel, block in EXCLUSIONS.items():
        marker = block.splitlines()[0]
        ensure_block(source / rel, block, marker)
    patch_generated_assembly(source)
    check_toolchain()
    if "MEYS_LTO=thin" not in makefile.read_text():
        raise SystemExit("ThinLTO Kbuild hook verification failed")
    audit.parent.mkdir(parents=True, exist_ok=True)
    audit.write_text(
        "result=PASS\n"
        "mode=ThinLTO\n"
        "compiler=clang\n"
        "linker=ld.lld\n"
        "compile_flag=KBUILD_CFLAGS:-flto=thin\n"
        "generated_assembly=scripts/Makefile.build:-fno-lto\n"
        "link_flag=--thinlto-cache-dir\n"
        "bootstrap_exclusions=kernel/bounds.o,arch/arm64/kernel/asm-offsets.o,scripts/mod/empty.o\n"
        "profile_guided_optimizations=not_enabled_requires_device_profile\n"
        "bolt=not_enabled_requires_perf2bolt_fdata\n"
        "mlgo=not_enabled_requires_compatible_model\n"
    )
    print(audit.read_text(), end="")


if __name__ == "__main__":
    main()
