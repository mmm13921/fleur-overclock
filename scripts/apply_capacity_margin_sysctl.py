#!/usr/bin/env python3
"""Expose Fleux EAS/MTK capacity margin as a live MT6781 sysctl."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_capacity_margin_sysctl.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1])
audit = Path(sys.argv[2])

def one_file(suffix):
    found = [p for p in root.rglob(Path(suffix).name)
             if p.as_posix().endswith(suffix)]
    if len(found) != 1:
        raise SystemExit(f"expected exactly one {suffix}, found {len(found)}")
    return found[0]

fair_path = one_file("kernel/sched/fair.c")
fair = fair_path.read_text()

# Preserve the stock EAS backing variable and its 1280 default.
var_re = re.compile(
    r"(?m)^[ \t]*unsigned[ \t]+int[ \t]+capacity_margin[ \t]*=[ \t]*1280[ \t]*;[ \t]*$"
)
if len(var_re.findall(fair)) != 1:
    raise SystemExit("expected exactly one stock unsigned capacity_margin=1280")

# Make the MTK fits_capacity comparison consume the same live value.
macro_re = re.compile(
    r"(?m)^(?P<prefix>[ \t]*#define[ \t]+fits_capacity[ \t]*"
    r"\([ \t]*cap[ \t]*,[ \t]*max[ \t]*\)[ \t]*"
    r"\([ \t]*\([ \t]*cap[ \t]*\)[ \t]*\*[ \t]*)"
    r"1280(?P<suffix>[ \t]*<[ \t]*\([ \t]*max[ \t]*\)[ \t]*"
    r"\*[ \t]*1024[ \t]*\)[ \t]*)$"
)
fair, macro_count = macro_re.subn(
    lambda m: m.group("prefix") + "READ_ONCE(capacity_margin)" + m.group("suffix"),
    fair,
)
if macro_count != 1:
    raise SystemExit(f"expected one MTK fits_capacity margin literal, found {macro_count}")
fair_path.write_text(fair)

# Keep the optional schedutil capacity/frequency mapping synchronized.
schedutil_hits = 0
for path in (root / "kernel/sched").rglob("*.c"):
    if path == fair_path:
        continue
    text = path.read_text()
    pattern = re.compile(
        r"util[ \t]*=[ \t]*util[ \t]*\*[ \t]*capacity_margin[ \t]*/[ \t]*SCHED_CAPACITY_SCALE[ \t]*;"
    )
    updated, count = pattern.subn(
        "util = util * READ_ONCE(capacity_margin) / SCHED_CAPACITY_SCALE;", text
    )
    if count:
        path.write_text(updated)
        schedutil_hits += count

# Register an unsigned, bounded sysctl. 4096 avoids overflow in the 32-bit
# utilization products while leaving ample tuning headroom above stock 1280.
sysctl_path = root / "kernel/sysctl.c"
sysctl = sysctl_path.read_text()
if 'extern unsigned int capacity_margin;' not in sysctl:
    anchor = "static struct ctl_table kern_table[] = {"
    if sysctl.count(anchor) != 1:
        raise SystemExit("kern_table declaration missing or ambiguous")
    declarations = (
        "extern unsigned int capacity_margin;\n"
        "static unsigned int sched_capacity_margin_min;\n"
        "static unsigned int sched_capacity_margin_max = 4096;\n\n"
    )
    sysctl = sysctl.replace(anchor, declarations + anchor, 1)

if re.search(r'\.procname\s*=\s*"sched_capacity_margin"', sysctl):
    raise SystemExit("sched_capacity_margin sysctl already exists")

mode_match = re.search(r'\.procname\s*=\s*"sched_cpu_mode"', sysctl)
if not mode_match:
    raise SystemExit("sched_cpu_mode table entry missing; refusing to register outside MT6781 scheduler table")
entry_start = sysctl.rfind("{", 0, mode_match.start())
depth = 0
entry_end = None
for i in range(entry_start, len(sysctl)):
    if sysctl[i] == "{":
        depth += 1
    elif sysctl[i] == "}":
        depth -= 1
        if depth == 0:
            entry_end = i + 1
            break
if entry_end is None:
    raise SystemExit("could not parse sched_cpu_mode sysctl entry")
mode_entry = sysctl[entry_start:entry_end]
if "sched_cpu_mode_handler" not in mode_entry:
    raise SystemExit("matched sched_cpu_mode entry has an unexpected handler")

capacity_entry = """
\t{
\t\t.procname\t= "sched_capacity_margin",
\t\t.data\t\t= &capacity_margin,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= proc_douintvec_minmax,
\t\t.extra1\t\t= &sched_capacity_margin_min,
\t\t.extra2\t\t= &sched_capacity_margin_max,
\t},
"""
comma_pos = entry_end
while comma_pos < len(sysctl) and sysctl[comma_pos].isspace():
    comma_pos += 1
if comma_pos >= len(sysctl) or sysctl[comma_pos] != ",":
    raise SystemExit("sched_cpu_mode entry has no trailing comma")
insert_at = comma_pos + 1
sysctl = sysctl[:insert_at] + capacity_entry + sysctl[insert_at:]
sysctl_path.write_text(sysctl)

# HMP and EAS must consume the same live sysctl value. Previously HMP
# retained a compile-time 1280 constant, making the parameter ineffective
# whenever native HMP placement handled the task-fit/migration decision.
hmp_path = one_file("kernel/sched/hmp.c")
hmp = hmp_path.read_text()
macro_re = re.compile(
    r"(?m)^(?P<prefix>[ \\t]*#define[ \\t]+HMP_CAPACITY_MARGIN[ \\t]+)1280(?P<suffix>[ \\t]*)$"
)
hmp, hmp_macro_count = macro_re.subn(
    lambda m: m.group("prefix") + "READ_ONCE(capacity_margin)" + m.group("suffix"),
    hmp,
)
if hmp_macro_count != 1:
    raise SystemExit(
        "expected exactly one native HMP_CAPACITY_MARGIN=1280 definition, "
        f"found {hmp_macro_count}"
    )

# fair.c owns the shared variable. HMP reads it with READ_ONCE, so live sysctl
# updates are visible without depending on cpufreq governor callbacks.
if "extern unsigned int capacity_margin;" not in hmp:
    include_anchor = '#include "hmp.h"'
    if hmp.count(include_anchor) != 1:
        raise SystemExit("HMP include anchor missing or ambiguous; cannot declare shared capacity margin")
    hmp = hmp.replace(
        include_anchor,
        include_anchor + "\\nextern unsigned int capacity_margin;",
        1,
    )
hmp_path.write_text(hmp)

# Structural readback checks.
if "READ_ONCE(capacity_margin)" not in fair_path.read_text():
    raise SystemExit("runtime EAS fits_capacity readback audit failed")
if "HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)" not in hmp_path.read_text():
    raise SystemExit("runtime HMP capacity margin readback audit failed")
final_sysctl = sysctl_path.read_text()
if not re.search(r'\.procname\s*=\s*"sched_capacity_margin"', final_sysctl):
    raise SystemExit("sysctl registration audit failed")
if ".data\t\t= &capacity_margin" not in final_sysctl:
    raise SystemExit("sysctl backing variable audit failed")
if ".proc_handler\t= proc_douintvec_minmax" not in final_sysctl:
    raise SystemExit("sysctl unsigned handler audit failed")
if ".extra2\t\t= &sched_capacity_margin_max" not in final_sysctl:
    raise SystemExit("sysctl maximum bound audit failed")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text("\n".join([
    "result=PASS",
    "sysctl=/proc/sys/kernel/sched_capacity_margin",
    "backing_variable=capacity_margin",
    "boot_default=1280",
    "range=0..4096",
    "scale=1024",
    "stock_1280=25_percent_headroom",
    "runtime_read=READ_ONCE",
    f"schedutil_capacity_frequency_reads={schedutil_hits}",
    "hmp_guard=live;HMP_CAPACITY_MARGIN=READ_ONCE(capacity_margin)",
    "governor_independent=EAS and HMP placement paths read the same live sysctl; no cpufreq governor callback required",
    "semantics=live EAS fits_capacity and native HMP migration guard share one runtime margin",
]) + "\n")
print(audit.read_text(), end="")
