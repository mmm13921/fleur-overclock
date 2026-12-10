#!/usr/bin/env python3
"""Audit an EAS-only MT6781 profile without importing or modifying HMP/WALT."""
from pathlib import Path
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_eas_only_mode.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1])
audit = Path(sys.argv[2])
def read(rel):
    p = root / rel
    if not p.is_file():
        raise SystemExit(f"required EAS source missing: {rel}")
    return p.read_text()

config = read("arch/arm64/configs/fleur_defconfig")
for required in (
    "CONFIG_MACH_MT6781=y",
    "CONFIG_ENERGY_MODEL=y",
    "CONFIG_CPU_FREQ_DEFAULT_GOV_SCHEDUTIL=y",
):
    if required not in config:
        raise SystemExit("EAS-only profile prerequisite missing: " + required)

topology = read("kernel/sched/topology.c")
fair = read("kernel/sched/fair.c")
if "unsigned int sysctl_sched_energy_aware = 1;" not in topology:
    raise SystemExit("native EAS is not enabled by default")
if "find_energy_efficient_cpu(" not in fair or "sched_energy_present" not in topology:
    raise SystemExit("native EAS placement/energy-model path missing")
if "sched_cpu_mode" in topology:
    raise SystemExit("EAS-only profile must not expose HMP/Hybrid mode selector")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(
    "result=PASS\n"
    "scheduler=Fleux native EAS only\n"
    "boot_default=EAS enabled\n"
    "runtime_control=/proc/sys/kernel/sched_energy_aware (0..1)\n"
    "energy_model=CONFIG_ENERGY_MODEL\n"
    "frequency_governor=CPUFreq governor controls frequency only; EAS placement is independent\n"
    "hmp=not imported; no HMP source patch applied\n"
    "walt=not imported; PELT/util_est remain EAS utilization sources\n"
    "hybrid_fallback=disabled\n"
    "device_validation=required\n"
)
print(audit.read_text(), end="")
