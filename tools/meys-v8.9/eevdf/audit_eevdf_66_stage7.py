#!/usr/bin/env python3
"""Stage 7 structural audit for the Linux v6.6 EEVDF backport.
This checks source invariants; compile and device/runtime tests remain separate.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
paths = {
    "fair": root / "kernel/sched/fair.c",
    "features": root / "kernel/sched/features.h",
    "entity": root / "include/linux/sched.h",
    "sched": root / "kernel/sched/sched.h",
    "sysctl": root / "kernel/sysctl.c",
    "sysctl_h": root / "include/linux/sched/sysctl.h",
    "core": root / "kernel/sched/core.c",
}
missing = [str(p) for p in paths.values() if not p.is_file()]
if missing:
    print("result=ERROR missing=" + ",".join(missing))
    sys.exit(2)
s = {k: p.read_text(errors="replace") for k, p in paths.items()}
fair = s["fair"]

def body(src, signature):
    start = src.find(signature)
    if start < 0:
        return ""
    brace = src.find("{", start)
    if brace < 0:
        return ""
    depth = 0
    for i in range(brace, len(src)):
        if src[i] == "{":
            depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                return src[brace:i + 1]
    return ""

checks = []
def check(name, ok):
    checks.append((name, bool(ok)))

pick = body(fair, "static struct sched_entity *__pick_eevdf")
enqueue_tree = body(fair, "static void __enqueue_entity(struct cfs_rq *cfs_rq, struct sched_entity *se)")
elig = body(fair, "int entity_eligible(")
pick_wrap = body(fair, "static struct sched_entity *pick_eevdf(")
choose = body(fair, "pick_next_entity(struct cfs_rq *cfs_rq")
last_set = body(fair, "static void set_last_buddy(")
clear_last = body(fair, "static void __clear_buddies_last(")
clear = fair
preempt = body(fair, "static void check_preempt_wakeup(")
update_deadline = body(fair, "static void update_deadline(")
update_curr = body(fair, "static void update_curr(")
enqueue = body(fair, "enqueue_entity(struct cfs_rq *cfs_rq, struct sched_entity *se, int flags)")
fork = body(fair, "static void task_fork_fair(")
dequeue = body(fair, "dequeue_entity(struct cfs_rq *cfs_rq, struct sched_entity *se, int flags)")
migrate = body(fair, "static void migrate_task_rq_fair(")

# EEVDF core: eligibility first, earliest virtual deadline among eligible entities.
check("core.avg_vruntime", "avg_vruntime" in s["sched"] and "avg_vruntime_add(cfs_rq, se)" in fair and "avg_vruntime_sub(cfs_rq, se)" in fair)
check("core.eligibility_math", "cfs_rq->avg_vruntime" in elig and "entity_key(cfs_rq, se) * load" in elig)
check("core.deadline_ordering", "entity_eligible(cfs_rq, se)" in pick and "eevdf_deadline_gt" in pick and "min_deadline" in pick)
check("core.augmented_rbtree", "rb_insert_augmented_cached(" in fair and "rb_erase_augmented_cached(" in fair and "min_deadline" in fair)
link_pos = enqueue_tree.find("rb_link_node(")
prop_pos = enqueue_tree.find("min_deadline_cb_propagate(parent, NULL)")
insert_pos = enqueue_tree.find("rb_insert_augmented_cached(")
check("core.augmentation_insert_order", link_pos >= 0 and prop_pos > link_pos and insert_pos > prop_pos)
check("core.single_entity_fastpath_or_fallback", "pick_eevdf" in pick_wrap and "__pick_first_entity" in pick_wrap)
check("core.pick_path_uses_eevdf", "return pick_eevdf(cfs_rq);" in choose)
check("core.virtual_deadline_update", "update_deadline(cfs_rq, curr)" in update_curr and "se->deadline" in update_deadline)
check("core.runtime_accounting", "sum_exec_runtime" in update_curr and "vruntime" in update_curr)
check("core.lag_enqueue_dequeue", "place_entity(cfs_rq, se, flags & ENQUEUE_INITIAL)" in enqueue and "update_entity_lag(cfs_rq, se)" in dequeue)
check("core.initial_slice_flag", "#define ENQUEUE_INITIAL" in s["sched"] and "ENQUEUE_NOCLOCK | ENQUEUE_INITIAL" in body(s["core"], "void wake_up_new_task(") and "place_entity(cfs_rq, se, 1)" in fork and "vslice /= 2" in body(fair, "place_entity(struct cfs_rq *cfs_rq, struct sched_entity *se, int initial)"))
check("core.reweight_and_nice", "reweight_entity(" in fair and "update_load_set" in fair)
check("core.wakeup_preemption", "pick_eevdf(cfs_rq) == pse" in preempt and "resched_curr(rq)" in preempt)
check("core.sched_base_slice", "sysctl_sched_base_slice = 750000" in fair and "se->slice = sysctl_sched_base_slice" in fair and "sched_base_slice_handler" in fair)
check("core.legacy_cfs_tunables_removed", all(x not in fair + s["sysctl"] + s["sysctl_h"] for x in ("sched_latency_ns", "sched_min_granularity_ns", "sched_wakeup_granularity_ns", "sysctl_sched_min_granularity", "sched_nr_latency", "__sched_period", "sched_slice(")))

# Stage 7 LAST_BUDDY: preserved as an EEVDF-eligible locality hint only.
check("buddy.last_feature_enabled", "SCHED_FEAT(LAST_BUDDY, true)" in s["features"])
check("buddy.setter_exists_and_checks_onrq", "cfs_rq_of(se)->last = se" in last_set and "se->on_rq" in last_set)
check("buddy.setter_called_from_preempt_path", "set_last_buddy(se)" in preempt and "sched_feat(LAST_BUDDY)" in preempt)
check("buddy.selection_requires_eligibility", "sched_feat(LAST_BUDDY)" in choose and "entity_eligible(cfs_rq, cfs_rq->last)" in choose and "return cfs_rq->last;" in choose)
check("buddy.next_hint_also_eligible", "entity_eligible(cfs_rq, cfs_rq->next)" in choose)
check("buddy.last_cleared_on_dequeue", "cfs_rq->last = NULL" in clear_last and "if (cfs_rq->last == se)" in clear and "__clear_buddies_last(se)" in clear and "clear_buddies(cfs_rq, se)" in dequeue)

# EEVDF entity layout, migration invariants, Android-compatible interfaces.
check("abi.kabi_fields", all(x in s["entity"] for x in ("ANDROID_KABI_USE(1, s64 vlag)", "ANDROID_KABI_USE(2, u64 slice)", "ANDROID_KABI_USE(3, u64 deadline)", "ANDROID_KABI_USE(4, u64 min_deadline)")))
check("migration.preserves_relative_vtime", "se->vruntime -= min_vruntime;" in migrate and "se->deadline -= min_vruntime;" in migrate)
check("migration.destination_placement", "place_entity(cfs_rq, se, flags & ENQUEUE_INITIAL)" in enqueue)
check("features.parity_and_placement", all(x in s["features"] for x in ("SCHED_FEAT(PLACE_LAG, true)", "SCHED_FEAT(PLACE_DEADLINE_INITIAL, true)", "SCHED_FEAT(RUN_TO_PARITY, true)")))

for name, ok in checks:
    print(("PASS " if ok else "FAIL ") + name)
failed = [name for name, ok in checks if not ok]
print(f"summary: {len(checks)-len(failed)} passed, {len(failed)} failed")
print("RESULT: " + ("PASS" if not failed else "FAIL"))
sys.exit(1 if failed else 0)
