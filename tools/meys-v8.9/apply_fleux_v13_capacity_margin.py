#!/usr/bin/env python3
"""Expose Fleux V13's native EAS capacity_margin as a live bounded sysctl."""
from pathlib import Path
import re
import sys


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count == 1:
        return text.replace(old, new, 1)
    if count == 0 and new in text:
        return text
    raise SystemExit(f"capacity-margin V13: expected one {label} anchor, found {count}")


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: apply_fleux_v13_capacity_margin.py SOURCE_DIR REPORT_PATH")

    root = Path(sys.argv[1]).resolve()
    report = Path(sys.argv[2]).resolve()
    fair_path = root / "kernel/sched/fair.c"
    sysctl_path = root / "kernel/sysctl.c"
    if not fair_path.is_file() or not sysctl_path.is_file():
        raise SystemExit("capacity-margin V13: fair.c or kernel/sysctl.c is missing")

    fair = fair_path.read_text()
    sysctl = sysctl_path.read_text()

    definition = re.compile(
        r"(?m)^unsigned int capacity_margin\s*=\s*1280;\s*$"
    )
    if len(definition.findall(fair)) != 1:
        raise SystemExit("capacity-margin V13: expected one Fleux stock capacity_margin=1280")

    fair_lines = fair.splitlines()
    consumers = [
        i for i, line in enumerate(fair_lines)
        if "capacity_margin" in line
        and not re.search(r"^\s*unsigned int capacity_margin\b", line)
        and not re.match(r"^\s*(/\*|\*|//)", line)
    ]
    if len(consumers) not in (6, 7):
        raise SystemExit(
            "capacity-margin V13: expected six stock or seven EEVDF-era native EAS/MTK consumer sites, "
            f"found {len(consumers)}"
        )
    for index in consumers:
        line = fair_lines[index]
        if "READ_ONCE(capacity_margin)" not in line:
            if re.search(r"(?<!READ_ONCE\()\bcapacity_margin\b", line) is None:
                raise SystemExit(f"capacity-margin V13: unexpected consumer at fair.c:{index + 1}")
            fair_lines[index] = re.sub(
                r"(?<!READ_ONCE\()\bcapacity_margin\b",
                "READ_ONCE(capacity_margin)",
                line,
            )
    fair = "\n".join(fair_lines) + "\n"
    macro_old = "#define fits_capacity(cap, max) ((cap) * 1280 < (max) * 1024)"
    macro_new = "#define fits_capacity(cap, max) ((cap) * READ_ONCE(capacity_margin) < (max) * 1024)"
    if fair.count(macro_old) == 1:
        fair = fair.replace(macro_old, macro_new, 1)
    elif fair.count(macro_new) != 1:
        raise SystemExit("capacity-margin V13: MTK fits_capacity margin anchor missing or ambiguous")

    if "sched_capacity_margin" not in sysctl:
        anchor = """static struct ctl_table kern_table[] = {
\t{
\t\t.procname\t= "sched_child_runs_first",
\t\t.data\t\t= &sysctl_sched_child_runs_first,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= proc_dointvec,
\t},"""
        entry = anchor + """
\t{
\t\t.procname\t= "sched_capacity_margin",
\t\t.data\t\t= &capacity_margin,
\t\t.maxlen\t\t= sizeof(unsigned int),
\t\t.mode\t\t= 0644,
\t\t.proc_handler\t= sched_capacity_margin_handler,
\t\t.extra1\t\t= &min_sched_capacity_margin,
\t\t.extra2\t\t= &max_sched_capacity_margin,
\t},"""
        sysctl = replace_once(sysctl, anchor, entry, "kernel sysctl table insertion")
        declaration_anchor = "static struct ctl_table kern_table[] = {"
        declarations = """extern unsigned int capacity_margin;
static unsigned int min_sched_capacity_margin;
static unsigned int max_sched_capacity_margin = 4096;

static int sched_capacity_margin_handler(struct ctl_table *table, int write,
\t\t\t\t\t void *buffer, size_t *lenp, loff_t *ppos)
{
\tunsigned int value = READ_ONCE(capacity_margin);
\tstruct ctl_table tmp = *table;
\tint ret;

\ttmp.data = &value;
\tret = proc_douintvec_minmax(&tmp, write, buffer, lenp, ppos);
\tif (!ret && write)
\t\tWRITE_ONCE(capacity_margin, value);
\treturn ret;
}

"""
        sysctl = replace_once(
            sysctl,
            declaration_anchor,
            declarations + declaration_anchor,
            "capacity-margin handler declaration",
        )
        if "#include <linux/compiler.h>" not in sysctl:
            include_anchor = "#include <linux/sysctl.h>\n"
            sysctl = replace_once(
                sysctl, include_anchor,
                include_anchor + "#include <linux/compiler.h>\n",
                "compiler header include",
            )
    else:
        if len(re.findall(r'\.procname\s*=\s*"sched_capacity_margin"', sysctl)) != 1:
            raise SystemExit("capacity-margin V13: duplicate or malformed sysctl entry")

    fair_path.write_text(fair)
    sysctl_path.write_text(sysctl)

    fair_after = fair_path.read_text()
    sysctl_after = sysctl_path.read_text()
    if len(definition.findall(fair_after)) != 1:
        raise SystemExit("capacity-margin V13: stock default changed")
    bare = [
        line for line in fair_after.splitlines()
        if "capacity_margin" in line
        and not re.search(r"^\s*unsigned int capacity_margin\b", line)
        and not re.match(r"^\s*(/\*|\*|//)", line)
        and "READ_ONCE(capacity_margin)" not in line
    ]
    if bare:
        raise SystemExit("capacity-margin V13: a runtime consumer bypasses READ_ONCE: " + "; ".join(bare))
    if len(re.findall(r'\.procname\s*=\s*"sched_capacity_margin"', sysctl_after)) != 1:
        raise SystemExit("capacity-margin V13: live sysctl entry missing or duplicated")
    for token in (
        "sched_capacity_margin_handler", "proc_douintvec_minmax",
        "WRITE_ONCE(capacity_margin, value)", "&min_sched_capacity_margin",
        "&max_sched_capacity_margin",
    ):
        if token not in sysctl_after:
            raise SystemExit("capacity-margin V13: sysctl handler missing " + token)

    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join([
        "result=PASS",
        "sysctl=/proc/sys/kernel/sched_capacity_margin",
        "backing_variable=Fleux V13 native capacity_margin",
        "boot_default=1280",
        "range=0..4096",
        "scale=1024",
        "consumer_count=" + str(len(consumers)),
        "consumer_sites=" + "; ".join(f"{i + 1}:{fair_lines[i].strip()}" for i in consumers),
        "read_semantics=READ_ONCE at all native EAS/MTK consumers including fits_capacity",
        "mtk_fits_capacity=shared live capacity_margin; no hardcoded 1280 copy",
        "write_semantics=bounded proc_douintvec_minmax plus WRITE_ONCE",
        "hmp_hybrid_vsmt=not added; stock Fleux V13 EAS topology retained",
        "sched_domain=unchanged",
    ]) + "\n")
    print(report.read_text(), end="")


if __name__ == "__main__":
    main()
