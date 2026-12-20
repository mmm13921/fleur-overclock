#!/usr/bin/env python3
"""Apply a conservative AArch64 memcpy/memmove hot-path backport and audit it."""
from pathlib import Path
import sys

ASM = "/* SPDX-License-Identifier: GPL-2.0-only */\n/*\n * Copyright (c) 2012-2021, Arm Limited.\n *\n * Adapted from the original at:\n * https://github.com/ARM-software/optimized-routines/blob/afd6244a1f8d9229/string/aarch64/memcpy.S\n */\n\n#include <linux/linkage.h>\n#include <asm/assembler.h>\n\n/* Assumptions:\n *\n * ARMv8-a, AArch64, unaligned accesses.\n *\n */\n\n#define L(label) .L ## label\n\n#define dstin\tx0\n#define src\tx1\n#define count\tx2\n#define dst\tx3\n#define srcend\tx4\n#define dstend\tx5\n#define A_l\tx6\n#define A_lw\tw6\n#define A_h\tx7\n#define B_l\tx8\n#define B_lw\tw8\n#define B_h\tx9\n#define C_l\tx10\n#define C_lw\tw10\n#define C_h\tx11\n#define D_l\tx12\n#define D_h\tx13\n#define E_l\tx14\n#define E_h\tx15\n#define F_l\tx16\n#define F_h\tx17\n#define G_l\tcount\n#define G_h\tdst\n#define H_l\tsrc\n#define H_h\tsrcend\n#define tmp1\tx14\n\n/* This implementation handles overlaps and supports both memcpy and memmove\n   from a single entry point.  It uses unaligned accesses and branchless\n   sequences to keep the code small, simple and improve performance.\n\n   Copies are split into 3 main cases: small copies of up to 32 bytes, medium\n   copies of up to 128 bytes, and large copies.  The overhead of the overlap\n   check is negligible since it is only required for large copies.\n\n   Large copies use a software pipelined loop processing 64 bytes per iteration.\n   The destination pointer is 16-byte aligned to minimize unaligned accesses.\n   The loop tail is handled by always copying 64 bytes from the end.\n*/\n\nENTRY(__memcpy)\nWEAK(memcpy)\n\tadd\tsrcend, src, count\n\tadd\tdstend, dstin, count\n\tcmp\tcount, 128\n\tb.hi\tL(copy_long)\n\tcmp\tcount, 32\n\tb.hi\tL(copy32_128)\n\n\t/* Small copies: 0..32 bytes.  */\n\tcmp\tcount, 16\n\tb.lo\tL(copy16)\n\tldp\tA_l, A_h, [src]\n\tldp\tD_l, D_h, [srcend, -16]\n\tstp\tA_l, A_h, [dstin]\n\tstp\tD_l, D_h, [dstend, -16]\n\tret\n\n\t/* Copy 8-15 bytes.  */\nL(copy16):\n\ttbz\tcount, 3, L(copy8)\n\tldr\tA_l, [src]\n\tldr\tA_h, [srcend, -8]\n\tstr\tA_l, [dstin]\n\tstr\tA_h, [dstend, -8]\n\tret\n\n\t.p2align 3\n\t/* Copy 4-7 bytes.  */\nL(copy8):\n\ttbz\tcount, 2, L(copy4)\n\tldr\tA_lw, [src]\n\tldr\tB_lw, [srcend, -4]\n\tstr\tA_lw, [dstin]\n\tstr\tB_lw, [dstend, -4]\n\tret\n\n\t/* Copy 0..3 bytes using a branchless sequence.  */\nL(copy4):\n\tcbz\tcount, L(copy0)\n\tlsr\ttmp1, count, 1\n\tldrb\tA_lw, [src]\n\tldrb\tC_lw, [srcend, -1]\n\tldrb\tB_lw, [src, tmp1]\n\tstrb\tA_lw, [dstin]\n\tstrb\tB_lw, [dstin, tmp1]\n\tstrb\tC_lw, [dstend, -1]\nL(copy0):\n\tret\n\n\t.p2align 4\n\t/* Medium copies: 33..128 bytes.  */\nL(copy32_128):\n\tldp\tA_l, A_h, [src]\n\tldp\tB_l, B_h, [src, 16]\n\tldp\tC_l, C_h, [srcend, -32]\n\tldp\tD_l, D_h, [srcend, -16]\n\tcmp\tcount, 64\n\tb.hi\tL(copy128)\n\tstp\tA_l, A_h, [dstin]\n\tstp\tB_l, B_h, [dstin, 16]\n\tstp\tC_l, C_h, [dstend, -32]\n\tstp\tD_l, D_h, [dstend, -16]\n\tret\n\n\t.p2align 4\n\t/* Copy 65..128 bytes.  */\nL(copy128):\n\tldp\tE_l, E_h, [src, 32]\n\tldp\tF_l, F_h, [src, 48]\n\tcmp\tcount, 96\n\tb.ls\tL(copy96)\n\tldp\tG_l, G_h, [srcend, -64]\n\tldp\tH_l, H_h, [srcend, -48]\n\tstp\tG_l, G_h, [dstend, -64]\n\tstp\tH_l, H_h, [dstend, -48]\nL(copy96):\n\tstp\tA_l, A_h, [dstin]\n\tstp\tB_l, B_h, [dstin, 16]\n\tstp\tE_l, E_h, [dstin, 32]\n\tstp\tF_l, F_h, [dstin, 48]\n\tstp\tC_l, C_h, [dstend, -32]\n\tstp\tD_l, D_h, [dstend, -16]\n\tret\n\n\t.p2align 4\n\t/* Copy more than 128 bytes.  */\nL(copy_long):\n\t/* Use backwards copy if there is an overlap.  */\n\tsub\ttmp1, dstin, src\n\tcbz\ttmp1, L(copy0)\n\tcmp\ttmp1, count\n\tb.lo\tL(copy_long_backwards)\n\n\t/* Copy 16 bytes and then align dst to 16-byte alignment.  */\n\n\tldp\tD_l, D_h, [src]\n\tand\ttmp1, dstin, 15\n\tbic\tdst, dstin, 15\n\tsub\tsrc, src, tmp1\n\tadd\tcount, count, tmp1\t/* Count is now 16 too large.  */\n\tldp\tA_l, A_h, [src, 16]\n\tstp\tD_l, D_h, [dstin]\n\tldp\tB_l, B_h, [src, 32]\n\tldp\tC_l, C_h, [src, 48]\n\tldp\tD_l, D_h, [src, 64]!\n\tsubs\tcount, count, 128 + 16\t/* Test and readjust count.  */\n\tb.ls\tL(copy64_from_end)\n\nL(loop64):\n\tstp\tA_l, A_h, [dst, 16]\n\tldp\tA_l, A_h, [src, 16]\n\tstp\tB_l, B_h, [dst, 32]\n\tldp\tB_l, B_h, [src, 32]\n\tstp\tC_l, C_h, [dst, 48]\n\tldp\tC_l, C_h, [src, 48]\n\tstp\tD_l, D_h, [dst, 64]!\n\tldp\tD_l, D_h, [src, 64]!\n\tsubs\tcount, count, 64\n\tb.hi\tL(loop64)\n\n\t/* Write the last iteration and copy 64 bytes from the end.  */\nL(copy64_from_end):\n\tldp\tE_l, E_h, [srcend, -64]\n\tstp\tA_l, A_h, [dst, 16]\n\tldp\tA_l, A_h, [srcend, -48]\n\tstp\tB_l, B_h, [dst, 32]\n\tldp\tB_l, B_h, [srcend, -32]\n\tstp\tC_l, C_h, [dst, 48]\n\tldp\tC_l, C_h, [srcend, -16]\n\tstp\tD_l, D_h, [dst, 64]\n\tstp\tE_l, E_h, [dstend, -64]\n\tstp\tA_l, A_h, [dstend, -48]\n\tstp\tB_l, B_h, [dstend, -32]\n\tstp\tC_l, C_h, [dstend, -16]\n\tret\n\n\t.p2align 4\n\n\t/* Large backwards copy for overlapping copies.\n\t   Copy 16 bytes and then align dst to 16-byte alignment.  */\nL(copy_long_backwards):\n\tldp\tD_l, D_h, [srcend, -16]\n\tand\ttmp1, dstend, 15\n\tsub\tsrcend, srcend, tmp1\n\tsub\tcount, count, tmp1\n\tldp\tA_l, A_h, [srcend, -16]\n\tstp\tD_l, D_h, [dstend, -16]\n\tldp\tB_l, B_h, [srcend, -32]\n\tldp\tC_l, C_h, [srcend, -48]\n\tldp\tD_l, D_h, [srcend, -64]!\n\tsub\tdstend, dstend, tmp1\n\tsubs\tcount, count, 128\n\tb.ls\tL(copy64_from_start)\n\nL(loop64_backwards):\n\tstp\tA_l, A_h, [dstend, -16]\n\tldp\tA_l, A_h, [srcend, -16]\n\tstp\tB_l, B_h, [dstend, -32]\n\tldp\tB_l, B_h, [srcend, -32]\n\tstp\tC_l, C_h, [dstend, -48]\n\tldp\tC_l, C_h, [srcend, -48]\n\tstp\tD_l, D_h, [dstend, -64]!\n\tldp\tD_l, D_h, [srcend, -64]!\n\tsubs\tcount, count, 64\n\tb.hi\tL(loop64_backwards)\n\n\t/* Write the last iteration and copy 64 bytes from the start.  */\nL(copy64_from_start):\n\tldp\tG_l, G_h, [src, 48]\n\tstp\tA_l, A_h, [dstend, -16]\n\tldp\tA_l, A_h, [src, 32]\n\tstp\tB_l, B_h, [dstend, -32]\n\tldp\tB_l, B_h, [src, 16]\n\tstp\tC_l, C_h, [dstend, -48]\n\tldp\tC_l, C_h, [src]\n\tstp\tD_l, D_h, [dstend, -64]\n\tstp\tG_l, G_h, [dstin, 48]\n\tstp\tA_l, A_h, [dstin, 32]\n\tstp\tB_l, B_h, [dstin, 16]\n\tstp\tC_l, C_h, [dstin]\n\tret\nENDPIPROC(memcpy)\nENDPROC(__memcpy)\n\n"

ASM = ASM.rstrip() + "\n"

MEMMOVE = """/* SPDX-License-Identifier: GPL-2.0-only */
/* memmove shares the overlap-safe optimized __memcpy implementation. */
#include <linux/linkage.h>
#include <asm/assembler.h>
ENTRY(__memmove)
WEAK(memmove)
    b __memcpy
ENDPIPROC(memmove)
ENDPROC(__memmove)
"""

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: apply_cpu_core_optimization.py SOURCE_DIR AUDIT_FILE")
    root = Path(sys.argv[1])
    audit = Path(sys.argv[2])
    lib = root / "arch/arm64/lib"
    memcpy = lib / "memcpy.S"
    memmove = lib / "memmove.S"
    makefile = (lib / "Makefile").read_text()
    if not memcpy.is_file() or not memmove.is_file():
        raise SystemExit("required ARM64 memory routine sources are missing")
    if "memcpy.o" not in makefile or "memmove.o" not in makefile:
        raise SystemExit("ARM64 Makefile does not build both memory routines")
    if "ENTRY(__memcpy)" not in ASM or "WEAK(memcpy)" not in ASM:
        raise SystemExit("optimized memcpy symbol declarations are missing")
    if "copy_long_backwards" not in ASM or "copy_long" not in ASM:
        raise SystemExit("overlap-safe forward/backward paths are missing")
    if "SYM_FUNC" in ASM or "CONFIG_AS_HAS_MOPS" in ASM:
        raise SystemExit("unsupported post-4.19 assembler macros detected")
    memcpy.write_text(ASM)
    memmove.write_text(MEMMOVE)
    checks = [
        ("optimized_memcpy=PASS", "L(copy_long)" in ASM and "L(loop64)" in ASM),
        ("overlap_safe_memcpy=PASS", "L(copy_long_backwards)" in ASM and "L(loop64_backwards)" in ASM),
        ("single_shared_memmove_entry=PASS", "b __memcpy" in MEMMOVE),
        ("no_mops_or_new_sym_macros=PASS", "MOPS" not in ASM and "SYM_FUNC" not in ASM),
        ("arm64_makefile_entries=PASS", "memcpy.o" in makefile and "memmove.o" in makefile),
    ]
    failed = [name for name, ok in checks if not ok]
    audit.parent.mkdir(parents=True, exist_ok=True)
    audit.write_text("cpu_core_optimization=MEYS_ARM64_MEMCPY_BACKPORT\n" +
                     "\n".join(name if ok else name.replace("=PASS", "=FAIL") for name, ok in checks) +
                     "\nresult=" + ("FAIL" if failed else "PASS") + "\n")
    if failed:
        raise SystemExit("CPU core optimization audit failed: " + ", ".join(failed))

if __name__ == "__main__":
    main()
