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
    "sysctl": root / "kernel/sysctl.c",
}
missing = [str(p) for p in paths.values() if not p.is_file()]
if missing:
    print("result=ERROR")
    print("missing_files=" + ",".join(missing))
    sys.exit(2)

src = {k: p.read_text(errors="replace") for k, p in paths.items()}
def sysctl_entry(name):
    match = re.search(r'\.procname\s*=\s*"' + re.escape(name) + r'"', src["sysctl"])
    if not match:
        return ""
    start = src["sysctl"].rfind("{", 0, match.start())
    depth = 0
    for pos in range(start, len(src["sysctl"])):
        if src["sysctl"][pos] == "{":
            depth += 1
        elif src["sysctl"][pos] == "}":
            depth -= 1
            if depth == 0:
                return src["sysctl"][start:pos + 1]
    return ""

feature_controls = (
    ("sched_eevdf_place_lag", "sysctl_sched_eevdf_place_lag"),
    ("sched_eevdf_place_deadline_initial", "sysctl_sched_eevdf_place_deadline_initial"),
    ("sched_eevdf_place_rel_deadline", "sysctl_sched_eevdf_place_rel_deadline"),
    ("sched_eevdf_run_to_parity", "sysctl_sched_eevdf_run_to_parity"),
    ("sched_eevdf_preempt_short", "sysctl_sched_eevdf_preempt_short"),
)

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

    ("runtime.feature_place_lag", "READ_ONCE(sysctl_sched_eevdf_place_lag)" in src["fair"] and "sched_feat(PLACE_LAG)" not in src["fair"]),
    ("runtime.feature_initial_deadline", "READ_ONCE(sysctl_sched_eevdf_place_deadline_initial)" in src["fair"] and "sched_feat(PLACE_DEADLINE_INITIAL)" not in src["fair"]),
    ("runtime.feature_relative_deadline", "READ_ONCE(sysctl_sched_eevdf_place_rel_deadline)" in src["fair"] and "sched_feat(PLACE_REL_DEADLINE)" not in src["fair"]),
    ("runtime.feature_run_to_parity", "READ_ONCE(sysctl_sched_eevdf_run_to_parity)" in src["fair"] and "sched_feat(RUN_TO_PARITY)" not in src["fair"]),
    ("runtime.feature_preempt_short", "READ_ONCE(sysctl_sched_eevdf_preempt_short)" in src["fair"] and "sched_feat(PREEMPT_SHORT)" not in src["fair"]),
    ("runtime.feature_sysctl_unsigned", all(
        "&" + var in sysctl_entry(name) and
        "proc_douintvec_minmax" in sysctl_entry(name) and
        "&sched_eevdf_feature_min" in sysctl_entry(name) and
        "&sched_eevdf_feature_max" in sysctl_entry(name)
        for name, var in feature_controls)),
    ("runtime.feature_bounds", "sched_eevdf_feature_min = 0" in src["sysctl"] and "sched_eevdf_feature_max = 1" in src["sysctl"]),
    ("runtime.base_slice_bounds", "sched_eevdf_base_slice_min = 100000" in src["sysctl"] and "sched_eevdf_base_slice_max = 100000000" in src["sysctl"]),
    ("runtime.base_slice_sysctl_bounded", "sched_eevdf_base_slice_min" in src["sysctl"] and "sched_eevdf_base_slice_max" in src["sysctl"] and "proc_douintvec_minmax" in src["sysctl"]),
    ("runtime.base_slice_live_reads", "READ_ONCE(sysctl_sched_base_slice)" in src["fair"] and "se->slice = sysctl_sched_base_slice" not in src["fair"] and "p->se.slice = READ_ONCE(sysctl_sched_base_slice)" in src["core"] and "p->se.slice = sysctl_sched_base_slice" not in src["core"]),

    # Delayed dequeue is a lifecycle/state-machine feature, not just two flags.
    ("delay.feature_dequeue", "SCHED_FEAT(DELAY_DEQUEUE, true)" in src["features"]),
    ("delay.feature_zero", "SCHED_FEAT(DELAY_ZERO, true)" in src["features"]),
    ("delay.entity_state", "sched_delayed" in src["entity"]),
    ("delay.mark_and_unmark", "set_delayed(" in src["fair"] and "clear_delayed(" in src["fair"]),
    ("delay.zero_lag_finish", "finish_delayed_dequeue_entity(" in src["fair"] and "DELAY_ZERO" in src["fair"]),
    ("delay.dequeue_reason", "DEQUEUE_DELAYED" in src["sched"] and "DEQUEUE_DELAYED" in src["fair"]),
    ("delay.pick_and_dequeue", "se->sched_delayed" in src["fair"] and "dequeue_entities(rq, se, DEQUEUE_SLEEP | DEQUEUE_DELAYED)" in src["fair"]),
    ("delay.requeue_on_wakeup", "requeue_delayed_entity(" in src["fair"]),
    ("delay.special_state_exemptions", "DEQUEUE_SPECIAL" in src["fair"] and "DEQUEUE_THROTTLE" in src["fair"]),
    ("delay.hierarchical_runnable_accounting", "h_nr_runnable" in src["fair"] and "set_delayed(" in src["fair"] and "clear_delayed(" in src["fair"]),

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
sys.exit(0 if core else 1)
