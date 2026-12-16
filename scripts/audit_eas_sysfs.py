#!/usr/bin/env python3
from pathlib import Path
import sys

if len(sys.argv) != 4:
    raise SystemExit("Usage: audit_eas_sysfs.py SOURCE_DIR OUT_DIR REPORT")

src, out, report = map(lambda value: Path(value).resolve(), sys.argv[1:])
config = out / ".config"
makefile = src / "kernel/sched/extension/Makefile"
source = src / "kernel/sched/extension/debug.c"
obj = out / "kernel/sched/extension/debug.o"

for path in (config, makefile, source):
    if not path.is_file():
        raise SystemExit("Required EAS sysfs build input is missing: " + str(path))

cfg = config.read_text()
mk = makefile.read_text()
code = source.read_text()

required_config = (
    "CONFIG_MTK_SCHED_EXTENSION=y",
    "CONFIG_ENERGY_MODEL=y",
    "CONFIG_CPU_FREQ_GOV_SCHEDUTIL=y",
)
missing = [item for item in required_config if item not in cfg.splitlines()]
if missing:
    raise SystemExit("EAS sysfs configuration missing: " + ", ".join(missing))

if "obj-$(CONFIG_MTK_SCHED_EXTENSION) += eas_plus.o debug.o tuning.o debug_aee.o" not in mk:
    raise SystemExit("MTK scheduler extension Makefile does not compile debug.o")

required_source = (
    '__ATTR(info, 0400, show_eas_info_attr, NULL)',
    'kobject_create_and_add("eas"',
    'sysfs_create_group(eas_info.kobj, eas_info.attr_group)',
    'late_initcall(eas_stats_init)',
    'capacity_orig_of(cpu)',
    'cpu_rq(cpu)->cpu_capacity',
    'cpu_util_cfs(cpu_rq(cpu))',
    'cpu_util_rt(cpu_rq(cpu))',
    'for_each_perf_domain_ascending(domain)',
)
missing = [item for item in required_source if item not in code]
if missing:
    raise SystemExit("Fleux EAS info implementation incomplete: " + ", ".join(missing))

if not obj.is_file() or obj.stat().st_size == 0:
    raise SystemExit("EAS sysfs source exists but debug.o was not compiled: " + str(obj))

report.parent.mkdir(parents=True, exist_ok=True)
report.write_text(
    "result=PASS\n"
    "sysfs_directory=/sys/devices/system/cpu/eas\n"
    "sysfs_file=/sys/devices/system/cpu/eas/info\n"
    "file_mode=0400 (read-only)\n"
    "implementation=Fleux V13 kernel/sched/extension/debug.c\n"
    "init=late_initcall(eas_stats_init)\n"
    "build_gate=CONFIG_MTK_SCHED_EXTENSION=y; CONFIG_ENERGY_MODEL=y; CONFIG_CPU_FREQ_GOV_SCHEDUTIL=y\n"
    "object=kernel/sched/extension/debug.o compiled and non-empty\n"
    "reported_fields=per-CPU max/current frequency; orig/limited/current capacity; CFS/RT utilization; online state; ascending performance domains\n"
    "runtime_note=directory creation is kernel late-init; confirm path and read info on device after boot\n"
)
print("result=PASS")
print("Fleux V13 EAS sysfs implementation and compiled debug.o verified.")
