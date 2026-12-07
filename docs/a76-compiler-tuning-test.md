Cortex-A76 compiler-tuning experiment

Base: MEYS V8.1 release commit f8a14a72bd67e47d1752d86e5adb9d20bf4f11cc
Toolchain: kernel.org LLVM/Clang 23.1.7
Compiler flag: -mtune=cortex-a76
ISA: unchanged; no -mcpu or -march override.
Scope: KCFLAGS applies to kernel C translation units globally. It does not create a runtime A76-only code path; A55 code is also compiled with this tuning model.
No scheduler, governor, HMP, WALT, or runtime frequency policy changes are part of this experiment.
Expected effect: compiler instruction selection/scheduling cost model may favor Cortex-A76. IPC improvement is not guaranteed.
Required validation: compare IPC, cycles, throughput, latency, thermals, power, and stability on-device at matched frequencies and workloads.
