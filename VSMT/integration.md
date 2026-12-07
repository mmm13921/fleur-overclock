# VSMT Scheduler Integration Matrix

This is an implementation checklist, not evidence that the hooks already exist.

| Subsystem / path | Required review and behavior | Gate |
|---|---|---|
| Enqueue / dequeue | Lane metadata must remain consistent with physical rq ownership and locking | Source audit + stress |
| Wakeup / select_task_rq | Respect affinity, cpuset, online state and physical capacity before lane preference | Wakeup/migration tests |
| Fork / exec | Initialize or inherit lane hints without stale references | Fork/exec stress |
| CFS / EEVDF | Preserve entity eligibility, vruntime/deadline ordering, rb-tree/list invariants and rq accounting | Scheduler semantic audit |
| Load balance / migration | Migrate only between eligible physical CPUs; avoid duplicate load accounting | sched_domain trace review |
| PELT / WALT | Aggregate physical utilization once; no lane-based capacity multiplication | Counter comparison |
| HMP / EAS | Keep physical capacity and MTK topology authoritative | LITTLE/BIG placement tests |
| RT / DL | Preserve class priority, bandwidth and admission semantics; VSMT must not weaken guarantees | RT/DL regression tests |
| Affinity / cpuset / cgroup | Never schedule outside the task's allowed physical mask | Constraint tests |
| CPU hotplug / isolation | Create/destroy lane metadata safely as physical CPUs change state | Hotplug/isolation tests |
| cpufreq / thermal | Frequency and thermal decisions use physical demand/capacity only | Frequency/thermal trace |
| procfs / sysfs | Do not expose lanes as real CPUs or mutate physical topology | Interface audit |

## Required code review

Inspect the exact Fleux V12 definitions and call paths before patching. Do not transplant newer-kernel fields, callbacks or scheduler APIs by name alone. Any patcher must assert exact anchors and fail closed when source differs. Review the generated C source after patching.
