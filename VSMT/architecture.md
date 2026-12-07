# VSMT Architecture

## Physical topology

The target MT6781 exposes eight physical CPUs:

| Physical CPU | Core | Cluster |
|---|---|---|
| CPU0–CPU5 | Cortex-A55 | LITTLE |
| CPU6–CPU7 | Cortex-A76 | BIG |

This topology remains authoritative for Linux CPU masks, per-CPU runqueues, sched_domain, cpufreq policies, capacity, affinity, cpuset and hotplug.

## Software lane model

A VSMT lane is a scheduler-side logical scheduling/placement label associated with an existing physical CPU. It is not a CPU device, hardware thread, independent runqueue with independent execution, or additional compute resource.

The implementation must define whether lanes are:
- placement classes within one physical CPU's scheduling domain; or
- logical subqueues/selection metadata feeding the same physical runqueue.

The choice must be justified against the actual 4.19 scheduler locking and CFS/EEVDF structures. Do not create a second independently executing task context on one physical CPU.

## Capacity invariant

For every physical CPU, the total schedulable capacity remains its measured physical capacity. If multiple logical lanes refer to one CPU, their utilization must be aggregated once before capacity/frequency decisions. Lane count must never multiply CPU capacity or permit overcommit beyond the physical CPU's actual execution capability.

## Placement constraints

Every placement candidate must satisfy, in order:
1. task affinity and cpuset/cgroup constraints;
2. CPU online/active and isolation constraints;
3. physical topology and capacity constraints;
4. RT/DL and scheduler-class requirements;
5. VSMT lane preference as a tie-breaker or policy hint, never as permission to violate the preceding constraints.

## Relationship to Virtual Core

`virtual-core/` documents duplicated processor identifiers and procfs accounting for display experiments. VSMT is a separate scheduler design. It must not consume virtual CPU IDs 8–15 as real scheduler CPUs or reuse the Virtual Core display-accounting logic as a scheduling implementation.
