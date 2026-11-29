# EEVDF baseline audit — E6.18

## Immutable starting point

- Repository: `mmm13921/fleur-overclock`
- Baseline branch: `mdm`
- Baseline commit: `a85e97680870642a0a855c4f73b6477ba1051cb0`
- Successful baseline workflow: [46297850616](https://github.com/mmm13921/fleur-overclock/actions/runs/46297850616)
- Fleux source: V12, pinned commit `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9`
- Working branch: `E6.18`
- Previous E6.18 history preserved at: `E6.18-old-base`

The `mdm` branch is not modified by this work.

## Existing EEVDF in Fleux V12 (before the repository overlay)

The following were confirmed in the actual Fleux V12 source tree:

| Component | Baseline source status |
|---|---|
| Weighted `avg_vruntime` accounting | Present |
| `entity_eligible()` | Present |
| Virtual deadline (`se->deadline`) | Present |
| EEVDF `pick_eevdf()` selection path | Present |
| Augmented RB-tree minimum-deadline tracking | Present |
| `DELAY_DEQUEUE` feature and delayed-dequeue lifecycle | Absent |
| `DELAY_ZERO` | Absent |
| `sched_entity.sched_delayed` state | Absent |
| `DEQUEUE_DELAYED` dequeue reason | Absent |
| `set_delayed()` / `clear_delayed()` | Absent |
| `finish_delayed_dequeue_entity()` | Absent |
| `requeue_delayed_entity()` | Absent |
| Delayed-task hierarchical runnable accounting | Absent |
| EEVDF custom-slice entity state and fair-policy ABI | Absent |

Note: `sched_runtime` occurs in the baseline `kernel/sched/core.c` for existing scheduler ABI handling. That alone does **not** establish EEVDF custom-slice support. It must be traced through SCHED_OTHER/BATCH set/get paths and fair deadline calculation.

## Existing repository overlay

The baseline repository already contains an EEVDF patch script at `eevdf/patches/0001-eevdf-core-618.py`. The current `scripts/build_kernel.sh` invokes this script, applies the legacy sysctl cleanup, then runs the EEVDF audit before compiling. The previous successful MDM workflow therefore validates that the existing overlay passes its current build path; it does not prove complete Linux 6.18 EEVDF semantics.

The existing overlay adds or modifies parts of the core tree, protected-slice logic, placement/preemption feature switches and base-slice controls. Its audit is currently only a partial layer-one check. It is not evidence that delayed dequeue or custom slice is complete.

## Implementation order

1. Preserve and characterize the existing EEVDF core; do not replace it wholesale.
2. Port delayed dequeue as a complete state machine: delayed marking, real dequeue, wakeup/requeue, pick-next handling, special-state exemptions and zero-lag behavior.
3. Adapt hierarchical runnable accounting and all group/cgroup transitions.
4. Verify preemption, migration, throttling and wakeup paths with delayed entities.
5. Complete custom slice only after tracing the existing fair-policy sched_attr ABI.
6. Strengthen audit to check semantic call paths and invariants, then compile and run targeted tests.

## Validation boundary

Static symbol checks are not a substitute for compilation, runtime scheduler tests or device boot. No device-level EEVDF validation is claimed by this report.
