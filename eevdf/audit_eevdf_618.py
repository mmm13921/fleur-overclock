#!/usr/bin/env python3
"""Strict structural audit for the Linux 6.18 EEVDF backport.

This is deliberately a fail-closed source audit, not a substitute for compiling,
runtime scheduler tests, or device boot validation.
"""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "kernel-src")
paths = {
    "fair": root / "kernel/sched/fair.c",
    "features": root / "kernel/sched/features.h",
    "entity": root / "include/linux/sched.h",
    "core": root / "kernel/sched/core.c",
    "sched": root / "kernel/sched/sched.h",
    "rt": root / "kernel/sched/rt.c",
    "dl": root / "kernel/sched/deadline.c",
    "stop": root / "kernel/sched/stop_task.c",
    "idle": root / "kernel/sched/idle.c",
    "sysctl": root / "kernel/sysctl.c",
}
missing = [str(p) for p in paths.values() if not p.is_file()]
if missing:
    print("result=ERROR")
    print("missing_files=" + ",".join(missing))
    sys.exit(2)

src = {k: p.read_text(errors="replace") for k, p in paths.items()}
checks = [
    ("base.avg_vruntime", "avg_vruntime(" in src["fair"]),
    ("base.entity_eligible", "entity_eligible(" in src["fair"]),
    ("base.virtual_deadline", "se->deadline" in src["fair"]),
    ("core.min_vruntime_min_slice_tree", "min_vruntime_propagate" in src["fair"] and "min_slice" in src["entity"]),
    ("core.protected_slice", "vprot" in src["entity"] and "protect_slice(" in src["fair"]),
    ("core.preempt_short", "SCHED_FEAT(PREEMPT_SHORT, true)" in src["features"] and "__pick_eevdf(cfs_rq, !do_preempt_short)" in src["fair"]),
    ("core.relative_deadline", "SCHED_FEAT(PLACE_REL_DEADLINE, true)" in src["features"] and "se->rel_deadline = 1" in src["fair"]),
    ("core.base_slice_sysctl", "sched_base_slice" in src["sysctl"] and "sysctl_sched_base_slice" in src["fair"]),
    ("core.feature_sysctls", all(n in src["sysctl"] for n in (
        "sched_eevdf_place_lag", "sched_eevdf_place_deadline_initial",
        "sched_eevdf_place_rel_deadline", "sched_eevdf_run_to_parity",
        "sched_eevdf_preempt_short"))),

    # Delayed dequeue is a lifecycle/state-machine feature, not just two flags.
    ("delay.feature_dequeue", "SCHED_FEAT(DELAY_DEQUEUE, true)" in src["features"]),
    ("delay.feature_zero", "SCHED_FEAT(DELAY_ZERO, true)" in src["features"]),
    ("delay.entity_state", "sched_delayed" in src["entity"]),
    ("delay.mark_and_unmark", "set_delayed(" in src["fair"] and "clear_delayed(" in src["fair"]),
    ("delay.zero_lag_finish", "finish_delayed_dequeue_entity(" in src["fair"] and "DELAY_ZERO" in src["fair"]),
    ("delay.dequeue_reason", "DEQUEUE_DELAYED" in src["sched"] and "DEQUEUE_DELAYED" in src["fair"]),
    ("delay.pick_and_dequeue", "se->sched_delayed" in src["fair"] and "DEQUEUE_SLEEP | DEQUEUE_DELAYED" in src["fair"] and "dequeue_task_fair(rq_of(cfs_rq), task_of(se)" in src["fair"]),
    ("delay.requeue_on_wakeup", "requeue_delayed_entity(" in src["fair"]),
    ("delay.special_state_exemptions", "DEQUEUE_SPECIAL" in src["sched"] and "DEQUEUE_SPECIAL" in src["core"] and "DEQUEUE_SPECIAL" in src["fair"]),
    ("delay.freezer_exemption", "PF_FROZEN" in src["core"] and "block_flags |= DEQUEUE_SPECIAL" in src["core"]),
    ("delay.parked_task_exemption", "TASK_PARKED" in src["core"] and "DEQUEUE_SPECIAL" in src["core"]),
    ("delay.throttle_exclusion", "!throttled_hierarchy(cfs_rq)" in src["fair"] and "if (cfs_rq_throttled(cfs_rq))" in src["fair"]),
    ("delay.hierarchical_runnable_accounting", "h_nr_running--;" in src["fair"] and "h_nr_running++;" in src["fair"] and "set_delayed(" in src["fair"] and "clear_delayed(" in src["fair"]),
    ("delay.fallible_generic_dequeue", "static inline bool dequeue_task(" in src["core"] and "bool (*dequeue_task)" in src["sched"]),
    ("delay.sleep_block_split", "static void block_task(" in src["core"] and "__block_task(rq, p)" in src["core"]),
    ("delay.wakeup_requeue", "ENQUEUE_DELAYED" in src["core"] and "requeue_delayed_entity(se)" in src["fair"]),
    ("delay.pelt_exclusion", "if (se->sched_delayed)" in src["sched"] and "return 0;" in src["sched"]),
    ("delay.class_change_cleanup", "delayed_class_change" in src["core"] and "DEQUEUE_DELAYED" in src["core"]),
    ("delay.iowait_guard", "p->in_iowait && !p->se.sched_delayed" in src["core"]),
    ("delay.psi_migration_guard", "if (!p->se.sched_delayed)\n\t\t\tpsi_ttwu_dequeue(p);" in src["core"]),
    ("delay.uninterruptible_guard", "!!task_contributes_to_load(p) &&" in src["core"] and "!p->se.sched_delayed;" in src["core"]),
    ("delay.local_wakeup_load_guard", "p->sched_contributes_to_load = 0;" in src["core"] and "ENQUEUE_DELAYED" in src["core"]),
    ("delay.remote_wakeup_load_guard", "p->sched_contributes_to_load = 0;" in src["core"] and "ttwu_do_wakeup(rq, p, wake_flags, &rf);" in src["core"]),
    ("delay.migration_tasklist", "list_move(&p->se.group_node, &rq->cfs_tasks);" in src["fair"]),
    ("delay.bandwidth_leaf_lists", "list_add_leaf_cfs_rq(cfs_rq)" in src["fair"] and "assert_list_leaf_cfs_rq(rq);" in src["fair"]),
    ("delay.group_entity_cleanup", "dequeue_delayed_group_entity(cfs_rq, se)" in src["fair"] and "entity_is_task(se)" in src["fair"]),
    ("delay.ancestor_reactivation", "requeue_delayed_entity(parent_entity(se))" in src["fair"]),
    ("delay.hierarchical_requeue", "for_each_sched_entity(se)" in src["fair"] and "requeue_delayed_entity" in src["fair"]),
    ("delay.group_pelt_update", "update_load_avg(cfs_rq, se, UPDATE_TG)" in src["fair"] and "update_cfs_group(se)" in src["fair"]),
    ("delay.throttle_aware_requeue", "if (cfs_rq_throttled(cfs_rq))" in src["fair"]),
    ("delay.walt_delayed_accounting", all(token in src["fair"] for token in ("walt_dec_cfs_cumulative_runnable_avg", "walt_inc_cfs_cumulative_runnable_avg", "walt_dec_cumulative_runnable_avg(rq, p)", "walt_inc_cumulative_runnable_avg(rq, p)"))),
    ("delay.class_tasklist_cleanup", src["core"].count("list_del_init(&p->se.group_node);") >= 2),
    ("delay.nonfair_callbacks", all(re.search(r"static bool\s+dequeue_task_" + n + r"\s*\(", src[k]) and "return true;" in src[k] for k,n in [("rt","rt"),("dl","dl"),("stop","stop"),("idle","idle")])),

    # sched_runtime must be wired in both directions for fair policies.
    ("slice.entity_flag", "custom_slice" in src["entity"]),
    ("slice.setattr", "sched_runtime" in src["core"] and "custom_slice" in src["core"]),
    ("slice.getattr", "sched_runtime" in src["core"] and "sched_getattr" in src["core"]),
    ("slice.fair_deadline_sizing", "custom_slice" in src["fair"] and "sysctl_sched_base_slice" in src["fair"]),
]
for name, ok in checks:
    print(("PASS" if ok else "MISSING") + "=" + name)

core = all(ok for name, ok in checks if name.startswith("base.") or name.startswith("core."))
delay = all(ok for name, ok in checks if name.startswith("delay."))
slice_ok = all(ok for name, ok in checks if name.startswith("slice."))
full = core and delay and slice_ok
print("eevdf_core=" + ("PASS" if core else "INCOMPLETE"))
print("eevdf_delay_dequeue=" + ("PASS" if delay else "INCOMPLETE"))
print("eevdf_custom_slice=" + ("PASS" if slice_ok else "INCOMPLETE"))
print("eevdf_6_18_full=" + ("PASS" if full else "INCOMPLETE"))
print("result=" + ("PASS" if full else "INCOMPLETE"))
sys.exit(0 if full else 1)
