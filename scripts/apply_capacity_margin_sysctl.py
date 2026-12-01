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

# Capacity margin is scheduler policy only. The build applies the separate
# schedutil decoupling patch before this script. Verify the actual frequency
# mapping expressions, not incidental comments or unrelated header references.
cpufreq_header = root / "include/linux/sched/cpufreq.h"
if cpufreq_header.exists() and re.search(
    r"util[ \\t]*=[ \\t]*util[ \\t]*\\*[ \\t]*capacity_margin[ \\t]*/[ \\t]*SCHED_CAPACITY_SCALE[ \\t]*;",
    cpufreq_header.read_text(),
):
    raise SystemExit("nonlinear CPUFreq mapping still scales utilization by capacity_margin")

eas_plus_path = root / "kernel/sched/extension/eas_plus.h"
if eas_plus_path.exists():
    eas_plus = eas_plus_path.read_text()
    mapper = re.search(r"static inline unsigned long map_util_freq_with_margin\\s*\\(", eas_plus)
    if not mapper:
        raise SystemExit("schedutil linear frequency mapper missing")
    mapper_brace = eas_plus.find("{", mapper.end())
    if mapper_brace < 0:
        raise SystemExit("schedutil linear frequency mapper opening brace missing")
    depth = 0
    mapper_end = -1
    for index in range(mapper_brace, len(eas_plus)):
        if eas_plus[index] == "{":
            depth += 1
        elif eas_plus[index] == "}":
            depth -= 1
            if depth == 0:
                mapper_end = index + 1
                break
    if mapper_end < 0:
        raise SystemExit("schedutil linear frequency mapper closing brace missing")
    mapper_body = eas_plus[mapper_brace:mapper_end]
    if "capacity_margin" in mapper_body or "(freq + (freq >> 2)) * util / cap" not in mapper_body:
        raise SystemExit("schedutil linear frequency mapping is not independent of capacity_margin")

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

# Couple the native HMP migration guard to the same live sysctl value.
hmp_path = one_file("kernel/sched/hmp.c")
hmp = hmp_path.read_text()
hmp_macro_re = re.compile(
    r"(?m)^[ \t]*#define[ \t]+HMP_CAPACITY_MARGIN[ \t]+1280[ \t]*$"
)
if len(hmp_macro_re.findall(hmp)) != 1:
    raise SystemExit("expected exactly one stock HMP_CAPACITY_MARGIN=1280 definition after stock-margin restore")
if "extern unsigned int capacity_margin;" not in hmp:
    include_anchor = "#include <linux/list_sort.h>\n"
    if hmp.count(include_anchor) != 1:
        raise SystemExit("HMP include anchor missing or ambiguous; cannot declare live capacity margin")
    hmp = hmp.replace(
        include_anchor,
        include_anchor + "#include <linux/compiler.h>\n\nextern unsigned int capacity_margin;\n",
        1,
    )
hmp, hmp_count = hmp_macro_re.subn(
    "#define HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)", hmp
)
if hmp_count != 1:
    raise SystemExit("failed to connect HMP migration guard to live capacity_margin")
hmp_path.write_text(hmp)

# Structural readback checks.
if "READ_ONCE(capacity_margin)" not in fair_path.read_text():
    raise SystemExit("runtime fits_capacity readback audit failed")
if "#define HMP_CAPACITY_MARGIN READ_ONCE(capacity_margin)" not in hmp_path.read_text():
    raise SystemExit("runtime HMP migration guard readback audit failed")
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
    "hmp_runtime_read=READ_ONCE(capacity_margin)",
    "hmp_guard=live;HMP_CAPACITY_MARGIN=READ_ONCE(capacity_margin)",
    "semantics=live EAS, MTK fits_capacity and native HMP migration guard share one runtime margin",
    "governor_independence=capacity_margin absent from schedutil frequency mapping",
]) + "\n")
print(audit.read_text(), end="")
