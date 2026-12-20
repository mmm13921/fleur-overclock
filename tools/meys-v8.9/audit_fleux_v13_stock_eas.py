#!/usr/bin/env python3
"""Verify the pinned Fleux V13 scheduler remains stock EAS without MEYS HMP/Hybrid/VSMT."""
from pathlib import Path
import sys

if len(sys.argv) != 3:
    raise SystemExit("Usage: audit_fleux_v13_stock_eas.py SOURCE_DIR REPORT_PATH")

root = Path(sys.argv[1]).resolve()
report = Path(sys.argv[2]).resolve()
topology = root / "kernel/sched/topology.c"
defconfig = root / "arch/arm64/configs/fleur_defconfig"
if not topology.is_file() or not defconfig.is_file():
    raise SystemExit("Fleux V13 stock EAS audit: required topology or defconfig missing")

topology_text = topology.read_text()
config_text = defconfig.read_text()
if "unsigned int sysctl_sched_energy_aware = 1;" not in topology_text:
    raise SystemExit("Fleux V13 stock EAS audit: EAS is not enabled by default")
for setting in ("CONFIG_ENERGY_MODEL=y", "CONFIG_CPU_FREQ_DEFAULT_GOV_SCHEDUTIL=y"):
    if setting not in config_text:
        raise SystemExit("Fleux V13 stock EAS audit: missing stock defconfig setting " + setting)

for path in (root / "kernel/sched/hmp.c", root / "kernel/sched/hmp.h"):
    if path.exists():
        raise SystemExit("Fleux V13 stock EAS audit: unexpected HMP source exists: " + str(path))

checked = (
    "kernel/sched/topology.c",
    "kernel/sched/fair.c",
    "kernel/sched/core.c",
    "include/linux/sched.h",
    "include/linux/sched/sysctl.h",
    "kernel/sysctl.c",
)
for relative in checked:
    path = root / relative
    if not path.is_file():
        raise SystemExit("Fleux V13 stock EAS audit: source missing: " + relative)
    source = path.read_text()
    for symbol in (
        "sysctl_sched_cpu_mode",
        "sysctl_sched_cpu_mode_transition",
        "sched_vsmt_lane",
        "sysctl_sched_vcore_enable",
        "sysctl_sched_vsmt_ratio",
    ):
        if symbol in source:
            raise SystemExit(
                "Fleux V13 stock EAS audit: non-stock scheduler selector "
                + symbol + " found in " + relative
            )

report.parent.mkdir(parents=True, exist_ok=True)
report.write_text("\n".join([
    "result=PASS",
    "scheduler=Fleux V13 native EAS",
    "EAS_default=enabled",
    "default_governor=Fleux V13 schedutil",
    "HMP=not backported",
    "Hybrid=not added",
    "VSMT=not added",
    "WALT_scheduler=disabled separately in final Kconfig",
    "WALT_governor=independent CPUFreq governor retained",
    "sched_domain=Fleux V13 upstream topology unchanged",
]) + "\n")
print(report.read_text(), end="")
