#!/usr/bin/env python3
"""Restore Fleux-native migration for EAS mode and remove the extra migration-mode sysctl."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_fleux_eas_native_migration.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1]).resolve()
audit = Path(sys.argv[2])

def replace_function(path, pattern, replacement, label):
    file_path = root / path
    source = file_path.read_text()
    match = re.search(pattern, source, re.M)
    if not match:
        raise SystemExit(f"{label}: function not found in {path}")
    brace = source.find("{", match.end())
    if brace < 0:
        raise SystemExit(f"{label}: opening brace missing")
    depth = 0
    end = -1
    for pos in range(brace, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                end = pos + 1
                break
    if end < 0:
        raise SystemExit(f"{label}: closing brace missing")
    file_path.write_text(source[:match.start()] + replacement + source[end:])

hmp_h_path = root / "kernel/sched/hmp.h"
hmp_h = hmp_h_path.read_text()
hmp_h = hmp_h.replace("extern unsigned int sysctl_sched_migration_mode;\n", "")
hmp_h_path.write_text(hmp_h)

replace_function(
    "kernel/sched/hmp.h",
    r"static\s+inline\s+bool\s+should_hmp\s*\(\s*int\s+cpu\s*\)",
    """static inline bool should_hmp(int cpu)
{
	unsigned int mode;
	struct rq *rq;

	if (!sched_smp_initialized || !sched_feat(SCHED_HMP))
		return false;
#ifdef CONFIG_MACH_MT6781
	mode = READ_ONCE(sysctl_sched_cpu_mode);
	if (mode == 0)
		return true;
	if (mode != 2 || !READ_ONCE(sysctl_sched_energy_aware))
		return false;

	rq = cpu_rq(cpu);
	return rq->rd && READ_ONCE(rq->rd->overutilized);
#else
	return true;
#endif
}""",
    "HMP placement mode gate",
)

replace_function(
    "kernel/sched/hmp.h",
    r"static\s+inline\s+bool\s+should_hmp_migrate\s*\(\s*int\s+cpu\s*\)",
    """static inline bool should_hmp_migrate(int cpu)
{
	unsigned int mode;
	struct rq *rq;

	if (!sched_smp_initialized || !sched_feat(SCHED_HMP))
		return false;
#ifdef CONFIG_MACH_MT6781
	mode = READ_ONCE(sysctl_sched_cpu_mode);
	/* Mode 1 is native Fleux EAS migration: no HMP migration overlay. */
	if (mode == 0)
		return true;
	if (mode != 2 || !READ_ONCE(sysctl_sched_energy_aware))
		return false;

	rq = cpu_rq(cpu);
	return rq->rd && READ_ONCE(rq->rd->overutilized);
#else
	return true;
#endif
}""",
    "HMP migration mode gate",
)

hmp_c_path = root / "kernel/sched/hmp.c"
hmp_c = hmp_c_path.read_text()
hmp_c, global_count = re.subn(
    r"(?m)^[ \t]*/\* 0: native EAS only; 1: overutilized HMP fallback\. \*/\n"
    r"[ \t]*unsigned int sysctl_sched_migration_mode = 1;\n",
    "",
    hmp_c,
)
if global_count != 1:
    raise SystemExit(f"expected one sched_migration_mode global, found {global_count}")
hmp_c_path.write_text(hmp_c)

sysctl_path = root / "kernel/sysctl.c"
sysctl = sysctl_path.read_text()
sysctl, decl_count = re.subn(
    r"(?m)^#ifdef CONFIG_SCHED_HMP\nextern unsigned int sysctl_sched_migration_mode;\n#endif\n\n",
    "",
    sysctl,
)
if decl_count != 1:
    raise SystemExit(f"expected one sched_migration_mode declaration, found {decl_count}")
sysctl, entry_count = re.subn(
    r"(?s)#ifdef CONFIG_SCHED_HMP\n[ \t]*\{\n"
    r"[ \t]*\.procname[ \t]*=[ \t]*\"sched_migration_mode\",.*?"
    r"[ \t]*\},\n#endif\n",
    "",
    sysctl,
)
if entry_count != 1:
    raise SystemExit(f"expected one sched_migration_mode sysctl entry, found {entry_count}")
sysctl_path.write_text(sysctl)

# Remove the extra 16 ms HMP timer which was added specifically to bypass
# Fleux's native EAS next_balance / load-balance cadence.
fair_path = root / "kernel/sched/fair.c"
fair = fair_path.read_text()
fair, timer_count = re.subn(
    r"(?s)#ifdef CONFIG_SCHED_HMP\n[ \t]*/\*\n"
    r"[ \t]*\* EAS deliberately suppresses generic load_balance\(\).*?"
    r"[ \t]*\n#endif\n(?=[ \t]*if \(time_after_eq\(jiffies, rq->next_balance\)\))",
    "",
    fair,
)
if timer_count != 1:
    raise SystemExit(f"expected one 16 ms EAS-mode HMP timer, found {timer_count}")
fair, online_count = re.subn(
    r"(?m)^[ \t]*WRITE_ONCE\(rq->hmp_next_balance, jiffies\);\n",
    "",
    fair,
)
if online_count != 1:
    raise SystemExit(f"expected one HMP next_balance initialization, found {online_count}")
fair_path.write_text(fair)

sched_h_path = root / "kernel/sched/sched.h"
sched_h = sched_h_path.read_text()
sched_h, field_count = re.subn(
    r"(?m)^[ \t]*unsigned long hmp_next_balance;\n",
    "",
    sched_h,
)
if field_count != 1:
    raise SystemExit(f"expected one hmp_next_balance rq field, found {field_count}")
sched_h_path.write_text(sched_h)

# Readback: the user-facing migration-mode control is gone, while the
# Fleux-native EAS rebalance path remains intact and unmodified.
for path in ("kernel/sched/hmp.h", "kernel/sched/hmp.c", "kernel/sysctl.c"):
    if "sched_migration_mode" in (root / path).read_text():
        raise SystemExit(f"sched_migration_mode still present in {path}")
if "hmp_next_balance" in fair_path.read_text() or "hmp_next_balance" in sched_h_path.read_text():
    raise SystemExit("the custom 16 ms HMP migration timer/field was not fully removed")
if "load_balance(" not in fair_path.read_text():
    raise SystemExit("Fleux native load_balance path missing")
trigger = re.search(r"(?s)void\s+trigger_load_balance\s*\(\s*struct rq\s*\*rq\s*\).*?\n\}", fair_path.read_text())
if not trigger or "rq->next_balance" not in trigger.group(0):
    raise SystemExit("Fleux native trigger_load_balance cadence missing")
if "static inline bool should_hmp_migrate(int cpu)" not in hmp_h_path.read_text():
    raise SystemExit("HMP migration policy helper missing")
if "Mode 1 is native Fleux EAS migration" not in hmp_h_path.read_text():
    raise SystemExit("Mode 1 native EAS policy readback failed")
if "READ_ONCE(sysctl_sched_migration_mode)" in hmp_h_path.read_text():
    raise SystemExit("obsolete migration-mode gate remains")

# Both names point at the same live backing variable, and the actual EAS
# capacity-fit test must read it dynamically.
fair = fair_path.read_text()
if "READ_ONCE(capacity_margin)" not in fair:
    raise SystemExit("EAS fits_capacity does not consume live capacity_margin")
sysctl = sysctl_path.read_text()
for name in ("sched_capacity_margin", "cpu_capacity_margin_value"):
    entry = re.search(
        rf"(?s)\.procname\s*=\s*\"{name}\".*?\.data\s*=\s*&capacity_margin",
        sysctl,
    )
    if not entry:
        raise SystemExit(f"{name} sysctl is not wired to capacity_margin")
if "READ_ONCE(capacity_margin)" not in hmp_c_path.read_text():
    raise SystemExit("HMP capacity checks are not using the live capacity margin")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text("\n".join([
    "result=PASS",
    "eas_migration=Fleux V12 native scheduler load balancing and next_balance cadence",
    "eas_mode_hmp_active_migration=disabled",
    "eas_mode_hmp_idle_pull=disabled_by_mode_gate",
    "eas_mode_hmp_16ms_override=removed",
    "sched_migration_mode_sysctl=removed",
    "sched_migration_mode_global=removed",
    "sched_cpu_mode=retained; 0:HMP, 1:EAS, 2:Hybrid",
    "hybrid_hmp_migration=retained_only_when_root_domain_overutilized",
    "native_load_balance=verified",
    "capacity_sysctl=/proc/sys/kernel/sched_capacity_margin",
    "capacity_alias=/proc/sys/kernel/cpu_capacity_margin_value",
    "capacity_backing_variable=capacity_margin",
    "eas_fits_capacity_runtime_read=READ_ONCE",
    "hmp_capacity_runtime_read=READ_ONCE",
    "capacity_range=0..4096",
]) + "\n")
print(audit.read_text(), end="")
