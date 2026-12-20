# Delayed dequeue port map — Fleux V12 / 4.19 to Linux 6.18

The implementation described here is now present in `eevdf/patches/0002-delayed-dequeue-618.py`. This file records how upstream Linux 6.18 lifecycle semantics are adapted to Fleux V12's 4.19 scheduler ABI and legacy accounting. It is not a runtime-validation report.

## 1. Scheduler-core contract

| Area | Fleux V12 / 4.19 baseline | Ported adaptation |
|---|---|---|
| `sched_class.dequeue_task` | void callback | bool callback across fair, RT, DL, stop and idle classes |
| Fair dequeue callback | void `dequeue_task_fair()` | returns false only while the fair task entity remains delayed; true after actual removal |
| Block path | `deactivate_task()` unconditionally dequeues | `block_task()` invokes `__block_task()` only after a real dequeue |
| Generic queue bookkeeping | tied to ordinary enqueue/dequeue | delayed enqueue/dequeue avoids duplicate PSI, uclamp, sched-info and load accounting |
| Special states | ordinary sleep/dequeue path | frozen, parked, stopped, traced, dead and migration paths are explicitly separated |

The upstream bool contract is adapted as a complete scheduler-core transition. The fair callback return type is not changed in isolation.

## 2. Fair entity lifecycle

| Linux 6.18 concept | Fleux V12 adaptation |
|---|---|
| `sched_delayed` | state added to task and group `sched_entity` |
| `set_delayed()` / `clear_delayed()` | task and group lifecycle with PELT and hierarchical runnable accounting |
| bool `dequeue_entity()` | returns whether entity was actually removed; ordinary ineligible sleep can defer removal |
| `DEQUEUE_DELAYED` | explicit final-removal reason; prevents a delayed entity from being delayed again |
| `finish_delayed_dequeue_entity()` | clears delayed state and applies `DELAY_ZERO` at final dequeue |
| `pick_next_entity()` | delayed task selection invokes fair final dequeue; delayed group selection performs hierarchical group cleanup |
| `requeue_delayed_entity()` | wake reactivation clears lag/state and restores removed ancestor group entities |
| `enqueue_task_fair()` | remote/local wake, migration and delayed requeue are separated; MTK/EAS/WALT hooks are retained |
| `dequeue_task_fair()` | task and group entity removal preserve Fleux 4.19 `h_nr_running` and `nr_running` semantics |

## 3. Legacy accounting invariants

Fleux V12 uses `h_nr_running` and `cfs_rq->nr_running`; Linux 6.18 has newer distinctions such as `h_nr_runnable`, `h_nr_queued` and `nr_queued`. These counters are not interchangeable, so the port retains the 4.19 fields and explicitly accounts for delayed entities.

The implementation covers:
- delayed tasks remain on the EEVDF timeline but stop contributing to runnable/PELT counts;
- delayed group entities remain represented until eligibility, then are removed with ancestor cleanup;
- wakeup reactivates task and group entities exactly once, including when a group entity was already removed from its parent tree;
- migration preserves delayed state while transferring entity ownership between runqueues;
- throttled CFS hierarchies stop runnable-count propagation at the throttle boundary and resume through unthrottle;
- PELT, util-est, schedtune, HMP heavy-task counts, overutilized state and bandwidth leaf lists retain their legacy ownership.

The implementation does not rename old counters or substitute newer accounting fields textually.

## 4. Implemented state transitions

1. Only ordinary ineligible fair sleep dequeue can enter delayed state.
2. Frozen, parked, stopped, traced, dead, migration and throttle paths use the real dequeue path.
3. A delayed task or group entity remains on the EEVDF timeline but is excluded from runnable accounting.
4. A delayed entity selected by EEVDF or NEXT_BUDDY is finalized; delayed group entities cascade cleanup through empty ancestors.
5. A wakeup reactivates delayed entities, restores missing group ancestors, and handles both remote and local wake paths.
6. Migration preserves delayed flags while removing entities from the source runqueue and restoring them on the destination.
7. `DELAY_ZERO` clips positive lag on the defined reactivation/finalization transitions.
8. Delayed entities cannot preempt as ordinary runnable tasks.

## 5. Validation boundary

The patcher and its targeted structural checks passed in the first CI attempt. The complete audit then stopped on an audit-script input-map error (missing RT/DL/stop/idle source entries); that audit-script defect has been fixed.

Still required:
- full source audit pass on the corrected audit script;
- target `fleur_defconfig` compile and AnyKernel3 packaging;
- scheduler runtime stress testing;
- device boot and wake/migration/throttle validation on Redmi Note 11S 4G.

A structural audit or successful compile alone is not a runtime or boot guarantee.

Upstream reference: https://github.com/torvalds/linux/blob/v6.18/kernel/sched/fair.c
