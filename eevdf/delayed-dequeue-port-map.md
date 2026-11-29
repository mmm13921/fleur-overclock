# Delayed dequeue port map — Fleux V12 / 4.19 to Linux 6.18

This is the implementation map for the next EEVDF layer. It records source-level differences observed in Fleux V12 `v12` and upstream Linux `v6.18`; it is not a claim that delayed dequeue is implemented.

## 1. Scheduler-core contract is the first blocker

| Area | Fleux V12 / 4.19 | Linux 6.18 | Port requirement |
|---|---|---|---|
| `sched_class.dequeue_task` contract | void callback | bool callback | Decide how to represent deferred dequeue without breaking all scheduler classes; trace generic `dequeue_task()`, `deactivate_task()`, schedule/block paths and class callbacks before changing the interface |
| Fair dequeue callback | `static void dequeue_task_fair(...)` | `static bool dequeue_task_fair(...)` | Fair class must report whether the task was actually deactivated |
| Block path | `deactivate_task()` unconditionally calls `dequeue_task()`; generic block path follows old 4.19 contract | `block_task()` calls `dequeue_task()` and invokes `__block_task()` only when dequeue returns true | Preserve task state, on-rq accounting and wakeup ordering when the fair entity is delayed |
| Generic runqueue count | `nr_running` adjusted through generic activation/deactivation | modern delayed path separates queued/runnable counts | Avoid decrementing global counts for a task whose fair entity remains queued |

**Do not simply change the fair callback return type.** The 4.19 scheduler-class ABI and every caller must be audited together. The upstream bool contract is tied to generic block/schedule state transitions.

## 2. Fair scheduler lifecycle mapping

| Linux 6.18 path | Fleux V12 baseline | Required adaptation |
|---|---|---|
| `set_delayed()` / `clear_delayed()` | Absent | Add delayed state and carefully adjust hierarchical runnable accounting |
| `dequeue_entity()` returns bool | Existing function returns void | Add eligibility test, delayed-state handling and a distinct actual-dequeue result |
| `DEQUEUE_DELAYED` | Absent | Add a dedicated flag and ensure it bypasses the initial delay decision |
| `finish_delayed_dequeue_entity()` | Absent | Clear delayed state and apply DELAY_ZERO only at the correct final transition |
| `pick_next_entity(rq, cfs_rq)` | Existing signature is `pick_next_entity(cfs_rq, curr)` | Handle selected delayed entities and avoid dereferencing an entity after its hierarchy has been dequeued |
| `requeue_delayed_entity()` | Absent | Restore delayed tasks on wakeup without double-counting or bypassing lag |
| `enqueue_task_fair()` | Existing 4.19 HMP/schedtune/MTK accounting | Integrate delayed wakeup before normal enqueue; preserve MTK and EAS/WALT side effects |
| `dequeue_task_fair()` | Existing void callback with `h_nr_running` updates | Adapt return semantics and hierarchical counters without importing newer accounting blindly |

## 3. Accounting mismatch

Fleux V12 uses the older `h_nr_running` hierarchy and `cfs_rq->nr_running` conventions. Linux 6.18 delayed dequeue relies on newer distinctions including `h_nr_runnable`, `h_nr_queued`, `nr_queued`, and idle-task accounting.

These counters are not interchangeable. The port must define and prove the invariant for each level:
- runnable tasks versus entities still queued for EEVDF competition;
- delayed entities that remain on the fair timeline but are no longer runnable;
- group entities whose child cfs_rq has no queued tasks;
- throttled groups and CFS bandwidth transitions;
- migration and wakeup/requeue without transient double accounting.

Do not rename `h_nr_running` to `h_nr_runnable` as a textual substitution. The old HMP, PELT, schedtune and MTK paths must retain their intended semantics.

## 4. Required state transitions

1. A sleeping, ineligible fair entity may be marked delayed only for ordinary sleep dequeue.
2. Special task states and throttle paths must use the real dequeue path, not delayed dequeue.
3. A delayed entity remains represented in EEVDF competition until it becomes eligible or is woken.
4. On delayed wakeup, requeue must clear delayed state exactly once and preserve lag/deadline semantics.
5. On final delayed dequeue, update load, entity and group accounting exactly once; apply DELAY_ZERO only at its defined transition.
6. Migration, cgroup movement and throttling must not leave a delayed entity attached to the wrong cfs_rq or corrupt PELT/runnable weights.
7. A delayed entity must not be selected/preempt as if it were a normal runnable task.

## 5. Implementation order

- First inspect all 4.19 generic call sites of `dequeue_task()`, `deactivate_task()`, `block_task()` equivalents and `sched_class` declarations.
- Then design the smallest compatible deferred-dequeue contract for this 4.19 tree.
- Port entity state and the fair dequeue return path.
- Port delayed pick-next and wakeup/requeue.
- Port group/CFS accounting and throttling/migration cases.
- Add targeted invariant checks and only then enable DELAY_DEQUEUE by default.

## 6. Validation requirements

The audit must verify actual call-path integration, not only symbol presence. Required checks include:
- all generic dequeue callers handle the chosen contract;
- all scheduler classes retain ABI-compatible callbacks;
- each delayed state transition has one accounting owner;
- wakeup, migration, group scheduling and throttle paths cannot double-decrement or double-increment counters;
- compile with the target fleur_defconfig and run scheduler stress tests before device boot claims.

Upstream reference: https://github.com/torvalds/linux/blob/v6.18/kernel/sched/fair.c
