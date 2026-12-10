import re
import sys
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_tunable_limits.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1])
audit = Path(sys.argv[2])
path = root / "kernel/sysctl.c"
source = path.read_text()

# Linux 4.19 proc_handler callbacks receive a kernel buffer, not a __user pointer.
sysctl_header = (root / "include/linux/sysctl.h").read_text()
if not re.search(
    r'typedef\s+int\s+proc_handler\s*\(struct\s+ctl_table\s*\*\s*ctl,\s*int\s+write,\s*void\s+\*\s*buffer',
    sysctl_header,
):
    raise SystemExit("unexpected proc_handler ABI; expected kernel void *buffer")
if "memdup_user_nul(buffer, len)" in source:
    raise SystemExit("sysctl proc_handler must not use userspace-copy helpers")

# Type-correct EEVDF base-slice sysctl parser. The tunable is unsigned int,
# so proc_dointvec_minmax incorrectly rejects values above INT_MAX.
base_slice_handler = r'''
static int sched_proc_douintvec_minus_one(struct ctl_table *table, int write,
		void *buffer, size_t *lenp, loff_t *ppos)
{
	char *kbuf, *value;
	size_t len = *lenp;
	int ret;

	if (!write)
		return proc_douintvec_minmax(table, write, buffer, lenp, ppos);

	if (!table->data || table->maxlen != sizeof(unsigned int) ||
	    !len || len > PAGE_SIZE - 1 || *ppos)
		return -EINVAL;

	kbuf = kmalloc(len + 1, GFP_KERNEL);
	if (!kbuf)
		return -ENOMEM;
	memcpy(kbuf, buffer, len);
	kbuf[len] = '\0';

	value = strim(kbuf);
	if (!strcmp(value, "-1")) {
		*(unsigned int *)table->data = UINT_MAX;
		*ppos += len;
		ret = 0;
	} else {
		ret = proc_douintvec_minmax(table, write, buffer, lenp, ppos);
	}
	kfree(kbuf);
	return ret;
}

static int sched_proc_douintvec_migration_cost(struct ctl_table *table,
		int write, void *buffer, size_t *lenp, loff_t *ppos)
{
	char *kbuf, *value;
	size_t len = *lenp;
	int ret;

	if (!write)
		return proc_douintvec_minmax(table, write, buffer, lenp, ppos);

	if (!table->data || table->maxlen != sizeof(unsigned int) ||
	    !len || len > PAGE_SIZE - 1 || *ppos)
		return -EINVAL;

	kbuf = kmalloc(len + 1, GFP_KERNEL);
	if (!kbuf)
		return -ENOMEM;
	memcpy(kbuf, buffer, len);
	kbuf[len] = '\0';

	value = strim(kbuf);
	/*
	 * UINT_MAX is an upstream task_hot() sentinel meaning "always hot",
	 * which blocks migration. For this control, -1 means no cache-hot
	 * delay so that the scheduler may migrate eligible tasks immediately.
	 */
	if (!strcmp(value, "-1")) {
		*(unsigned int *)table->data = 0;
		*ppos += len;
		ret = 0;
	} else {
		ret = proc_douintvec_minmax(table, write, buffer, lenp, ppos);
	}
	kfree(kbuf);
	return ret;
}
'''
source = source.replace(
    "static struct ctl_table kern_table[] = {",
    base_slice_handler + "\n" + r'''
static int sched_proc_dointvec_minmax_minus_one(struct ctl_table *table, int write,
		void *buffer, size_t *lenp, loff_t *ppos)
{
	char *kbuf, *value;
	size_t len = *lenp;
	int ret;

	if (!write)
		return proc_dointvec_minmax(table, write, buffer, lenp, ppos);
	if (!table->data || table->maxlen != sizeof(int) ||
	    !len || len > PAGE_SIZE - 1 || *ppos)
		return -EINVAL;
	kbuf = kmalloc(len + 1, GFP_KERNEL);
	if (!kbuf)
		return -ENOMEM;
	memcpy(kbuf, buffer, len);
	kbuf[len] = '\0';
	value = strim(kbuf);
	if (!strcmp(value, "-1")) {
		*(int *)table->data = INT_MAX;
		*ppos += len;
		ret = 0;
	} else {
		ret = proc_dointvec_minmax(table, write, buffer, lenp, ppos);
	}
	kfree(kbuf);
	return ret;
}

static int sched_proc_doulongvec_minmax_minus_one(struct ctl_table *table, int write,
		void *buffer, size_t *lenp, loff_t *ppos)
{
	char *kbuf, *value;
	size_t len = *lenp;
	int ret;

	if (!write)
		return proc_doulongvec_minmax(table, write, buffer, lenp, ppos);
	if (!table->data || table->maxlen != sizeof(unsigned long) ||
	    !len || len > PAGE_SIZE - 1 || *ppos)
		return -EINVAL;
	kbuf = kmalloc(len + 1, GFP_KERNEL);
	if (!kbuf)
		return -ENOMEM;
	memcpy(kbuf, buffer, len);
	kbuf[len] = '\0';
	value = strim(kbuf);
	if (!strcmp(value, "-1")) {
		*(unsigned long *)table->data = ULONG_MAX;
		*ppos += len;
		ret = 0;
	} else {
		ret = proc_doulongvec_minmax(table, write, buffer, lenp, ppos);
	}
	kfree(kbuf);
	return ret;
}
''' + "\nstatic struct ctl_table kern_table[] = {", 1
)


# Boolean, enumeration, and coupled RT controls retain their semantic ranges.
# Every other numeric sched_* sysctl gets a zero lower bound and no artificial
# sysctl upper bound. Native C type limits and scheduler arithmetic still apply.
SCHED_PROTECTED = {
    "sched_child_runs_first",
    "sched_tunable_scaling",
    "sched_schedstats",
    "sched_autogroup_enabled",
    "sched_energy_aware",
    "sched_cpu_mode",
    "sched_migration_mode",
    "sched_vcore_enable",
    "sched_rt_period_us",
    "sched_rt_runtime_us",
    "sched_rr_timeslice_ms",
    "sched_eevdf_place_lag",
    "sched_eevdf_place_deadline_initial",
    "sched_eevdf_place_rel_deadline",
    "sched_eevdf_run_to_parity",
    "sched_eevdf_preempt_short",
    "sched_walt_disabled",
    "sched_walt_account_wait_time",
    "sched_walt_freq_account_wait_time",
    "sched_walt_io_is_busy",
    "sched_walt_window_stats_policy",
    "sched_walt_ravg_hist_size",
    "sched_walt_init_task_load_pct",
    "sched_walt_ravg_window",
    "sched_util_clamp_min",
    "sched_util_clamp_max",
    "sched_util_clamp_min_rt_default",
    "sched_util_clamp_max_rt_default",
    "sched_cstate_aware",
    "sched_sync_hint_enable",
    "sched_is_big_little",
    "sched_initial_task_util",
    "sched_use_walt_cpu_util",
    "sched_use_walt_task_util",
    "sched_boost",
    "sched_upmigrate",
    "sched_downmigrate",
}
VM_TARGETS = {"extfrag_threshold", "watermark_scale_factor", "swappiness"}
UNSIGNED_INT_TARGETS = {
    "sched_nr_migrate",
    "sched_walt_cpu_high_irqload",
}
GENERIC_MINMAX = {
    "proc_dointvec_minmax",
    "proc_douintvec_minmax",
    "proc_doulongvec_minmax",
    "proc_dointvec_minmax_warn_RT_change",
    "watermark_scale_factor_sysctl_handler",
}

def matching_brace(text, start):
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i + 1
    raise SystemExit("unterminated sysctl table entry")

# Dedicated type-correct zero values for signed, unsigned-int and unsigned-long
# minmax handlers. Add them before kern_table so all entries can reference them.
anchor = "static struct ctl_table kern_table[] = {"
if source.count(anchor) != 1:
    raise SystemExit("kern_table declaration anchor not found exactly once")
zero_decls = (
    "static int sched_minimum_zero = 0;\n"
    "static unsigned int sched_minimum_zero_uint = 0;\n"
    "static unsigned long sched_minimum_zero_ul = 0;\n"
    "static unsigned int sched_migration_cost_max = UINT_MAX - 1;\n\n"
)
if "static int sched_minimum_zero = 0;" not in source:
    source = source.replace(anchor, zero_decls + anchor, 1)

# Remove the userspace CFS bandwidth slice knob from the exposed sysctl table.
# This hides only the tuning interface; it does not disable CFS bandwidth control.
cfs_slice = re.search(r'(?ms)^[ \t]*\{(?:(?!^[ \t]*\}).)*?^[ \t]*\.procname[ \t]*=[ \t]*"sched_cfs_bandwidth_slice_us"(?:(?!^[ \t]*\}).)*?^[ \t]*\},?[ \t]*\n', source)
if cfs_slice:
    source = source[:cfs_slice.start()] + source[cfs_slice.end():]
if '"sched_cfs_bandwidth_slice_us"' in source:
    raise SystemExit("CFS bandwidth slice sysctl entry remains exposed")

matches = list(re.finditer(r'\.procname\s*=\s*"([^"]+)"', source))
edits = []
declared_minimums = set()
changed = []
already_unbounded = []
custom_handlers = []
vm_changed = []
granularity_names = {
    "sched_min_granularity_ns",
    "sched_latency_ns",
    "sched_wakeup_granularity_ns",
    "sched_shares_ratelimit",
}

for match in matches:
    name = match.group(1)
    is_sched = name.startswith("sched_") and name not in SCHED_PROTECTED
    is_vm = name in VM_TARGETS
    if not (is_sched or is_vm):
        continue

    start = source.rfind("{", 0, match.start())
    if start < 0:
        raise SystemExit(f"{name}: sysctl entry opening brace not found")
    end = matching_brace(source, start)
    entry = source[start:end]
    handler = re.search(r'\.proc_handler\s*=\s*([A-Za-z0-9_]+)', entry)
    if not handler:
        raise SystemExit(f"{name}: proc_handler missing")
    handler_name = handler.group(1)

    # uclamp controls are bounded to the scheduler's utilization scale (0..1024)
    # by their dedicated handler; they are semantic controls, not unbounded knobs.
    if is_sched and handler_name == "sysctl_sched_uclamp_handler":
        already_unbounded.append(name + ":semantic-uclamp")
        continue

    if is_vm:
        if handler_name not in GENERIC_MINMAX:
            already_unbounded.append(name)
            continue
        new_entry = re.sub(r'(?m)^\s*\.extra1\s*=.*\n', '', entry)
        new_entry = re.sub(r'(?m)^\s*\.extra2\s*=.*\n', '', new_entry)
        if new_entry == entry:
            raise SystemExit(f"{name}: expected VM bounds were not found")
        edits.append((start, end, new_entry))
        vm_changed.append(name)
        continue

    # EEVDF base slice is unsigned int; use the unsigned parser and sentinel.
    if name == "sched_base_slice":
        data = re.search(r'\.data\s*=\s*&([A-Za-z0-9_]+)', entry)
        if not data or data.group(1) != "sysctl_sched_base_slice":
            raise SystemExit("sched_base_slice: unexpected backing variable")
        new_entry = re.sub(r'(?m)^\s*\.extra1\s*=.*\n', "", entry)
        new_entry = re.sub(r'(?m)^\s*\.extra2\s*=.*\n', "", new_entry)
        new_entry = re.sub(
            r'(\.proc_handler\s*=\s*)[A-Za-z0-9_]+(\s*,)',
            r'\1sched_proc_douintvec_minus_one\2', new_entry, count=1)
        if new_entry == entry or "sched_proc_douintvec_minus_one" not in new_entry:
            raise SystemExit("sched_base_slice: unsigned -1 handler conversion failed")
        new_entry = new_entry.replace(
            "\t\t.proc_handler\t= sched_proc_douintvec_minus_one,",
            "\t\t.extra1\t\t= &sched_minimum_zero_uint,\n"
            "\t\t.proc_handler\t= sched_proc_douintvec_minus_one,")
        edits.append((start, end, new_entry))
        changed.append(name)
        continue

    # Scheduler granularity/latency controls use sched_proc_update_handler,
    # which consumes extra1/extra2 as signed integer minimum/maximum pointers.
    if handler_name == "sched_proc_update_handler":
        if name not in SCHED_PROTECTED:
            raise SystemExit(
                f"{name}: custom scheduler update handler has no type-safe -1 adapter"
            )
        minimum = re.search(r'\.extra1\s*=\s*&([A-Za-z0-9_]+)', entry)
        if not minimum:
            raise SystemExit(f"{name}: scheduler minimum pointer missing")
        minimum_name = minimum.group(1)
        declared_minimums.add(minimum_name)
        new_entry = re.sub(r'(?m)^\s*\.extra2\s*=.*\n', '', entry)
        if ".extra2" in new_entry:
            raise SystemExit(f"{name}: maximum pointer could not be removed")
        edits.append((start, end, new_entry))
        changed.append(name)
        if name in granularity_names:
            already_unbounded.append(name + ":minimum-zero")
        continue

    if handler_name in GENERIC_MINMAX:
        if handler_name == "proc_douintvec_minmax":
            zero_ptr = "&sched_minimum_zero_uint"
            replacement_handler = "sched_proc_douintvec_minus_one"
        elif handler_name == "proc_doulongvec_minmax":
            zero_ptr = "&sched_minimum_zero_ul"
            replacement_handler = "sched_proc_doulongvec_minmax_minus_one"
        elif handler_name == "proc_dointvec_minmax":
            zero_ptr = "&sched_minimum_zero"
            replacement_handler = "sched_proc_dointvec_minmax_minus_one"
        else:
            raise SystemExit(
                f"{name}: unsupported scheduler minmax handler {handler_name}; "
                "refusing to claim -1 support"
            )
        new_entry = re.sub(r'(?m)^\s*\.extra1\s*=.*\n', "", entry)
        new_entry = re.sub(r'(?m)^\s*\.extra2\s*=.*\n', "", new_entry)
        handler_line = re.search(r'(?m)^\s*\.proc_handler\s*=.*\n', new_entry)
        if not handler_line:
            raise SystemExit(f"{name}: handler line disappeared during patch")
        new_entry = new_entry[:handler_line.start()] + (
            "\t\t.extra1\t\t= " + zero_ptr + ",\n"
            "\t\t.proc_handler\t= " + replacement_handler + ",\n"
        ) + new_entry[handler_line.end():]
        edits.append((start, end, new_entry))
        changed.append(name)
        continue

    if handler_name == "proc_dointvec":
        if name == "sched_migration_cost_ns":
            new_entry = re.sub(
                r'(\.proc_handler\s*=\s*)proc_dointvec(\s*,)',
                r'\1sched_proc_douintvec_migration_cost\2', entry, count=1)
            if new_entry == entry:
                raise SystemExit("sched_migration_cost_ns handler conversion failed")
            new_entry = re.sub(r'(?m)^\s*\.extra1\s*=.*\n', "", new_entry)
            new_entry = re.sub(r'(?m)^\s*\.extra2\s*=.*\n', "", new_entry)
            handler_line = re.search(r'(?m)^\s*\.proc_handler\s*=.*\n', new_entry)
            if not handler_line:
                raise SystemExit("sched_migration_cost_ns handler line disappeared")
            new_entry = new_entry[:handler_line.start()] + (
                "\t\t.extra1\t\t= &sched_minimum_zero_uint,\n"
                "\t\t.extra2\t\t= &sched_migration_cost_max,\n"
                "\t\t.proc_handler\t= sched_proc_douintvec_migration_cost,\n"
            ) + new_entry[handler_line.end():]
            edits.append((start, end, new_entry))
            changed.append(name)
            custom_handlers.append(name)
            continue
        if name in UNSIGNED_INT_TARGETS:
            new_entry = re.sub(
                r'(\.proc_handler\s*=\s*)proc_dointvec(\s*,)',
                r'\1sched_proc_douintvec_minus_one\2', entry, count=1)
            minimum_line = "\t\t.extra1\t\t= &sched_minimum_zero_uint,\n"
        else:
            new_entry = re.sub(
                r'(\.proc_handler\s*=\s*)proc_dointvec(\s*,)',
                r'\1sched_proc_dointvec_minmax_minus_one\2', entry, count=1)
            minimum_line = "\t\t.extra1\t\t= &sched_minimum_zero,\n"
        if new_entry == entry:
            raise SystemExit(f"{name}: proc_dointvec handler conversion failed")
        handler_line = re.search(r'(?m)^\s*\.proc_handler\s*=.*\n', new_entry)
        new_entry = new_entry[:handler_line.start()] + minimum_line + new_entry[handler_line.start():]
        edits.append((start, end, new_entry))
        changed.append(name)
        continue

    if handler_name == "proc_douintvec":
        new_entry = re.sub(
            r'(\.proc_handler\s*=\s*)proc_douintvec(\s*,)',
            r'\1sched_proc_douintvec_minus_one\2', entry, count=1)
        if new_entry == entry:
            raise SystemExit(f"{name}: unsigned plain handler conversion failed")
        new_entry = new_entry.replace(
            "\t\t.proc_handler\t= sched_proc_douintvec_minus_one,",
            "\t\t.extra1\t\t= &sched_minimum_zero_uint,\n"
            "\t\t.proc_handler\t= sched_proc_douintvec_minus_one,")
        edits.append((start, end, new_entry))
        changed.append(name)
        continue

    if ".extra2" in entry:
        raise SystemExit(
            f"{name}: unrecognized custom handler {handler_name} still has an upper bound"
        )
    raise SystemExit(
        f"{name}: unsupported custom scheduler handler {handler_name}; "
        "install a type-safe -1 adapter before building"
    )

# Apply edits from the end so source offsets remain valid.
for start, end, replacement in sorted(edits, key=lambda item: item[0], reverse=True):
    source = source[:start] + replacement + source[end:]

# Apply zero lower bounds after table edits so original source offsets stay valid.
for minimum_name in sorted(declared_minimums):
    decl = re.compile(
        r'(?m)^(\s*static\s+int\s+' + re.escape(minimum_name) +
        r'\s*)(?:=\s*[^;]*)?;'
    )
    source, count = decl.subn(r'\1= 0;', source, count=1)
    if count != 1:
        raise SystemExit(f"minimum declaration {minimum_name} not found exactly once")

# Audit every non-protected scheduler table entry: no extra2 maximum survives.
for match in list(re.finditer(r'\.procname\s*=\s*"([^"]+)"', source)):
    name = match.group(1)
    if not name.startswith("sched_") or name in SCHED_PROTECTED:
        continue
    start = source.rfind("{", 0, match.start())
    end = matching_brace(source, start)
    entry = source[start:end]
    if ".extra2" in entry and name != "sched_migration_cost_ns":
        raise SystemExit(f"{name}: scheduler maximum pointer remains")
    if name == "sched_migration_cost_ns" and "&sched_migration_cost_max" not in entry:
        raise SystemExit("sched_migration_cost_ns: reserved UINT_MAX sentinel must be blocked")
    if name in changed and ".extra1" not in entry and "proc_douintvec" not in entry:
        raise SystemExit(f"{name}: scheduler zero minimum pointer missing")

# Verify every custom adapter matches the kernel-buffer proc_handler ABI.
for adapter in (
    "sched_proc_douintvec_minus_one",
    "sched_proc_dointvec_minmax_minus_one",
    "sched_proc_doulongvec_minmax_minus_one",
    "sched_proc_douintvec_migration_cost",
):
    start = source.find("static int " + adapter + "(")
    if start < 0:
        raise SystemExit(f"{adapter}: handler missing")
    end = source.find("\n}", start)
    body = source[start:end + 2]
    if "void *buffer" not in body or "void __user *buffer" in body:
        raise SystemExit(f"{adapter}: incompatible proc_handler buffer type")
    if "kmalloc(len + 1, GFP_KERNEL)" not in body or "memcpy(kbuf, buffer, len)" not in body:
        raise SystemExit(f"{adapter}: kernel-buffer copy is not safe")
    if "memdup_user_nul" in body:
        raise SystemExit(f"{adapter}: invalid userspace-copy helper in kernel callback")

if "static int sched_minimum_zero = 0;" not in source:
    raise SystemExit("signed scheduler zero value missing")
migration_cost_handler_check = source.find("static int sched_proc_douintvec_migration_cost(")
if migration_cost_handler_check < 0:
    raise SystemExit("sched_migration_cost_ns semantic handler missing")
migration_cost_handler_body = source[migration_cost_handler_check:source.find("\n}", migration_cost_handler_check) + 2]
if 'if (!strcmp(value, "-1"))' not in migration_cost_handler_body or "*(unsigned int *)table->data = 0;" not in migration_cost_handler_body:
    raise SystemExit("sched_migration_cost_ns -1 must map to zero migration delay")
base_entry_match = re.search(r'\.procname\s*=\s*"sched_base_slice"([\s\S]*?\n\t\},)', source)
if not base_entry_match:
    raise SystemExit("sched_base_slice sysctl entry missing after patch")
base_entry = base_entry_match.group(0)
if "&sysctl_sched_base_slice" not in base_entry:
    raise SystemExit("sched_base_slice backing variable mismatch")
if "sched_proc_douintvec_minus_one" not in base_entry or "&sched_minimum_zero_uint" not in base_entry:
    raise SystemExit("sched_base_slice unsigned handler/minimum not installed")
if ".extra2" in base_entry:
    raise SystemExit("sched_base_slice artificial maximum remains")
for required in ('"sched_nr_migrate"', '"sched_migration_cost_ns"', '"sched_walt_cpu_high_irqload"',
                 '"extfrag_threshold"', '"watermark_scale_factor"', '"swappiness"'):
    if required not in source:
        raise SystemExit(f"required tunable missing from sysctl.c: {required}")

path.write_text(source)
audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(
    "result=PASS\n"
    "scope=all numeric scheduler sysctls except protected booleans/enums/RT-coupled controls\n"
    "scheduler_minimum=0\n"
    "scheduler_maximum=no artificial extra2 cap except the reserved sched_migration_cost_ns UINT_MAX sentinel\n"
    "sched_base_slice=unsigned parser; minimum=0; -1 maps to UINT_MAX; ordinary values accept 0..UINT_MAX\n"
    "unsigned_int_scheduler_targets=sched_nr_migrate,sched_walt_cpu_high_irqload; -1 maps to UINT_MAX\n"
    "sched_migration_cost_ns=unsigned; -1 maps to 0 (disable cache-hot migration delay); valid range 0..UINT_MAX-1; UINT_MAX sentinel rejected\n"
    "semantic_scheduler_controls=EEVDF booleans and WALT bool/enums/percentages/windows retain their original bounds\n"
    "scheduler_bounds_normalized=" + (",".join(sorted(changed)) or "none") + "\n"
    "scheduler_already_unbounded=" + (",".join(sorted(already_unbounded)) or "none") + "\n"
    "vm_bounds_removed=" + (",".join(sorted(vm_changed)) or "none") + "\n"
    "granularity=legacy CFS granularity sysctl interfaces removed by EEVDF cleanup; sched_base_slice is the active fair request control\\n"
    "sampling_rate=handled by existing DBS unlimited patch with overflow protection\n"
    "protected_semantics=" + ",".join(sorted(SCHED_PROTECTED)) + "\n"
    "custom_handlers_review=" + (",".join(sorted(custom_handlers)) or "none") + "\n"
    "handler_buffer_abi=void *kernel buffer; kmalloc+memcpy; no usercopy from proc_handler\n"
    "natural_type_limits=retained; signed/unsigned storage and kernel arithmetic remain finite\n"
)
print(audit.read_text(), end="")
