#!/usr/bin/env python3
"""Backport EEVDF delayed dequeue to Fleux 4.19 with legacy scheduler accounting."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: 0002-delayed-dequeue-618.py SOURCE_DIR AUDIT_FILE")
root = Path(sys.argv[1])
audit = Path(sys.argv[2])

def read(path):
    return (root / path).read_text()

def write(path, data):
    (root / path).write_text(data)

def replace_once(path, old, new, label):
    src = read(path)
    count = src.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor in {path}, found {count}")
    write(path, src.replace(old, new))

def replace_function(path, name, transform, expected=1):
    src = read(path)
    pat = re.compile(r"static\s+void\s+" + re.escape(name) + r"\s*\([^;]*?\)\s*\{")
    matches = list(pat.finditer(src))
    if len(matches) != expected:
        raise SystemExit(f"{name}: expected {expected} function definition(s) in {path}, found {len(matches)}")
    for m in reversed(matches):
        brace = src.find("{", m.start())
        depth = 0
        end = None
        for i in range(brace, len(src)):
            if src[i] == "{":
                depth += 1
            elif src[i] == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        if end is None:
            raise SystemExit(f"{name}: unterminated function")
        old = src[m.start():end]
        new = transform(old)
        src = src[:m.start()] + new + src[end:]
    write(path, src)

def replace_count(path, old, new, expected, label):
    src = read(path)
    count = src.count(old)
    if count != expected:
        raise SystemExit(f"{label}: expected {expected} anchors in {path}, found {count}")
    write(path, src.replace(old, new))


# Entity state and generic scheduler flags.
if "sched_delayed" not in read("include/linux/sched.h"):
    raise SystemExit("layer 1 must initialize sched_entity.sched_delayed before layer 2")
replace_once(
    "kernel/sched/sched.h",
    "#define DEQUEUE_NOCLOCK\t\t0x08 /* Matches ENQUEUE_NOCLOCK */\n",
    "#define DEQUEUE_NOCLOCK\t\t0x08 /* Matches ENQUEUE_NOCLOCK */\n"
    "#define DEQUEUE_SPECIAL\t\t0x10 /* Special states must not be delayed */\n"
    "#define DEQUEUE_DELAYED\t\t0x200 /* Final removal of a delayed entity */\n",
    "dequeue flags",
)
replace_once(
    "kernel/sched/sched.h",
    "#define ENQUEUE_INITIAL\t\t0x80\n",
    "#define ENQUEUE_INITIAL\t\t0x80\n"
    "#define ENQUEUE_DELAYED\t\t0x200 /* Re-activate a delayed entity */\n",
    "enqueue delayed flag",
)
replace_once(
    "kernel/sched/sched.h",
    "\tvoid (*dequeue_task) (struct rq *rq, struct task_struct *p, int flags);",
    "\tbool (*dequeue_task) (struct rq *rq, struct task_struct *p, int flags);",
    "sched_class dequeue callback contract",
)
replace_once(
    "kernel/sched/sched.h",
    "static inline long se_runnable(struct sched_entity *se)\n{\n"
    "\treturn scale_load_down(se->runnable_weight);\n}",
    "static inline long se_runnable(struct sched_entity *se)\n{\n"
    "\tif (se->sched_delayed)\n"
    "\t\treturn 0;\n"
    "\treturn scale_load_down(se->runnable_weight);\n}",
    "PELT excludes delayed entities",
)
replace_once(
    "kernel/sched/sched.h",
    "extern void deactivate_task(struct rq *rq, struct task_struct *p, int flags);",
    "extern void deactivate_task(struct rq *rq, struct task_struct *p, int flags);\n"
    "extern void __block_task(struct rq *rq, struct task_struct *p);",
    "delayed block helper declaration",
)

# The generic dequeue operation must be able to leave a task on the runqueue
# while the fair class delays its removal. Bookkeeping is performed exactly
# once: a delayed task is already absent from PSI/uclamp until it wakes.
replace_once(
    "kernel/sched/core.c",
    "static inline void dequeue_task(struct rq *rq, struct task_struct *p, int flags)\n"
    "{\n"
    "\tif (!(flags & DEQUEUE_NOCLOCK))\n"
    "\t\tupdate_rq_clock(rq);\n\n"
    "\tif (!(flags & DEQUEUE_SAVE)) {\n"
    "\t\tsched_info_dequeued(rq, p);\n"
    "\t\tpsi_dequeue(p, flags & DEQUEUE_SLEEP);\n"
    "\t}\n\n"
    "\tuclamp_rq_dec(rq, p);\n"
    "\tp->sched_class->dequeue_task(rq, p, flags);\n"
    "}",
    "static inline bool dequeue_task(struct rq *rq, struct task_struct *p, int flags)\n"
    "{\n"
    "\tif (!(flags & DEQUEUE_NOCLOCK))\n"
    "\t\tupdate_rq_clock(rq);\n\n"
    "\tif (!p->se.sched_delayed && !(flags & DEQUEUE_SAVE)) {\n"
    "\t\tsched_info_dequeued(rq, p);\n"
    "\t\tpsi_dequeue(p, flags & DEQUEUE_SLEEP);\n"
    "\t}\n\n"
    "\tif (!p->se.sched_delayed)\n"
    "\t\tuclamp_rq_dec(rq, p);\n"
    "\treturn p->sched_class->dequeue_task(rq, p, flags);\n"
    "}",
    "generic bool dequeue",
)
replace_once(
    "kernel/sched/core.c",
    "static inline void enqueue_task(struct rq *rq, struct task_struct *p, int flags)\n"
    "{\n"
    "\tif (!(flags & ENQUEUE_NOCLOCK))\n"
    "\t\tupdate_rq_clock(rq);\n\n"
    "\tif (!(flags & ENQUEUE_RESTORE)) {\n"
    "\t\tsched_info_queued(rq, p);\n"
    "\t\tpsi_enqueue(p, flags & ENQUEUE_WAKEUP);\n"
    "\t}\n\n"
    "\tuclamp_rq_inc(rq, p);\n"
    "\tp->sched_class->enqueue_task(rq, p, flags);\n\n"
    "\t/* update last_enqueued_ts for big task rotation */\n"
    "\tp->last_enqueued_ts = ktime_get_ns();\n"
    "}",
    "static inline void enqueue_task(struct rq *rq, struct task_struct *p, int flags)\n"
    "{\n"
    "\tif (!(flags & ENQUEUE_NOCLOCK))\n"
    "\t\tupdate_rq_clock(rq);\n\n"
    "\tif (p->se.sched_delayed && (flags & ENQUEUE_WAKEUP))\n"
    "\t\tflags |= ENQUEUE_DELAYED;\n\n"
    "\tif ((!p->se.sched_delayed || (flags & ENQUEUE_DELAYED)) &&\n"
    "\t    !(flags & ENQUEUE_RESTORE)) {\n"
    "\t\tsched_info_queued(rq, p);\n"
    "\t\tpsi_enqueue(p, flags & ENQUEUE_WAKEUP);\n"
    "\t}\n\n"
    "\tif (!p->se.sched_delayed || (flags & ENQUEUE_DELAYED))\n"
    "\t\tuclamp_rq_inc(rq, p);\n"
    "\tp->sched_class->enqueue_task(rq, p, flags);\n\n"
    "\t/* update last_enqueued_ts for big task rotation */\n"
    "\tif (!p->se.sched_delayed || (flags & ENQUEUE_DELAYED))\n"
    "\t\tp->last_enqueued_ts = ktime_get_ns();\n"
    "}",
    "generic delayed enqueue bookkeeping",
)

# Split the sleep transition from ordinary dequeue. A false return means the
# fair class retained the entity for lag decay and must not clear task->on_rq.
replace_once(
    "kernel/sched/core.c",
    "void deactivate_task(struct rq *rq, struct task_struct *p, int flags)\n"
    "{\n"
    "\tif (task_contributes_to_load(p))\n"
    "\t\trq->nr_uninterruptible++;\n\n"
    "\tdequeue_task(rq, p, flags);\n"
    "}",
    "void deactivate_task(struct rq *rq, struct task_struct *p, int flags)\n"
    "{\n"
    "\tif (task_contributes_to_load(p))\n"
    "\t\trq->nr_uninterruptible++;\n\n"
    "\tdequeue_task(rq, p, flags);\n"
    "}\n\n"
    "void __block_task(struct rq *rq, struct task_struct *p)\n"
    "{\n"
    "\tif (task_contributes_to_load(p))\n"
    "\t\trq->nr_uninterruptible++;\n\n"
    "\tif (p->in_iowait) {\n"
    "\t\tatomic_inc(&rq->nr_iowait);\n"
    "\t\tdelayacct_blkio_start();\n"
    "\t}\n\n"
    "\tWRITE_ONCE(p->on_rq, 0);\n"
    "}\n\n"
    "static void block_task(struct rq *rq, struct task_struct *p, int flags)\n"
    "{\n"
    "\tif (dequeue_task(rq, p, DEQUEUE_SLEEP | flags))\n"
    "\t\t__block_task(rq, p);\n"
    "}",
    "split block and dequeue",
)
replace_once(
    "kernel/sched/core.c",
    "\t\t} else {\n"
    "\t\t\tdeactivate_task(rq, prev, DEQUEUE_SLEEP | DEQUEUE_NOCLOCK);\n"
    "\t\t\tprev->on_rq = 0;\n\n"
    "\t\t\tif (prev->in_iowait) {\n"
    "\t\t\t\tatomic_inc(&rq->nr_iowait);\n"
    "\t\t\t\tdelayacct_blkio_start();\n"
    "\t\t\t}\n",
    "\t\t} else {\n"
    "\t\t\tint block_flags = DEQUEUE_NOCLOCK;\n"
    "\t\t\tif (prev->state & (TASK_STOPPED | TASK_TRACED | TASK_DEAD | TASK_PARKED))\n"
    "\t\t\t\tblock_flags |= DEQUEUE_SPECIAL;\n"
    "\t\t\tif (prev->flags & PF_FROZEN)\n"
    "\t\t\t\tblock_flags |= DEQUEUE_SPECIAL;\n"
    "\t\t\tblock_task(rq, prev, block_flags);\n",
    "schedule delayed sleep transition",
)
# Wakeups of an entity that is still queued but delayed must requeue it before
# the wakeup is made visible to the fair picker.
replace_once(
    "kernel/sched/core.c",
    "\tif (task_on_rq_queued(p)) {\n"
    "\t\t/* check_preempt_curr() may use rq clock */\n"
    "\t\tupdate_rq_clock(rq);\n"
    "\t\tttwu_do_wakeup(rq, p, wake_flags, &rf);",
    "\tif (task_on_rq_queued(p)) {\n"
    "\t\t/* check_preempt_curr() may use rq clock */\n"
    "\t\tupdate_rq_clock(rq);\n"
    "\t\tif (p->se.sched_delayed) {\n"
    "\t\t\tp->sched_contributes_to_load = 0;\n"
    "\t\t\tenqueue_task(rq, p, ENQUEUE_WAKEUP | ENQUEUE_NOCLOCK | ENQUEUE_DELAYED);\n"
    "\t\t}\n"
    "\t\tttwu_do_wakeup(rq, p, wake_flags, &rf);",
    "remote delayed wakeup",
)
replace_once(
    "kernel/sched/core.c",
    "\tif (!(p->state & TASK_NORMAL))\n"
    "\t\tgoto out;\n\n"
    "\ttrace_sched_waking(p);\n\n"
    "\tif (!task_on_rq_queued(p)) {",
    "\tif (!(p->state & TASK_NORMAL))\n"
    "\t\tgoto out;\n\n"
    "\ttrace_sched_waking(p);\n\n"
    "\tif (p->se.sched_delayed)\n"
    "\t\tp->sched_contributes_to_load = 0;\n\n"
    "\tif (task_on_rq_queued(p) && p->se.sched_delayed)\n"
    "\t\tenqueue_task(rq, p, ENQUEUE_WAKEUP | ENQUEUE_NOCLOCK | ENQUEUE_DELAYED);\n\n"
    "\tif (!task_on_rq_queued(p)) {",
    "local delayed wakeup",
)
if "p->se.sched_delayed" not in read("kernel/sched/core.c"):
    raise SystemExit("layer 1 must initialize sched_delayed in __sched_fork")

replace_once(
    "kernel/sched/core.c",
    "\tp->sched_contributes_to_load = !!task_contributes_to_load(p);",
    "\tp->sched_contributes_to_load = !!task_contributes_to_load(p) &&\n"
    "\t\t!p->se.sched_delayed;",
    "delayed wake load contribution",
)

# A task woken while still delayed never entered nr_iowait or started
# blkio delay accounting. Do not decrement/end counters that were not started.
replace_count(
    "kernel/sched/core.c",
    "\tif (p->in_iowait) {\n"
    "\t\tdelayacct_blkio_end(p);\n"
    "\t\tatomic_dec(&task_rq(p)->nr_iowait);\n"
    "\t}",
    "\tif (p->in_iowait && !p->se.sched_delayed) {\n"
    "\t\tdelayacct_blkio_end(p);\n"
    "\t\tatomic_dec(&task_rq(p)->nr_iowait);\n"
    "\t}",
    2,
    "delayed wake iowait accounting",
)
replace_once(
    "kernel/sched/core.c",
    "\t\tif (p->in_iowait) {\n"
    "\t\t\tdelayacct_blkio_end(p);\n"
    "\t\t\tatomic_dec(&rq->nr_iowait);\n"
    "\t\t}",
    "\t\tif (p->in_iowait && !p->se.sched_delayed) {\n"
    "\t\t\tdelayacct_blkio_end(p);\n"
    "\t\t\tatomic_dec(&rq->nr_iowait);\n"
    "\t\t}",
    "local delayed wake iowait accounting",
)

replace_once(
    "kernel/sched/core.c",
    "\t\twake_flags |= WF_MIGRATED;\n"
    "\t\tpsi_ttwu_dequeue(p);\n"
    "\t\tset_task_cpu(p, cpu);",
    "\t\twake_flags |= WF_MIGRATED;\n"
    "\t\tif (!p->se.sched_delayed)\n"
    "\t\t\tpsi_ttwu_dequeue(p);\n"
    "\t\tset_task_cpu(p, cpu);",
    "delayed wake PSI migration",
)

# Policy and PI transitions from fair to RT/DL must turn a sleeping delayed
# task into an ordinary blocked task rather than enqueue it in the new class.
replace_once(
    "kernel/sched/core.c",
    "\tint queue_flags = DEQUEUE_SAVE | DEQUEUE_MOVE | DEQUEUE_NOCLOCK;\n\tstruct rq *rq;",
    "\tint queue_flags = DEQUEUE_SAVE | DEQUEUE_MOVE | DEQUEUE_NOCLOCK;\n"
    "\tbool delayed_class_change;\n\tstruct rq *rq;",
    "setscheduler delayed transition local",
)
replace_once(
    "kernel/sched/core.c",
    "\tqueued = task_on_rq_queued(p);\n\trunning = task_current(rq, p);\n"
    "\tif (queued)\n\t\tdequeue_task(rq, p, queue_flags);\n"
    "\tif (running)\n\t\tput_prev_task(rq, p);\n\n\tprev_class = p->sched_class;",
    "\tqueued = task_on_rq_queued(p);\n\trunning = task_current(rq, p);\n"
    "\tdelayed_class_change = p->se.sched_delayed && !fair_policy(policy);\n"
    "\tif (queued)\n\t\tdequeue_task(rq, p, queue_flags |\n"
    "\t\t\t     (delayed_class_change ? DEQUEUE_SLEEP | DEQUEUE_DELAYED : 0));\n"
    "\tif (delayed_class_change) {\n"
    "\t\tqueued = 0;\n"
    "#ifdef CONFIG_SMP\n"
    "\t\tlist_del_init(&p->se.group_node);\n"
    "#endif\n"
    "\t}\n"
    "\tif (running)\n\t\tput_prev_task(rq, p);\n\n\tprev_class = p->sched_class;",
    "setscheduler delayed class exit",
)
replace_once(
    "kernel/sched/core.c",
    "void rt_mutex_setprio(struct task_struct *p, struct task_struct *pi_task)\n{\n"
    "\tint prio, oldprio, queued, running, queue_flag =\n"
    "\t\tDEQUEUE_SAVE | DEQUEUE_MOVE | DEQUEUE_NOCLOCK;",
    "void rt_mutex_setprio(struct task_struct *p, struct task_struct *pi_task)\n{\n"
    "\tint prio, oldprio, queued, running, queue_flag =\n"
    "\t\tDEQUEUE_SAVE | DEQUEUE_MOVE | DEQUEUE_NOCLOCK;\n"
    "\tbool delayed_class_change;",
    "PI delayed transition local",
)
replace_once(
    "kernel/sched/core.c",
    "\tprev_class = p->sched_class;\n\tqueued = task_on_rq_queued(p);\n"
    "\trunning = task_current(rq, p);\n"
    "\tif (queued)\n\t\tdequeue_task(rq, p, queue_flag);\n"
    "\tif (running)\n\t\tput_prev_task(rq, p);",
    "\tprev_class = p->sched_class;\n\tqueued = task_on_rq_queued(p);\n"
    "\trunning = task_current(rq, p);\n"
    "\tdelayed_class_change = p->se.sched_delayed && (dl_prio(prio) || rt_prio(prio));\n"
    "\tif (queued)\n\t\tdequeue_task(rq, p, queue_flag |\n"
    "\t\t\t     (delayed_class_change ? DEQUEUE_SLEEP | DEQUEUE_DELAYED : 0));\n"
    "\tif (delayed_class_change) {\n"
    "\t\tqueued = 0;\n"
    "#ifdef CONFIG_SMP\n"
    "\t\tlist_del_init(&p->se.group_node);\n"
    "#endif\n"
    "\t}\n"
    "\tif (running)\n\t\tput_prev_task(rq, p);",
    "PI delayed class exit",
)

# Every non-fair scheduling class completes a dequeue synchronously.
for path, name in [
    ("kernel/sched/rt.c", "dequeue_task_rt"),
    ("kernel/sched/deadline.c", "dequeue_task_dl"),
    ("kernel/sched/stop_task.c", "dequeue_task_stop"),
    ("kernel/sched/idle.c", "dequeue_task_idle"),
]:
    def sync_dequeue(fn):
        fn = fn.replace("static void", "static bool", 1)
        close = fn.rfind("}")
        fn = fn[:close].rstrip() + "\n\treturn true;\n" + fn[close:]
        return fn
    replace_function(path, name, sync_dequeue)

# EEVDF delayed state machine in the fair class.
replace_once(
    "kernel/sched/features.h",
    "SCHED_FEAT(PLACE_DEADLINE_INITIAL, true)\n"
    "SCHED_FEAT(PLACE_REL_DEADLINE, true)\n"
    "SCHED_FEAT(RUN_TO_PARITY, true)",
    "SCHED_FEAT(PLACE_DEADLINE_INITIAL, true)\n"
    "SCHED_FEAT(PLACE_REL_DEADLINE, true)\n"
    "SCHED_FEAT(RUN_TO_PARITY, true)\n"
    "/* Keep ineligible sleeping tasks in the EEVDF competition until selected. */\n"
    "SCHED_FEAT(DELAY_DEQUEUE, true)\n"
    "/* Clip positive lag when delayed tasks wake or are finally dequeued. */\n"
    "SCHED_FEAT(DELAY_ZERO, true)",
    "delayed dequeue features",
)

fair = read("kernel/sched/fair.c")
anchor = "static __always_inline void return_cfs_rq_runtime(struct cfs_rq *cfs_rq);\n\nstatic void\n"
if fair.count(anchor) != 1:
    raise SystemExit("delayed helpers: expected unique dequeue_entity preamble")
helpers = r'''static __always_inline void return_cfs_rq_runtime(struct cfs_rq *cfs_rq);

static inline void eevdf_h_nr_running_inc(struct cfs_rq *cfs_rq,
					  struct task_struct *p,
					  bool account_walt)
{
	cfs_rq->h_nr_running++;
#ifdef CONFIG_SCHED_WALT
	if (account_walt)
		walt_inc_cfs_cumulative_runnable_avg(cfs_rq, p);
#endif
}

static inline void eevdf_h_nr_running_dec(struct cfs_rq *cfs_rq,
					  struct task_struct *p,
					  bool account_walt)
{
	cfs_rq->h_nr_running--;
#ifdef CONFIG_SCHED_WALT
	if (account_walt)
		walt_dec_cfs_cumulative_runnable_avg(cfs_rq, p);
#endif
}

static void set_delayed(struct sched_entity *se)
{
	struct task_struct *p;
	struct rq *rq;

	se->sched_delayed = 1;

	/* Group entities carry no independent task WALT demand. */
	if (!entity_is_task(se)) {
		struct cfs_rq *cfs_rq = cfs_rq_of(se);

		update_load_avg(cfs_rq, se, UPDATE_TG);
		return;
	}

	p = task_of(se);
	rq = rq_of(cfs_rq_of(se));
	for_each_sched_entity(se) {
		struct cfs_rq *cfs_rq = cfs_rq_of(se);

		eevdf_h_nr_running_dec(cfs_rq, p, true);
		update_load_avg(cfs_rq, se, UPDATE_TG);
#ifdef CONFIG_SCHED_HMP
		if (sched_feat(SCHED_HMP) && entity_is_task(se))
			hmp_dequeue_entity_load_avg(cfs_rq, se);
#endif
		update_cfs_group(se);

		if (cfs_rq_throttled(cfs_rq))
			break;
	}
#ifdef CONFIG_SCHED_WALT
	walt_dec_cumulative_runnable_avg(rq, p);
#endif
}

static void clear_delayed(struct sched_entity *se, bool requeue)
{
	struct task_struct *p;

	se->sched_delayed = 0;

	if (!entity_is_task(se))
		return;

	p = task_of(se);
	for_each_sched_entity(se) {
		struct cfs_rq *cfs_rq = cfs_rq_of(se);

		eevdf_h_nr_running_inc(cfs_rq, p, requeue);
		if (requeue) {
			update_load_avg(cfs_rq, se, UPDATE_TG);
#ifdef CONFIG_SCHED_HMP
			if (sched_feat(SCHED_HMP) && entity_is_task(se))
				hmp_enqueue_entity_load_avg(cfs_rq, se);
#endif
			update_cfs_group(se);
		}

		if (cfs_rq_throttled(cfs_rq))
			break;
	}
}

static inline void finish_delayed_dequeue_entity(struct sched_entity *se)
{
	clear_delayed(se, false);
	if (sched_feat(DELAY_ZERO) && se->vlag > 0)
		se->vlag = 0;
}

static void requeue_delayed_entity(struct sched_entity *se)
{
	for_each_sched_entity(se) {
		struct cfs_rq *cfs_rq = cfs_rq_of(se);

		if (!se->sched_delayed) {
			if (cfs_rq_throttled(cfs_rq))
				break;
			continue;
		}

		if (!se->on_rq) {
			if (sched_feat(DELAY_ZERO)) {
				update_entity_lag(cfs_rq, se);
				if (se->vlag > 0) {
					se->vlag = 0;
					place_entity(cfs_rq, se, 0);
				}
			}
			se->sched_delayed = 0;
			if (cfs_rq_throttled(cfs_rq))
				break;
			continue;
		}

		if (sched_feat(DELAY_ZERO)) {
			update_entity_lag(cfs_rq, se);
			if (se->vlag > 0) {
				if (se != cfs_rq->curr)
					__dequeue_entity(cfs_rq, se);
				se->vlag = 0;
				place_entity(cfs_rq, se, 0);
				if (se != cfs_rq->curr)
					__enqueue_entity(cfs_rq, se);
			}
		}

		clear_delayed(se, true);
		update_load_avg(cfs_rq, se, UPDATE_TG);
		update_cfs_group(se);
	}
}

static void
'''
fair = fair.replace(anchor, helpers, 1)
write("kernel/sched/fair.c", fair)

# Convert dequeue_entity to a fallible operation. A false return means the
# entity is retained in the tree and its task remains queued-but-not-runnable.
replace_function(
    "kernel/sched/fair.c",
    "dequeue_entity",
    lambda fn: (
        fn.replace("static void", "static bool", 1)
        .replace(
            "\t/*\n\t * Update run-time statistics of the 'current'.\n\t */\n\tupdate_curr(cfs_rq);",
            "\tif (flags & DEQUEUE_DELAYED) {\n"
            "\t\tWARN_ON_ONCE(!se->sched_delayed);\n"
            "\t} else {\n"
            "\t\tbool delay = flags & DEQUEUE_SLEEP;\n"
            "\t\tif (flags & DEQUEUE_SPECIAL)\n"
            "\t\t\tdelay = false;\n"
            "\t\tWARN_ON_ONCE(delay && se->sched_delayed);\n"
            "\t\tupdate_curr(cfs_rq);\n"
            "\t\tif (sched_feat(DELAY_DEQUEUE) && delay &&\n"
            "\t\t    !throttled_hierarchy(cfs_rq) &&\n"
            "\t\t    !entity_eligible(cfs_rq, se)) {\n"
            "\t\t\tif (cfs_rq->next == se)\n"
            "\t\t\t\tcfs_rq->next = NULL;\n"
            "\t\t\tset_delayed(se);\n"
            "\t\t\treturn false;\n"
            "\t\t}\n"
            "\t}",
            1
        )
        .replace(
            "\tif ((flags & (DEQUEUE_SAVE | DEQUEUE_MOVE)) != DEQUEUE_SAVE)\n"
            "\t\tupdate_min_vruntime(cfs_rq);\n"
            "}",
            "\tif ((flags & (DEQUEUE_SAVE | DEQUEUE_MOVE)) != DEQUEUE_SAVE)\n"
            "\t\tupdate_min_vruntime(cfs_rq);\n\n"
            "\tif (flags & DEQUEUE_DELAYED)\n"
            "\t\tfinish_delayed_dequeue_entity(se);\n\n"
            "\treturn true;\n"
            "}",
            1
        )
    )
)

# Keep the throttling path synchronous; a throttled entity cannot wait for
# virtual-time eligibility while its CFS bandwidth is being removed.
fair = read("kernel/sched/fair.c")
old = "dequeue_entity(qcfs_rq, se, DEQUEUE_SLEEP);"
if fair.count(old) != 1:
    raise SystemExit("throttle dequeue: expected one legacy callsite")
fair = fair.replace(
    old,
    "dequeue_entity(cfs_rq, se, DEQUEUE_SLEEP | DEQUEUE_SPECIAL |\n"
    "\t\t\t(se->sched_delayed ? DEQUEUE_DELAYED : 0));",
    1,
)
write("kernel/sched/fair.c", fair)

# The fair dequeue callback is now bool and owns the one-time runqueue count
# decrement. A delayed migration removes/re-adds tree membership without
# changing runnable counts; final delayed removal blocks the task exactly once.
fair = read("kernel/sched/fair.c")
start = fair.index("static void dequeue_task_fair(struct rq *rq, struct task_struct *p, int flags)")
end = fair.index("\n#ifdef CONFIG_SMP", start)
new_dequeue = r'''static bool dequeue_task_fair(struct rq *rq, struct task_struct *p, int flags)
{
	struct cfs_rq *cfs_rq;
	struct sched_entity *se = &p->se;
	bool task_delayed = se->sched_delayed;
	bool delayed_dequeue = flags & DEQUEUE_DELAYED;
	bool delayed_migration = task_delayed && !delayed_dequeue;
	int task_sleep = flags & DEQUEUE_SLEEP;

	/* Exit/freezer transitions must not leave a delayed entity queued. */
	if (task_delayed && (flags & DEQUEUE_SPECIAL)) {
		flags |= DEQUEUE_DELAYED;
		delayed_dequeue = true;
		delayed_migration = false;
	}
	if (delayed_migration)
		flags |= DEQUEUE_SPECIAL;

	if (!task_delayed && !delayed_dequeue) {
		schedtune_dequeue_task(p, cpu_of(rq));
		util_est_dequeue(&rq->cfs, p, task_sleep);
	}

	for_each_sched_entity(se) {
		cfs_rq = cfs_rq_of(se);
		if (!delayed_migration) {
			if (se->sched_delayed)
				flags |= DEQUEUE_DELAYED;
			else
				flags &= ~DEQUEUE_DELAYED;
		}
		if (!se->on_rq) {
			if (cfs_rq_throttled(cfs_rq))
				break;
			if (!delayed_migration)
				eevdf_h_nr_running_dec(cfs_rq, p, !delayed_dequeue);
			if (cfs_rq->load.weight) {
				se = parent_entity(se);
				break;
			}
			continue;
		}
		if (!dequeue_entity(cfs_rq, se, flags)) {
			if (entity_is_task(se)) {
				/* The task stays queued in the EEVDF tree, but is no longer runnable. */
				sub_nr_running(rq, 1);
#ifdef CONFIG_MTK_CORE_CTL
				inc_nr_heavy_running(3, p, -1, false);
#endif
				hrtick_update(rq);
				return false;
			}

			/* A delayed group entity is retained, but this task is gone. */
			if (cfs_rq_throttled(cfs_rq))
				break;
			if (!delayed_migration)
				eevdf_h_nr_running_dec(cfs_rq, p, !delayed_dequeue);
			update_cfs_group(se);
			se = parent_entity(se);
			break;
		}

		if (cfs_rq_throttled(cfs_rq))
			break;

		if (!delayed_migration)
			eevdf_h_nr_running_dec(cfs_rq, p, !delayed_dequeue);

		/* Don't dequeue parent if it has other entities besides us. */
		if (cfs_rq->load.weight) {
			se = parent_entity(se);
			if (task_sleep && se && !throttled_hierarchy(cfs_rq))
				set_next_buddy(se);
			break;
		}

		flags |= DEQUEUE_SLEEP;
	}

	for_each_sched_entity(se) {
		cfs_rq = cfs_rq_of(se);
		if (!delayed_migration)
			eevdf_h_nr_running_dec(cfs_rq, p, !delayed_dequeue);

		if (cfs_rq_throttled(cfs_rq))
			break;

		update_load_avg(cfs_rq, se, UPDATE_TG);
		update_cfs_group(se);
	}

	if (!se && !delayed_migration && !delayed_dequeue) {
#ifdef CONFIG_MTK_CORE_CTL
		inc_nr_heavy_running(3, p, -1, false);
#endif
		sub_nr_running(rq, 1);
#ifdef CONFIG_SCHED_WALT
		walt_dec_cumulative_runnable_avg(rq, p);
#endif
	}

	if (delayed_dequeue) {
		hrtick_update(rq);
		/* Must be last: after this, wakeup may migrate and free the task. */
		__block_task(rq, p);
		return true;
	}

	hrtick_update(rq);
	return true;
}
'''
fair = fair[:start] + new_dequeue + fair[end:]
write("kernel/sched/fair.c", fair)

# Delayed wakeups rejoin the existing tree entity; migration/affinity changes
# reinsert the entity without making it runnable.
fair = read("kernel/sched/fair.c")
fn_start = fair.index("enqueue_task_fair(struct rq *rq, struct task_struct *p, int flags)")
brace = fair.index("{", fn_start)
depth = 0
fn_end = None
for i in range(brace, len(fair)):
    if fair[i] == "{":
        depth += 1
    elif fair[i] == "}":
        depth -= 1
        if depth == 0:
            fn_end = i + 1
            break
if fn_end is None:
    raise SystemExit("enqueue_task_fair: unterminated function")
fn = fair[fn_start:fn_end]
if fn.count("struct sched_entity *se = &p->se;") != 1:
    raise SystemExit("enqueue_task_fair: entity anchor mismatch")
fn = fn.replace(
    "struct sched_entity *se = &p->se;",
    "struct sched_entity *se = &p->se;\n\tbool task_delayed = se->sched_delayed;",
    1,
)
fn = fn.replace(
    "\tutil_est_enqueue(&rq->cfs, p);",
    "\tif (!task_delayed || (flags & ENQUEUE_DELAYED))\n\t\tutil_est_enqueue(&rq->cfs, p);",
    1,
)
fn = fn.replace(
    "\tschedtune_enqueue_task(p, cpu_of(rq));",
    "\tif (!task_delayed || (flags & ENQUEUE_DELAYED))\n\t\tschedtune_enqueue_task(p, cpu_of(rq));",
    1,
)
marker = "\t/*\n\t * If in_iowait is set, the code below may not trigger any cpufreq"
fn = fn.replace(
    marker,
    "\tif (!task_delayed)\n"
    "\t\trequeue_delayed_entity(parent_entity(se));\n\n" + marker,
    1,
)
marker = "\t/*\n\t * If in_iowait is set, the code below may not trigger any cpufreq"
if fn.count(marker) != 1:
    raise SystemExit("enqueue_task_fair: delayed wakeup insertion anchor mismatch")
fn = fn.replace(
    marker,
    "\tif (flags & ENQUEUE_DELAYED) {\n"
    "\t\trequeue_delayed_entity(se);\n"
    "\t\tfor_each_sched_entity(se) {\n"
    "\t\t\tcfs_rq = cfs_rq_of(se);\n"
    "\t\t\tif (cfs_rq_throttled(cfs_rq))\n"
    "\t\t\t\tbreak;\n"
    "\t\t\tif (!se->on_rq)\n"
    "\t\t\t\tenqueue_entity(cfs_rq, se, ENQUEUE_WAKEUP | ENQUEUE_NOCLOCK);\n"
    "\t\t}\n"
    "\t\tse = &p->se;\n"
    "\t\tif (!throttled_hierarchy(cfs_rq_of(se))) {\n"
    "\t\t\t#ifdef CONFIG_MTK_CORE_CTL\n"
    "\t\t\tinc_nr_heavy_running(2, p, 1, false);\n"
    "\t\t\t#endif\n"
    "\t\t\tadd_nr_running(rq, 1);\n"
    "#ifdef CONFIG_SCHED_WALT\n"
    "\t\t\twalt_inc_cumulative_runnable_avg(rq, p);\n"
    "#endif\n"
    "\t\t\tupdate_overutilized_status(rq);\n"
    "\t\t}\n"
    "\t\tif (p->in_iowait)\n"
    "\t\t\tcpufreq_update_util(rq, SCHED_CPUFREQ_IOWAIT);\n"
    "\t\tif (cfs_bandwidth_used()) {\n"
    "\t\t\tfor_each_sched_entity(se) {\n"
    "\t\t\t\tcfs_rq = cfs_rq_of(se);\n"
    "\t\t\t\tif (list_add_leaf_cfs_rq(cfs_rq))\n"
    "\t\t\t\t\tbreak;\n"
    "\t\t\t}\n"
    "\t\t}\n"
    "\t\tassert_list_leaf_cfs_rq(rq);\n"
    "\t\thrtick_update(rq);\n"
    "\t\treturn;\n"
    "\t}\n\n"
    "#ifdef CONFIG_SMP\n"
    "\tif (task_delayed)\n"
    "\t\tlist_move(&p->se.group_node, &rq->cfs_tasks);\n"
    "#endif\n\n" + marker,
    1,
)
fn = fn.replace(
    "\tif (p->in_iowait)\n\t\tcpufreq_update_util(rq, SCHED_CPUFREQ_IOWAIT);",
    "\tif (p->in_iowait && (!task_delayed || (flags & ENQUEUE_DELAYED)))\n"
    "\t\tcpufreq_update_util(rq, SCHED_CPUFREQ_IOWAIT);",
    1,
)
if fn.count("\t\tcfs_rq->h_nr_running++;") != 2:
    raise SystemExit("enqueue_task_fair: expected two h_nr_running increments")
fn = fn.replace(
    "\t\tcfs_rq->h_nr_running++;",
    "\t\tif (!task_delayed)\n\t\t\teevdf_h_nr_running_inc(cfs_rq, p, true);",
)
fn = fn.replace(
    "\t\tinc_nr_heavy_running(2, p, 1, false);",
    "\t\tif (!task_delayed)\n\t\t\tinc_nr_heavy_running(2, p, 1, false);",
    1,
)
fn = fn.replace(
    "\t\tadd_nr_running(rq, 1);",
    "\t\tif (!task_delayed) {\n"
    "\t\t\tadd_nr_running(rq, 1);\n"
    "#ifdef CONFIG_SCHED_WALT\n"
    "\t\t\twalt_inc_cumulative_runnable_avg(rq, p);\n"
    "#endif\n"
    "\t\t}",
    1,
)
fair = fair[:fn_start] + fn + fair[fn_end:]
write("kernel/sched/fair.c", fair)
# If EEVDF selects a delayed task, remove it from the tree and block it before
# returning a runnable entity. The task pointer is not touched afterwards.
fair = read("kernel/sched/fair.c")
proto = "static bool dequeue_task_fair(struct rq *rq, struct task_struct *p, int flags);\n"
if fair.count(proto) != 1:
    # The prototype is near the CFS bandwidth code; insert before picker.
    pick_anchor = "static struct sched_entity *\npick_next_entity(struct cfs_rq *cfs_rq, struct sched_entity *curr)"
    if fair.count(pick_anchor) != 1:
        raise SystemExit("pick_next_entity declaration anchor missing")
    fair = fair.replace(pick_anchor, proto + "\n" + pick_anchor, 1)
group_helper = r'''static void dequeue_delayed_group_entity(struct cfs_rq *cfs_rq,
					struct sched_entity *se)
{
	int flags = DEQUEUE_SLEEP | DEQUEUE_DELAYED;

	while (se) {
		cfs_rq = cfs_rq_of(se);
		if (!dequeue_entity(cfs_rq, se, flags))
			break;

		if (cfs_rq_throttled(cfs_rq) || cfs_rq->load.weight)
			break;

		se = parent_entity(se);
		if (se)
			flags = DEQUEUE_SLEEP |
				(se->sched_delayed ? DEQUEUE_DELAYED : 0);
	}
}

'''
pick_anchor = "static struct sched_entity *\npick_next_entity(struct cfs_rq *cfs_rq, struct sched_entity *curr)"
if fair.count(pick_anchor) != 1:
    raise SystemExit("group delayed cleanup insertion anchor mismatch")
fair = fair.replace(pick_anchor, group_helper + pick_anchor, 1)
write("kernel/sched/fair.c", fair)

old = "\treturn pick_eevdf(cfs_rq);\n}"
new = (
    "\t{\n"
    "\t\tstruct sched_entity *se = pick_eevdf(cfs_rq);\n"
    "\t\tif (se && se->sched_delayed) {\n"
    "\t\t\tif (entity_is_task(se))\n"
    "\t\t\t\tdequeue_task_fair(rq_of(cfs_rq), task_of(se),\n"
    "\t\t\t\t\t\t  DEQUEUE_SLEEP | DEQUEUE_DELAYED);\n"
    "\t\t\telse\n"
    "\t\t\t\tdequeue_delayed_group_entity(cfs_rq, se);\n"
    "\t\t\treturn NULL;\n"
    "\t\t}\n"
    "\t\treturn se;\n"
    "\t}\n"
    "}"
)
if fair.count(old) != 1:
    raise SystemExit("pick_next_entity return anchor mismatch")
fair = fair.replace(old, new, 1)
next_buddy_old = (
    "\tif (sched_feat(NEXT_BUDDY) &&\n"
    "\t    cfs_rq->next && entity_eligible(cfs_rq, cfs_rq->next))\n"
    "\t\treturn cfs_rq->next;"
)
next_buddy_new = (
    "\tif (sched_feat(NEXT_BUDDY) &&\n"
    "\t    cfs_rq->next && entity_eligible(cfs_rq, cfs_rq->next)) {\n"
    "\t\tif (cfs_rq->next->sched_delayed) {\n"
    "\t\t\tif (entity_is_task(cfs_rq->next))\n"
    "\t\t\t\tdequeue_task_fair(rq_of(cfs_rq), task_of(cfs_rq->next),\n"
    "\t\t\t\t\t\t  DEQUEUE_SLEEP | DEQUEUE_DELAYED);\n"
    "\t\t\telse\n"
    "\t\t\t\tdequeue_delayed_group_entity(cfs_rq, cfs_rq->next);\n"
    "\t\t\treturn NULL;\n"
    "\t\t}\n"
    "\t\treturn cfs_rq->next;\n"
    "\t}"
)
if fair.count(next_buddy_old) != 1:
    raise SystemExit("NEXT_BUDDY delayed-entity anchor mismatch")
fair = fair.replace(next_buddy_old, next_buddy_new, 1)
# A delayed entity can be removed while selecting; restart from the root.
fair = fair.replace(
    "\t\tse = pick_next_entity(cfs_rq, curr);\n"
    "\t\tcfs_rq = group_cfs_rq(se);",
    "\t\tse = pick_next_entity(cfs_rq, curr);\n"
    "\t\tif (!se) {\n"
    "\t\t\tcfs_rq = &rq->cfs;\n"
    "\t\t\tgoto again;\n"
    "\t\t}\n"
    "\t\tcfs_rq = group_cfs_rq(se);",
    1,
)
fair = fair.replace(
    "simple:\n#endif\n\n\tput_prev_task(rq, prev);\n\n\tdo {\n\t\tse = pick_next_entity(cfs_rq, NULL);\n"
    "\t\tset_next_entity(cfs_rq, se);\n"
    "\t\tcfs_rq = group_cfs_rq(se);\n"
    "\t} while (cfs_rq);",
    "simple:\n#endif\n\n\tput_prev_task(rq, prev);\n\nsimple_pick:\n\tdo {\n\t\tse = pick_next_entity(cfs_rq, NULL);\n"
    "\t\tif (!se) {\n"
    "\t\t\tcfs_rq = &rq->cfs;\n"
    "\t\t\tif (!cfs_rq->nr_running)\n"
    "\t\t\t\tgoto idle;\n"
    "\t\t\tgoto simple_pick;\n"
    "\t\t}\n"
    "\t\tset_next_entity(cfs_rq, se);\n"
    "\t\tcfs_rq = group_cfs_rq(se);\n"
    "\t} while (cfs_rq);",
    1,
)
write("kernel/sched/fair.c", fair)

# Defensive invariants: delayed entities may not be selected as current or
# used to trigger wakeup preemption.
replace_once(
    "kernel/sched/fair.c",
    "\tupdate_stats_curr_start(cfs_rq, se);\n\tcfs_rq->curr = se;",
    "\tWARN_ON_ONCE(se->sched_delayed);\n"
    "\tupdate_stats_curr_start(cfs_rq, se);\n\tcfs_rq->curr = se;",
    "do not run delayed entities",
)
replace_once(
    "kernel/sched/fair.c",
    "\tif (unlikely(se == pse))\n\t\treturn;",
    "\tif (unlikely(se == pse))\n\t\treturn;\n"
    "\tif (unlikely(pse->sched_delayed))\n\t\treturn;",
    "delayed task cannot preempt",
)

# Audit the actual source state. This is not a substitute for runtime tests.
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
}
src = {k: p.read_text(errors="replace") for k, p in paths.items()}
checks = {
    "feature_delay_dequeue": "SCHED_FEAT(DELAY_DEQUEUE, true)" in src["features"],
    "feature_delay_zero": "SCHED_FEAT(DELAY_ZERO, true)" in src["features"],
    "entity_delayed_state": "sched_delayed" in src["entity"],
    "entity_pelt_exclusion": "if (se->sched_delayed)" in src["sched"] and "return 0;" in src["sched"],
    "delayed_mark_clear": "set_delayed(" in src["fair"] and "clear_delayed(" in src["fair"],
    "delay_zero_final": "finish_delayed_dequeue_entity(" in src["fair"] and "DELAY_ZERO" in src["fair"],
    "delay_zero_wakeup": "requeue_delayed_entity(" in src["fair"] and "place_entity(cfs_rq, se, 0)" in src["fair"],
    "fallible_fair_dequeue": "static bool dequeue_task_fair(" in src["fair"] and "return false;" in src["fair"],
    "fallible_class_callback": "bool (*dequeue_task)" in src["sched"] and "return p->sched_class->dequeue_task" in src["core"],
    "generic_block_split": "static void block_task(" in src["core"] and "void __block_task(" in src["core"],
    "delayed_pick_cleanup": "DEQUEUE_SLEEP | DEQUEUE_DELAYED" in src["fair"],
    "delayed_remote_wakeup": "ENQUEUE_WAKEUP | ENQUEUE_NOCLOCK | ENQUEUE_DELAYED" in src["core"],
    "delayed_migration_preserved": "bool delayed_migration" in src["fair"] and "if (!delayed_migration)" in src["fair"],
    "special_state_exemption": "DEQUEUE_SPECIAL" in src["sched"] and "DEQUEUE_SPECIAL" in src["fair"],
    "no_delayed_preemption": "pse->sched_delayed" in src["fair"],
    "other_classes_return_success": all(
        re.search(r"static bool\s+" + name + r"\s*\(", src[k]) and
        re.search(r"return true;", src[k])
        for k, name in [("rt", "dequeue_task_rt"), ("dl", "dequeue_task_dl"),
                        ("stop", "dequeue_task_stop"), ("idle", "dequeue_task_idle")]
    ),
}
lines = ["Meys EEVDF DELAY_DEQUEUE backport — Fleux V12 / Linux 4.19",
         "scope=task and group entity delayed-dequeue lifecycle with legacy CFS hierarchy and MDM/EAS hooks",
         "reference=Linux v6.18 EEVDF delayed-dequeue state machine",
         "runtime_test=NOT_RUN",
         "device_boot=NOT_TESTED"]
for name, ok in checks.items():
    lines.append(("PASS=" if ok else "FAIL=") + name)
missing = [name for name, ok in checks.items() if not ok]
lines.append("result=" + ("PASS" if not missing else "FAIL"))
report = "\n".join(lines) + "\n"
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(report)
print(report, end="")
if missing:
    raise SystemExit("Delayed dequeue source audit failed: " + ", ".join(missing))
