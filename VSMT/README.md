# MEYS VSMT — Software Virtual SMT

Status: **design and integration specification only; not implemented or runtime-validated**.

VSMT is a proposed scheduler-level software abstraction for the MT6781's eight physical CPUs. It must not be described as hardware SMT, Hyper-Threading, 16 physical CPUs, or a source of additional simultaneous execution capacity. A physical core still executes according to its real hardware resources; software lanes can only organize runnable work and improve placement decisions where measurements justify it.

## Scope

- Keep the physical topology unchanged: CPU0–CPU5 are Cortex-A55 LITTLE; CPU6–CPU7 are Cortex-A76 BIG.
- Introduce explicit, opt-in scheduler controls: `sched_vsmt_enable` and `sched_vsmt_nr`. Their exact ABI, defaults, bounds and semantics must be finalized against the target Fleux V12 source before implementation.
- Model logical scheduling lanes as metadata/placement domains attached to physical CPUs, not as Linux CPUs.
- Integrate placement decisions with enqueue/dequeue, wakeup, fork/exec, migration and load balancing.
- Preserve physical capacity accounting and avoid double-counting lane utilization in PELT, WALT, HMP/EAS or frequency selection.
- Keep CFS/EEVDF entity and runqueue invariants, RT/DL behavior, affinity, cpuset and CPU hotplug correct.

## Non-goals

- No fake CPU IDs in `cpu_possible_mask`, `cpu_present_mask`, `cpu_online_mask` or `cpu_active_mask`.
- No claim of hardware SMT or extra parallel execution.
- No doubling of CPU capacity, frequency, PELT/WALT utilization or aggregate `/proc/stat` accounting.
- No changes to unrelated modem, storage, GPU, voltage, thermal or BPF layers.

## Controls (proposed)

| Control | Intended role | Status |
|---|---|---|
| `sched_vsmt_enable` | Master opt-in switch for VSMT placement policy | Not implemented |
| `sched_vsmt_nr` | Requested logical lane count/factor; precise meaning and valid range require source review | Not implemented |

Do not write these controls on a live kernel unless they are confirmed to exist in that exact build. Do not assume values or behavior from the similarly named `sched_vcore_enable` / `sched_nr_cpu` interfaces in the separate Virtual Core experiment.

## Required implementation order

1. Audit the exact Fleux V12 scheduler source and existing MEYS patch stack.
2. Define lane-to-physical-CPU mapping and capacity invariants.
3. Add isolated configuration and sysctl plumbing with strict validation and safe defaults.
4. Implement placement hooks for wakeup, fork, enqueue/dequeue and migration without bypassing affinity or cpuset.
5. Integrate with CFS/EEVDF and audit RT/DL, WALT, HMP/EAS, PELT, hotplug and CPU isolation paths.
6. Add static assertions/audits and a dedicated experimental build workflow.
7. Verify boot, scheduler traces, utilization accounting, frame pacing, thermals and suspend/resume on device.

## Evidence policy

Source audit, patch application, compile, AnyKernel packaging, artifact upload, device boot and runtime correctness are separate evidence levels. Until each stage is verified, keep the feature marked experimental or not implemented.

See [architecture](architecture.md), [scheduler integration matrix](integration.md), [interfaces](interfaces.md) and [validation](validation.md).
