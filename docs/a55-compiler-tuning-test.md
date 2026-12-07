Cortex-A55 compiler-tuning experiment

Base: MEYS V8.1 A76-test branch, boot-confirmed by the user.
Toolchain: kernel.org LLVM/Clang 23.1.7
Compiler flag: -mtune=cortex-a55
ISA: unchanged; no -mcpu or -march override.
Scope: KCFLAGS applies globally to kernel C translation units. This is an A55-tuned comparison image, not a runtime per-cluster dispatch implementation; shared code still runs on both A55 and A76.
MT6781 GPU PLL object remains excluded from the tune override to preserve the verified DDS/posdiv binary signature consumed by apply_gpu_1003.py.
No scheduler, governor, HMP, WALT, or runtime frequency policy changes are part of this experiment.
Expected effect: compiler scheduling/instruction cost model may favor Cortex-A55. IPC improvement is not guaranteed; A76 performance may regress.
Required validation: compare baseline, A76-tuned and A55-tuned images at matched per-cluster frequencies and workloads; record IPC, cycles, throughput, latency, thermals, power and stability.
