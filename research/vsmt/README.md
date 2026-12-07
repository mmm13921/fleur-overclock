# Software virtual scheduling lanes (VSMT) — research and implementation gate

## Baseline

- Device: Redmi Note 11S 4G / MediaTek MT6781.
- Kernel source: Fleux V12, Linux 4.19.325.
- Project baseline: MEYS V7.8 build commit `59b91f889b88de3cbd59b4a532136a5f2dc21dd9` (the release artifact was compiled from this commit).
- Physical CPUs remain CPU0–CPU7. Do not change `CONFIG_NR_CPUS`, CPU IDs, device-tree topology, cpufreq policies, thermal masks, IRQ masks, or CPU capacity to simulate extra CPUs.

## Research result

No validated Linux implementation was found that creates hardware-equivalent SMT execution on a processor without SMT execution resources.

Relevant prior art:

1. Linux `sched_ext` (introduced much later than this 4.19 tree) exposes a programmable scheduling interface and lets schedulers group physical CPUs and defer CPU selection. It is not a drop-in backport for this kernel and does not create extra execution contexts.
2. Linux core scheduling coordinates task selection across existing hardware SMT siblings. It assumes real sibling CPUs and is not software SMT.
3. Linux fair group scheduling provides hierarchical scheduling entities/runqueues, but those groups are accounting and fairness domains inside the existing per-CPU runqueue hierarchy. They do not create independently executing CPUs.
4. Research schedulers for asymmetric CPUs and SMT-aware scheduling account for shared physical resources; they do not manufacture parallel execution capacity.

## Source audit observations (Fleux V12)

- `struct rq` and the root `struct cfs_rq` are per physical CPU.
- CFS enqueue/dequeue enters through `enqueue_task_fair()` / `dequeue_task_fair()`.
- Fair task dispatch enters through `pick_next_task_fair()`.
- New-task placement is selected in `wake_up_new_task()` through `select_task_rq()`; fair placement and EAS are in `fair.c`.
- `task_struct` owns one scheduler entity (`se`) and one current CPU assignment. A lane counter alone cannot create another runnable execution context.

## Proposed semantics

The requested controls are:

- `/proc/sys/kernel/sched_vsmt_enable`: 0 or 1; default 0 until device validation.
- `/proc/sys/kernel/sched_vsmt_ratio`: 2–128 software lanes per physical CPU; default 2 when enabled.

The ratio is the number of software scheduling/fairness lanes per physical CPU. On this eight-CPU device, ratio 2 means 16 total lanes, ratio 4 means 32, and ratio 128 means 1024. Lanes are dispatched over the same eight physical CPUs. A lane must never be reported as a Linux logical CPU and must never increase CPU capacity, utilization, frequency demand, or physical parallelism.

## Implementation constraints

- Preserve the eight physical CPUs and existing CPU numbering.
- Preserve WALT accounting, EEVDF/CFS fairness, HMP/EAS placement, cpufreq, thermal and cpuset semantics.
- Do not route RT or deadline tasks through an experimental fair-class lane path.
- Lane membership and queue state must be initialized on fork, migrated safely, and cleaned up on task exit.
- Any shared lane data must have explicit locking/RCU lifetime rules and bounded hot-path overhead.
- Runtime writes to the lane count must be transactional; do not resize live queues without a safe quiesce/rebuild protocol.
- Disabled mode must be a true fast-path bypass with stock scheduling behavior.

## Validation gate

Before enabling a runtime feature, the implementation must pass:

1. Static audit of all enqueue, dequeue, wakeup, fork, migration, exit and pick-next paths.
2. Build-time tests with the exact Fleux V12 source commit pinned by the existing build script.
3. Locking/lifetime review, including CPU hotplug and task migration.
4. Tests showing `sched_vsmt_ratio` values 8, 16, 32, 128 and 1024 do not alter `nr_cpu_ids`, CPU masks, capacity or cpufreq topology.
5. Runtime stress tests for fork/exit storms, wakeup/migration, cgroup changes, CPU hotplug, RT/DL coexistence and sustained game workloads.
6. Device validation before enabling by default.

## Current status

MEYS V7.8 provides task lane IDs, FAIR wakeup tie-breaks and EEVDF equal-vruntime tie-breaks. The V7.9 experiment adds a physical-pair balancing level, preserves the existing capacity-cluster level, marks the full-system top level as SD_VSMT (domain2), and adds bounded mode-2 lane-aware FAIR task selection in that domain. These changes remain experimental until the exact Fleux V12 build, runtime domain-tree inspection and device stress tests pass.
