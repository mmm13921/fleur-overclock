#include <jni.h>
#include <stdint.h>
#include <time.h>
#include <pthread.h>
#include <unistd.h>
#include <stdlib.h>

extern uint64_t asm_workload(uint64_t iterations);

static uint64_t now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (uint64_t)t.tv_sec * 1000000000ULL + (uint64_t)t.tv_nsec;
}

typedef struct {
    uint64_t deadline;
    uint64_t iterations;
} worker_data;

static void *assembly_worker(void *opaque) {
    worker_data *w = (worker_data *)opaque;
    uint64_t total = 0;
    while (now_ns() < w->deadline) {
        total += asm_workload(100000);
    }
    w->iterations = total;
    return NULL;
}

JNIEXPORT jlongArray JNICALL
Java_dev_meysam_cputhrottlingasm_MainActivity_runAssembly(
        JNIEnv *env, jobject thiz, jint requested_threads, jlong duration_ms) {
    (void)thiz;
    if (requested_threads < 1) requested_threads = 1;

    long online = sysconf(_SC_NPROCESSORS_ONLN);
    if (online < 1) online = 1;
    // Keep the OS thread count bounded; the UI still accepts 1..10000 requested workers.
    int max_workers = (int)(online * 2);
    if (max_workers > 64) max_workers = 64;
    if (max_workers < 1) max_workers = 1;
    int workers = requested_threads < max_workers ? requested_threads : max_workers;

    pthread_t *threads = (pthread_t *)calloc((size_t)workers, sizeof(pthread_t));
    worker_data *data = (worker_data *)calloc((size_t)workers, sizeof(worker_data));
    if (!threads || !data) {
        free(threads);
        free(data);
        return NULL;
    }

    uint64_t start = now_ns();
    uint64_t deadline = start + (uint64_t)duration_ms * 1000000ULL;
    int created = 0;
    for (int i = 0; i < workers; ++i) {
        data[i].deadline = deadline;
        data[i].iterations = 0;
        if (pthread_create(&threads[i], NULL, assembly_worker, &data[i]) == 0) {
            created++;
        } else {
            break;
        }
    }

    uint64_t total = 0;
    for (int i = 0; i < created; ++i) {
        pthread_join(threads[i], NULL);
        total += data[i].iterations;
    }
    uint64_t elapsed = now_ns() - start;

    jlong values[3] = {(jlong)total, (jlong)elapsed, (jlong)created};
    jlongArray out = (*env)->NewLongArray(env, 3);
    if (out) (*env)->SetLongArrayRegion(env, out, 0, 3, values);
    free(threads);
    free(data);
    return out;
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
