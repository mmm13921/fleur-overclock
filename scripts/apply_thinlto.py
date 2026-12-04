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

CC_S_C_PATTERN = re.compile(r"(?m)^cmd_cc_s_c\\s*=.*$")
CC_S_C_NEW = "cmd_cc_s_c       = $(CC) $(filter-out -flto=thin,$(c_flags)) -fno-lto -fverbose-asm -S -o $@ $<"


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
    matches = list(CC_S_C_PATTERN.finditer(data))
    if len(matches) != 1:
        if len(matches) == 1 and CC_S_C_NEW in matches[0].group(0):
            return
        raise SystemExit("Expected exactly one Linux 4.19 C-to-assembly rule; found " + str(len(matches)))
    old = matches[0].group(0)
    if old != CC_S_C_NEW:
        data = data[:matches[0].start()] + CC_S_C_NEW + data[matches[0].end():]
        path.write_text(data)
    if len(CC_S_C_PATTERN.findall(path.read_text())) != 1 or CC_S_C_NEW not in path.read_text():
        raise SystemExit("Generated assembly no-LTO rule verification failed")

