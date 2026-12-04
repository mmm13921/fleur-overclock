.text
.align  4
.global asm_workload
.type asm_workload, %function
// uint64_t asm_workload(uint64_t iterations)
asm_workload:
    mov     x1, #0x5678
    movk    x1, #0x1234, lsl #16
    movk    x1, #0x9abc, lsl #32
    movk    x1, #0xdef0, lsl #48
    mov     x2, #0x4321
    movk    x2, #0xfedc, lsl #16
    movk    x2, #0x8765, lsl #32
    movk    x2, #0x0fed, lsl #48
    mov     x3, #0
    cbz     x0, 2f
1:
    eor     x1, x1, x2, lsl #7
    add     x1, x1, x2, lsr #3
    madd    x2, x1, x2, x1
    eor     x2, x2, x1, ror #13
    add     x3, x3, #1
    subs    x0, x0, #1
    b.ne    1b
2:
    mov     x0, x3
    ret
.size asm_workload, .-asm_workload
