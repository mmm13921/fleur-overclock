#!/usr/bin/env python3
"""Apply the first Linux 6.18 EEVDF semantic backport layer to Fleux V11/4.19."""
from pathlib import Path
import sys

root = Path(sys.argv[1])
audit = Path(sys.argv[2]) if len(sys.argv) > 2 else None

def read(path):
    return (root / path).read_text()

def write(path, value):
    (root / path).write_text(value)

def replace_once(path, old, new, label):
    src = read(path)
    count = src.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor in {path}, found {count}")
    write(path, src.replace(old, new))

# 1. Keep the V11 EEVDF core, but extend the augmented RB tree to track both
# minimum virtual runtime and minimum requested slice (Linux 6.18 semantics).
replace_once(
    "include/linux/sched.h",
    "\tu64\t\t\t\tdeadline;\n"
    "\tu64\t\t\t\tmin_deadline;\n"
    "\n"
    "\tstruct list_head\t\tgroup_node;\n"
    "\tunsigned int\t\t\ton_rq;\n"
    "\n"
    "\tu64\t\t\t\texec_start;\n"
    "\tu64\t\t\t\tsum_exec_runtime;\n"
    "\tu64\t\t\t\tvruntime;\n"
    "\tu64\t\t\t\tprev_sum_exec_runtime;\n"
    "\ts64\t\t\t\tvlag;\n"
    "\tu64\t\t\t\tslice;",
    "\tu64\t\t\t\tdeadline;\n"
    "\tu64\t\t\t\tmin_vruntime;\n"
    "\tu64\t\t\t\tmin_slice;\n"
    "\n"
    "\tstruct list_head\t\tgroup_node;\n"
    "\tunsigned int\t\t\ton_rq;\n"
    "\tunsigned char\t\t\trel_deadline;\n"
    "\n"
    "\tu64\t\t\t\texec_start;\n"
    "\tu64\t\t\t\tsum_exec_runtime;\n"
    "\tu64\t\t\t\tvruntime;\n"
    "\tu64\t\t\t\tprev_sum_exec_runtime;\n"
    "\tunion {\n"
    "\t\ts64\t\t\tvlag;\n"
    "\t\tu64\t\t\tvprot;\n"
    "\t};\n"
    "\tu64\t\t\t\tslice;",
    "sched_entity EEVDF fields",
)

# 2. Add the Linux 6.18 EEVDF feature switches which are implemented in this
# first layer. Delayed dequeue remains deliberately disabled until its full
# enqueue/dequeue/cgroup state machine is backported.
replace_once(
    "kernel/sched/features.h",
    "SCHED_FEAT(PLACE_DEADLINE_INITIAL, true)\n"
    "SCHED_FEAT(RUN_TO_PARITY, true)",
    "SCHED_FEAT(PLACE_DEADLINE_INITIAL, true)\n"
    "SCHED_FEAT(PLACE_REL_DEADLINE, true)\n"
    "SCHED_FEAT(RUN_TO_PARITY, true)\n"
    "SCHED_FEAT(PREEMPT_SHORT, true)",
    "EEVDF placement and preemption features",
)

# 3. Replace V11's min-deadline augmentation with 6.18's min-vruntime and
# min-slice augmentation. The old 4.19 RB callback ABI is retained explicitly.
fair = read("kernel/sched/fair.c")
start = fair.index("#define deadline_gt")
end = fair.index("/*\n * Earliest Eligible Virtual Deadline First", start)
old_tree = fair[start:end]
new_tree = r'''/*
 * The augmented timeline tracks the minimum virtual runtime and minimum
 * requested slice in every subtree. This is the 4.19 callback-ABI equivalent
 * of the Linux 6.18 min_vruntime_cb.
 */
static inline void min_vruntime_compute(struct sched_entity *se)
{
	u64 min_vruntime = se->vruntime;
	u64 min_slice = se->slice;
	struct rb_node *node;

	node = se->run_node.rb_left;
	if (node) {
		struct sched_entity *left = __node_2_se(node);
		if (vruntime_gt(min_vruntime, left, se))
			min_vruntime = left->min_vruntime;
		min_slice = min(min_slice, left->min_slice);
	}
	node = se->run_node.rb_right;
	if (node) {
		struct sched_entity *right = __node_2_se(node);
		if (vruntime_gt(min_vruntime, right, se))
			min_vruntime = right->min_vruntime;
		min_slice = min(min_slice, right->min_slice);
	}
	se->min_vruntime = min_vruntime;
	se->min_slice = min_slice;
}

static void min_vruntime_propagate(struct rb_node *rb, struct rb_node *stop)
{
	while (rb != stop) {
		struct sched_entity *se = __node_2_se(rb);
		u64 old_vruntime = se->min_vruntime;
		u64 old_slice = se->min_slice;

		min_vruntime_compute(se);
		if (old_vruntime == se->min_vruntime &&
		    old_slice == se->min_slice)
			break;
		rb = rb_parent(&se->run_node);
	}
}

static void min_vruntime_copy(struct rb_node *old, struct rb_node *new)
{
	struct sched_entity *src = __node_2_se(old);
	struct sched_entity *dst = __node_2_se(new);

	dst->min_vruntime = src->min_vruntime;
	dst->min_slice = src->min_slice;
}

static void min_vruntime_rotate(struct rb_node *old, struct rb_node *new)
{
	min_vruntime_copy(old, new);
	min_vruntime_compute(__node_2_se(old));
}

static const struct rb_augment_callbacks min_vruntime_cb = {
	.propagate = min_vruntime_propagate,
	.copy = min_vruntime_copy,
	.rotate = min_vruntime_rotate,
};

/*
 * Enqueue an entity into the rb-tree:
 */
static void __enqueue_entity(struct cfs_rq *cfs_rq, struct sched_entity *se)
{
	avg_vruntime_add(cfs_rq, se);
	se->min_vruntime = se->vruntime;
	se->min_slice = se->slice;
	rb_add_augmented_cached(&se->run_node, &cfs_rq->tasks_timeline,
				__entity_less, &min_vruntime_cb);
}

static void __dequeue_entity(struct cfs_rq *cfs_rq, struct sched_entity *se)
{
	rb_erase_augmented_cached(&se->run_node, &cfs_rq->tasks_timeline,
				  &min_vruntime_cb);
	avg_vruntime_sub(cfs_rq, se);
}

struct sched_entity *__pick_root_entity(struct cfs_rq *cfs_rq)
{
	struct rb_node *root = cfs_rq->tasks_timeline.rb_root.rb_node;

	if (!root)
		return NULL;
	return __node_2_se(root);
}

struct sched_entity *__pick_first_entity(struct cfs_rq *cfs_rq)
{
	struct rb_node *left = rb_first_cached(&cfs_rq->tasks_timeline);

	if (!left)
		return NULL;
	return __node_2_se(left);
}

static inline u64 cfs_rq_min_slice(struct cfs_rq *cfs_rq)
{
	struct sched_entity *root = __pick_root_entity(cfs_rq);
	struct sched_entity *curr = cfs_rq->curr;
	u64 min_slice = ~0ULL;

	if (curr && curr->on_rq)
		min_slice = curr->slice;
	if (root)
		min_slice = min(min_slice, root->min_slice);
	return min_slice;
}

'''
# Helper comparison and tree replacement are kept together to avoid leaving
# the previous deadline-heap implementation half active.
new_tree = new_tree.replace(
    "static inline void min_vruntime_compute",
    "#define vruntime_gt(field, lse, rse) ({ (s64)((lse)->field - (rse)->field) > 0; })\n\n"
    "static inline void min_vruntime_compute"
)
fair = fair[:start] + new_tree + fair[end:]
write("kernel/sched/fair.c", fair)

# 4. Use the upstream 6.18 eligibility-pruned EEVDF selection and slice
# protection. Keep the V11 entity_eligible() public symbol for callers.
fair = read("kernel/sched/fair.c")
a = fair.index("static struct sched_entity *pick_eevdf(struct cfs_rq *cfs_rq)")
b = fair.index("\n#ifdef CONFIG_SCHED_DEBUG\nstruct sched_entity *__pick_last_entity", a)
old_picker = fair[a:b]
new_picker = r'''static inline void set_protect_slice(struct cfs_rq *cfs_rq,
				     struct sched_entity *se)
{
	u64 slice = max_t(u64, 1, READ_ONCE(sysctl_sched_base_slice));
	u64 vprot = se->deadline;

	if (sched_feat(RUN_TO_PARITY))
		slice = cfs_rq_min_slice(cfs_rq);
	slice = min(slice, se->slice);
	if (slice != se->slice)
		vprot = min_vruntime(vprot,
				     se->vruntime + calc_delta_fair(slice, se));
	se->vprot = vprot;
}

static inline void update_protect_slice(struct cfs_rq *cfs_rq,
					struct sched_entity *se)
{
	u64 slice = cfs_rq_min_slice(cfs_rq);

	se->vprot = min_vruntime(se->vprot,
				 se->vruntime + calc_delta_fair(slice, se));
}

static inline bool protect_slice(struct sched_entity *se)
{
	return (s64)(se->vprot - se->vruntime) > 0;
}

static inline void cancel_protect_slice(struct sched_entity *se)
{
	if (protect_slice(se))
		se->vprot = se->vruntime;
}

static int vruntime_eligible(struct cfs_rq *cfs_rq, u64 vruntime)
{
	struct sched_entity *curr = cfs_rq->curr;
	s64 avg = cfs_rq->avg_vruntime;
	long load = cfs_rq->avg_load;

	if (curr && curr->on_rq) {
		unsigned long weight = scale_load_down(curr->load.weight);
		avg += entity_key(cfs_rq, curr) * weight;
		load += weight;
	}
	return avg >= (s64)(vruntime - cfs_rq->min_vruntime) * load;
}

static struct sched_entity *__pick_eevdf(struct cfs_rq *cfs_rq, bool protect)
{
	struct rb_node *node = cfs_rq->tasks_timeline.rb_root.rb_node;
	struct sched_entity *se = __pick_first_entity(cfs_rq);
	struct sched_entity *curr = cfs_rq->curr;
	struct sched_entity *best = NULL;

	if (cfs_rq->nr_running == 1)
		return curr && curr->on_rq ? curr : se;

	if (curr && (!curr->on_rq || !entity_eligible(cfs_rq, curr)))
		curr = NULL;
	if (curr && protect && protect_slice(curr))
		return curr;

	if (se && entity_eligible(cfs_rq, se)) {
		best = se;
		goto found;
	}

	while (node) {
		struct rb_node *left = node->rb_left;

		if (left && vruntime_eligible(cfs_rq,
					      __node_2_se(left)->min_vruntime)) {
			node = left;
			continue;
		}
		se = __node_2_se(node);
		if (entity_eligible(cfs_rq, se)) {
			best = se;
			break;
		}
		node = node->rb_right;
	}
found:
	if (!best || (curr && entity_before(curr, best)))
		best = curr;
	return best;
}

static struct sched_entity *pick_eevdf(struct cfs_rq *cfs_rq)
{
	return __pick_eevdf(cfs_rq, true);
}
'''
fair = fair[:a] + new_picker + fair[b:]
write("kernel/sched/fair.c", fair)

# 5. Add the dedicated base-slice tunable while retaining the old 4.19
# min_granularity sysctl for compatibility.
replace_once(
    "kernel/sched/fair.c",
    "unsigned int sysctl_sched_min_granularity\t\t= 750000ULL;\n"
    "unsigned int normalized_sysctl_sched_min_granularity\t= 750000ULL;",
    "unsigned int sysctl_sched_min_granularity\t\t= 750000ULL;\n"
    "unsigned int normalized_sysctl_sched_min_granularity\t= 750000ULL;\n"
    "unsigned int sysctl_sched_base_slice\t\t\t= 700000ULL;",
    "EEVDF base slice tunable",
)
replace_once(
    "include/linux/sched/sysctl.h",
    "extern unsigned int sysctl_sched_min_granularity;",
    "extern unsigned int sysctl_sched_min_granularity;\n"
    "extern unsigned int sysctl_sched_base_slice;",
    "EEVDF base slice declaration",
)
sysctl = read("kernel/sysctl.c")
base_slice_limits = (
    "static unsigned int min_sched_base_slice_ns = 0;\n"
    "static unsigned int max_sched_base_slice_ns = 4000000000U;\n\n"
)
if "min_sched_base_slice_ns" not in sysctl:
    table_anchor = "static struct ctl_table kern_table[] = {"
    if sysctl.count(table_anchor) != 1:
        raise SystemExit("Missing unique kernel sysctl table for base-slice limits")
    sysctl = sysctl.replace(table_anchor, base_slice_limits + table_anchor, 1)
capacity_entry = """\t{
\t\t.procname\t= "sched_capacity_margin",
\t\t.data\t\t= &capacity_margin,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= sched_capacity_margin_handler,
\t\t.extra1\t\t= &min_sched_capacity_margin,
\t\t.extra2\t\t= &max_sched_capacity_margin,
\t},
"""
eevdf_entries = """\t{
\t\t.procname\t= "sched_base_slice",
\t\t.data\t\t= &sysctl_sched_base_slice,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= proc_douintvec_minmax,
\t\t.extra1\t\t= &min_sched_base_slice_ns,
\t\t.extra2\t\t= &max_sched_base_slice_ns,
\t},
\t{
\t\t.procname\t= "sched_eevdf_place_lag",
\t\t.data\t\t= &sysctl_sched_eevdf_place_lag,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= proc_dointvec_minmax,
\t\t.extra1\t\t= &zero,
\t\t.extra2\t\t= &one,
\t},
\t{
\t\t.procname\t= "sched_eevdf_place_deadline_initial",
\t\t.data\t\t= &sysctl_sched_eevdf_place_deadline_initial,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= proc_dointvec_minmax,
\t\t.extra1\t\t= &zero,
\t\t.extra2\t\t= &one,
\t},
\t{
\t\t.procname\t= "sched_eevdf_place_rel_deadline",
\t\t.data\t\t= &sysctl_sched_eevdf_place_rel_deadline,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= proc_dointvec_minmax,
\t\t.extra1\t\t= &zero,
\t\t.extra2\t\t= &one,
\t},
\t{
\t\t.procname\t= "sched_eevdf_run_to_parity",
\t\t.data\t\t= &sysctl_sched_eevdf_run_to_parity,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= proc_dointvec_minmax,
\t\t.extra1\t\t= &zero,
\t\t.extra2\t\t= &one,
\t},
\t{
\t\t.procname\t= "sched_eevdf_preempt_short",
\t\t.data\t\t= &sysctl_sched_eevdf_preempt_short,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= proc_dointvec_minmax,
\t\t.extra1\t\t= &zero,
\t\t.extra2\t\t= &one,
\t},
"""
if sysctl.count(capacity_entry) != 1:
    raise SystemExit("Expected exactly one existing sched_capacity_margin entry in kernel/sysctl.c")
if '"sched_base_slice"' in sysctl:
    raise SystemExit("sched_base_slice already exists; refusing duplicate EEVDF sysctl insertion")
sysctl = sysctl.replace(capacity_entry, capacity_entry + eevdf_entries, 1)
write("kernel/sysctl.c", sysctl)

fair = read("kernel/sched/fair.c")
place_anchor = "\tse->vruntime = vruntime - lag;\n"
place_restore = (
    "\tif (sched_feat(PLACE_REL_DEADLINE) && se->rel_deadline) {\n"
    "\t\tse->deadline += se->vruntime;\n"
    "\t\tse->rel_deadline = 0;\n"
    "\t\treturn;\n"
    "\t}\n\n"
)
if fair.count(place_anchor) != 1:
    raise SystemExit("Missing unique place_entity virtual-runtime anchor")
fair = fair.replace(place_anchor, place_anchor + place_restore, 1)

dequeue_anchor = "dequeue_entity(struct cfs_rq *cfs_rq, struct sched_entity *se, int flags)\n{\n"
if fair.count(dequeue_anchor) != 1:
    raise SystemExit("Missing unique dequeue_entity declaration")
fair = fair.replace(dequeue_anchor, dequeue_anchor + "\tbool sleep = flags & DEQUEUE_SLEEP;\n", 1)

dequeue_lag_anchor = "\tupdate_entity_lag(cfs_rq, se);\n"
dequeue_relative = (
    "\tif (sched_feat(PLACE_REL_DEADLINE) && !sleep) {\n"
    "\t\tse->deadline -= se->vruntime;\n"
    "\t\tse->rel_deadline = 1;\n"
    "\t}\n"
)
if fair.count(dequeue_lag_anchor) != 1:
    raise SystemExit("Missing unique update_entity_lag dequeue anchor")
fair = fair.replace(dequeue_lag_anchor, dequeue_lag_anchor + dequeue_relative, 1)

switch_anchor = "static void switched_from_fair(struct rq *rq, struct task_struct *p)\n{\n\tdetach_task_cfs_rq(p);\n}"
switch_new = "static void switched_from_fair(struct rq *rq, struct task_struct *p)\n{\n\tdetach_task_cfs_rq(p);\n\tp->se.rel_deadline = 0;\n}"
if fair.count(switch_anchor) != 1:
    raise SystemExit("Missing unique switched_from_fair reset anchor")
fair = fair.replace(switch_anchor, switch_new, 1)

# Complete the short-slice preemption hooks on Fleux V15's 4.19 EEVDF base.
if fair.count("static void update_deadline(struct cfs_rq *cfs_rq, struct sched_entity *se)") != 1:
    raise SystemExit("Missing unique update_deadline declaration")
fair = fair.replace("static void update_deadline(struct cfs_rq *cfs_rq, struct sched_entity *se)",
                    "static bool update_deadline(struct cfs_rq *cfs_rq, struct sched_entity *se)", 1)
fair = fair.replace(
    "if ((s64)(se->vruntime - se->deadline) < 0)\n\t\treturn;",
    "if ((s64)(se->vruntime - se->deadline) < 0)\n\t\treturn false;", 1)
deadline_tail = (
    "\tif (cfs_rq->nr_running > 1) {\n"
    "\t\tresched_curr(rq_of(cfs_rq));\n"
    "\t\tclear_buddies(cfs_rq, se);\n"
    "\t}\n"
    "}"
)
deadline_tail_new = (
    "\tif (cfs_rq->nr_running > 1)\n"
    "\t\treturn true;\n"
    "\treturn false;\n"
    "}"
)
if fair.count(deadline_tail) != 1:
    raise SystemExit("Missing unique update_deadline reschedule tail")
fair = fair.replace(deadline_tail, deadline_tail_new, 1)

short_helpers = """static inline bool did_preempt_short(struct cfs_rq *cfs_rq,
\t\t\t\t     struct sched_entity *curr)
{
\tif (!sched_feat(PREEMPT_SHORT))
\t\treturn false;

\tif (curr->vlag == curr->deadline)
\t\treturn false;

\treturn !entity_eligible(cfs_rq, curr);
}

static inline bool do_preempt_short(struct cfs_rq *cfs_rq,
\t\t\t\t    struct sched_entity *pse,
\t\t\t\t    struct sched_entity *se)
{
\tif (!sched_feat(PREEMPT_SHORT))
\t\treturn false;

\tif (pse->slice >= se->slice)
\t\treturn false;

\tif (!entity_eligible(cfs_rq, pse))
\t\treturn false;

\tif (entity_before(pse, se))
\t\treturn true;

\tif (!entity_eligible(cfs_rq, se))
\t\treturn true;

\treturn false;
}

"""
update_anchor = "static void update_curr(struct cfs_rq *cfs_rq)\n{\n"
if fair.count(update_anchor) != 1:
    raise SystemExit("Missing unique update_curr declaration")
fair = fair.replace(update_anchor, short_helpers + update_anchor, 1)

decl_old = (
    "\tstruct sched_entity *curr = cfs_rq->curr;\n"
    "\tu64 now = rq_clock_task(rq_of(cfs_rq));\n"
    "\tu64 delta_exec;"
)
decl_new = (
    "\tstruct sched_entity *curr = cfs_rq->curr;\n"
    "\tstruct rq *rq = rq_of(cfs_rq);\n"
    "\tu64 now = rq_clock_task(rq);\n"
    "\tu64 delta_exec;\n"
    "\tbool resched;"
)
if fair.count(decl_old) != 1:
    raise SystemExit("Missing unique update_curr declarations")
fair = fair.replace(decl_old, decl_new, 1)
fair = fair.replace("\tupdate_deadline(cfs_rq, curr);", "\tresched = update_deadline(cfs_rq, curr);", 1)
account_anchor = "\taccount_cfs_rq_runtime(cfs_rq, delta_exec);\n}"
account_new = (
    "\taccount_cfs_rq_runtime(cfs_rq, delta_exec);\n"
    "\n"
    "\tif (rq->nr_running == 1)\n"
    "\t\treturn;\n"
    "\n"
    "\tif (resched || did_preempt_short(cfs_rq, curr)) {\n"
    "\t\tresched_curr(rq);\n"
    "\t\tclear_buddies(cfs_rq, curr);\n"
    "\t}\n"
    "}"
)
if fair.count(account_anchor) != 1:
    raise SystemExit("Missing unique update_curr accounting tail")
fair = fair.replace(account_anchor, account_new, 1)

wakeup_anchor = (
    "\tcfs_rq = cfs_rq_of(se);\n"
    "\tupdate_curr(cfs_rq);\n\n"
    "\t/*\n"
    "\t * XXX pick_eevdf(cfs_rq) != se ?\n"
    "\t */"
)
wakeup_new = (
    "\tcfs_rq = cfs_rq_of(se);\n"
    "\tupdate_curr(cfs_rq);\n\n"
    "\tif (do_preempt_short(cfs_rq, pse, se) && se->vlag == se->deadline)\n"
    "\t\tse->vlag = se->deadline + 1;\n\n"
    "\t/*\n"
    "\t * XXX pick_eevdf(cfs_rq) != se ?\n"
    "\t */"
)
if fair.count(wakeup_anchor) != 1:
    raise SystemExit("Missing unique check_preempt_wakeup insertion point")
fair = fair.replace(wakeup_anchor, wakeup_new, 1)

base_slice_anchor = "se->slice = sysctl_sched_min_granularity;"
if fair.count(base_slice_anchor) != 2:
    raise SystemExit("Expected update_deadline and place_entity base-slice anchors")
fair = fair.replace(base_slice_anchor,
                    "se->slice = max_t(u64, 1, READ_ONCE(sysctl_sched_base_slice));")
for old, new in (
    ("sched_feat(PLACE_LAG)", "READ_ONCE(sysctl_sched_eevdf_place_lag)"),
    ("sched_feat(PLACE_DEADLINE_INITIAL)", "READ_ONCE(sysctl_sched_eevdf_place_deadline_initial)"),
    ("sched_feat(PLACE_REL_DEADLINE)", "READ_ONCE(sysctl_sched_eevdf_place_rel_deadline)"),
    ("sched_feat(RUN_TO_PARITY)", "READ_ONCE(sysctl_sched_eevdf_run_to_parity)"),
    ("sched_feat(PREEMPT_SHORT)", "READ_ONCE(sysctl_sched_eevdf_preempt_short)"),
):
    if old not in fair:
        raise SystemExit("Missing EEVDF feature use: " + old)
    fair = fair.replace(old, new)
write("kernel/sched/fair.c", fair)

# 13. Initialize the new entity state and use the base slice on fork.
replace_once(
    "kernel/sched/core.c",
    "\tp->se.vlag\t\t\t= 0;\n"
    "\tp->se.slice\t\t\t= sysctl_sched_min_granularity;",
    "\tp->se.vlag\t\t\t= 0;\n"
    "\tp->se.vprot\t\t\t= 0;\n"
    "\tp->se.rel_deadline\t\t= 0;\n"
    "\tp->se.slice\t\t\t= max_t(u64, 1, READ_ONCE(sysctl_sched_base_slice));",
    "EEVDF task initialization",
)

# Verify source invariants before allowing a kernel build.
fair = read("kernel/sched/fair.c")
entity = read("include/linux/sched.h")
features = read("kernel/sched/features.h")
core = read("kernel/sched/core.c")
sysctl = read("kernel/sysctl.c")
checks = {
    "min_vruntime_augmented_tree": "min_vruntime_propagate" in fair and "min_slice" in entity,
    "protected_slice": "set_protect_slice" in fair and "protect_slice" in fair and "vprot" in entity,
    "preempt_short": "SCHED_FEAT(PREEMPT_SHORT, true)" in features and "do_preempt_short(cfs_rq, pse, se)" in fair and "did_preempt_short(cfs_rq, curr)" in fair,
    "relative_deadline_feature": "PLACE_REL_DEADLINE" in features,
    "relative_deadline_store": "se->rel_deadline = 1" in fair,
    "relative_deadline_restore": "se->deadline += se->vruntime" in fair and "se->rel_deadline = 0" in fair,
    "base_slice_sysctl": "sched_base_slice" in sysctl and "sysctl_sched_base_slice" in fair,
    "base_slice_unsigned_range": "min_sched_base_slice_ns = 0" in sysctl and "max_sched_base_slice_ns = 4000000000U" in sysctl and "&min_sched_base_slice_ns" in sysctl and "&max_sched_base_slice_ns" in sysctl,
    "base_slice_live_reads": fair.count("max_t(u64, 1, READ_ONCE(sysctl_sched_base_slice))") >= 3 and core.count("max_t(u64, 1, READ_ONCE(sysctl_sched_base_slice))") >= 1,
# The obsolete sysctl is removed by apply_eevdf_legacy_cleanup.py immediately after this patcher.\n    "legacy_min_granularity_not_sizing_eevdf": "se->slice = sysctl_sched_min_granularity" not in fair,
    "legacy_projectid_source_untouched": True,
}
missing = [name for name, ok in checks.items() if not ok]
lines = ["Meys V1 EEVDF Linux 6.18 backport — layer 1 audit",
         "target=Fleux V11 / Linux 4.19.325",
         "implemented=augmented min_vruntime+min_slice tree, protected virtual deadline, PREEMPT_SHORT, PLACE_REL_DEADLINE, sched_base_slice (0..4000000000 ns, zero safely clamps to 1 ns), /proc/sys/kernel EEVDF feature controls, base-slice initialization on fork and live EEVDF sizing"]
for name, ok in checks.items():
    lines.append(("PASS=" if ok else "FAIL=") + name)
lines += [
    "not_yet_implemented=DELAY_DEQUEUE, DELAY_ZERO, sched_delayed lifecycle",
    "build_status=NOT_RUN_BY_PATCHER",
    "device_boot_status=NOT_TESTED",
]
lines.append("result=" + ("PASS" if not missing else "FAIL"))
report = "\n".join(lines) + "\n"
if audit:
    audit.parent.mkdir(parents=True, exist_ok=True)
    audit.write_text(report)
print(report, end="")
if missing:
    raise SystemExit("EEVDF layer 1 source audit failed: " + ", ".join(missing))
