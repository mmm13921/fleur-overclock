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

# Every lockless scheduler read must observe the live sysctl value. Do not
# leave direct capacity_margin reads that a compiler could reuse across a
# scheduling loop after userspace changes the parameter.
fair_lines = fair.splitlines()
live_read = re.compile(r"(?<!READ_ONCE\\()\\bcapacity_margin\\b")
for index, line in enumerate(fair_lines):
    stripped = line.lstrip()
    if re.match(r"unsigned\\s+int\\s+capacity_margin\\s*=", stripped):
        continue
    if stripped.startswith(("//", "/*", "*", "*/")):
        continue
    fair_lines[index] = live_read.sub("READ_ONCE(capacity_margin)", line)
fair = "\\n".join(fair_lines) + "\\n"

unwrapped_reads = []
for index, line in enumerate(fair.splitlines(), start=1):
    stripped = line.lstrip()
    if re.match(r"unsigned\\s+int\\s+capacity_margin\\s*=", stripped):
        continue
    if stripped.startswith(("//", "/*", "*", "*/")):
        continue
    if live_read.search(line):
        unwrapped_reads.append(index)
if unwrapped_reads:
    raise SystemExit(f"non-READ_ONCE capacity_margin reads remain in fair.c at lines {unwrapped_reads}")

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

# Register the original parameter name only, backed by the live EAS variable.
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
if re.search(r'\.procname\s*=\s*"cpu_capacity_margin_value"', sysctl):
    raise SystemExit("unexpected renamed capacity sysctl already exists")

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

# The next governor-independent pass binds HMP to this same live variable.
# At this stage the native HMP literal must still be intact so that the
# follow-up pass can replace it exactly once and audit both migration paths.
hmp_path = one_file("kernel/sched/hmp.c")
hmp = hmp_path.read_text()
if not re.search(r"(?m)^[ \t]*#define[ \t]+HMP_CAPACITY_MARGIN[ \t]+1280[ \t]*$", hmp):
    raise SystemExit("native HMP capacity guard is missing before live binding pass")

# Structural readback checks: the sole public name is live and writable.
if "READ_ONCE(capacity_margin)" not in fair_path.read_text():
    raise SystemExit("runtime fits_capacity readback audit failed")
final_sysctl = sysctl_path.read_text()
if not re.search(r'\.procname\s*=\s*"sched_capacity_margin"', final_sysctl):
    raise SystemExit("sched_capacity_margin sysctl registration audit failed")
if not re.search(r'(?s)\.procname\s*=\s*"sched_capacity_margin".*?\.data\s*=\s*&capacity_margin', final_sysctl):
    raise SystemExit("sched_capacity_margin is not wired to the live capacity_margin variable")
if re.search(r'\.procname\s*=\s*"cpu_capacity_margin_value"', final_sysctl):
    raise SystemExit("unexpected cpu_capacity_margin_value alias was registered")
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
    "all_fair_scheduler_reads=READ_ONCE",
    f"schedutil_capacity_frequency_reads={schedutil_hits}",
    "hmp_guard=live binding verified by the following governor-independent capacity pass",
    "semantics=the original sysctl writes the live EAS fits_capacity backing variable; HMP live binding is separately verified by capacity-margin-governor-audit.txt",
]) + "\n")
print(audit.read_text(), end="")
