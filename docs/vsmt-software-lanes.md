# MEYS Software VSMT lanes

## Scope

This feature is a software scheduling policy for the MT6781's existing eight CPUs. It is not hardware SMT, does not create execution units, and does not expose additional Linux CPUs.

## Runtime controls

- `/proc/sys/kernel/sched_vsmt_enable`: 1 by default; enables the software lane policy and lane-based CPU-placement tie-break for FAIR wakeups. Set it to 0 to disable placement hints.
- `/proc/sys/kernel/sched_vsmt_ratio`: defaults to 2; accepted range 2–128. At ratio 2, each physical CPU is assigned two software lane identities (two virtual scheduling contexts), but both contexts still share that CPU's single physical runqueue and execution unit. The logical lane namespace is bounded by `nr_cpu_ids * ratio`.

At the default ratio 2, the policy is enabled from boot: tasks receive a stable 16-bit lane identity at fork and are mapped into two software lanes per physical CPU. This is a scheduling/placement abstraction, not simultaneous multithreading. Existing identities are normalized against the current ratio at placement time, so changing the ratio does not require walking or rewriting every task.

## Scheduler integration

- FAIR wakeup placement uses lane preference only when candidates are otherwise equivalent: idle-state exit latency remains the first criterion, and active CPUs are compared by load before the lane tie-break.
- EEVDF retains virtual runtime as its primary ordering key. Lane identity is only a deterministic final tie-break for equal virtual runtimes and equal virtual deadlines.
- The task's lane identity follows it through ordinary migration. Existing affinity masks, EAS/HMP, capacity, utilization, per-CPU runqueues, cgroup hierarchy, and EEVDF weights remain authoritative.

## Deliberate non-goals

There are no independent hardware threads, per-lane physical runqueues, independent execution capacity, or lane-specific CPU utilization. The two virtual lanes cannot execute two tasks simultaneously on one physical core; they influence placement tie-breaks and EEVDF ordering only. Creating separate independent EEVDF runqueues would not create parallel execution resources on MT6781 and would risk breaking Linux's per-CPU runqueue, group scheduling, and fairness invariants. This implementation therefore uses shared physical runqueues and bounded software tie-breaks.

## Validation

The build emits `vsmt-audit.txt`. A PASS confirms that the source hooks and sysctls were applied; it does not replace compiler validation, device boot testing, or runtime scheduler benchmarking.
