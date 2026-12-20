/* SPDX-License-Identifier: GPL-2.0-only */
/* memmove shares the overlap-safe optimized __memcpy implementation. */
#include <linux/linkage.h>
#include <asm/assembler.h>
ENTRY(__memmove)
WEAK(memmove)
    b __memcpy
ENDPIPROC(memmove)
ENDPROC(__memmove)
