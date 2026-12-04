#include <jni.h>
#include <stdint.h>
#include <time.h>

extern uint64_t asm_workload(uint64_t iterations);

static uint64_t now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (uint64_t)t.tv_sec * 1000000000ULL + (uint64_t)t.tv_nsec;
}

JNIEXPORT jlong JNICALL
Java_dev_meysam_cputhrottlingasm_MainActivity_runAssembly(JNIEnv *env, jobject thiz, jlong duration_ms) {
    (void)env; (void)thiz;
    uint64_t end = now_ns() + (uint64_t)duration_ms * 1000000ULL;
    uint64_t total = 0;
    while (now_ns() < end) total += asm_workload(100000);
    return (jlong)total;
}

JNIEXPORT jlong JNICALL
Java_dev_meysam_cputhrottlingasm_MainActivity_runNativeC(JNIEnv *env, jobject thiz, jlong duration_ms) {
    (void)env; (void)thiz;
    uint64_t end = now_ns() + (uint64_t)duration_ms * 1000000ULL;
    volatile uint64_t a=0x123456789abcdefULL, b=0xfedcba987654321ULL;
    uint64_t n=0;
    while (now_ns() < end) {
        for (int i=0;i<100000;i++) { a = (a ^ (b << 7)) + (b >> 3) + 0x9e3779b97f4a7c15ULL; b ^= a * 0x100000001b3ULL; }
        n += 100000;
    }
    return (jlong)n;
}
