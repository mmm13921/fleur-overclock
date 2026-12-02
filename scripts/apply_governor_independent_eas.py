#!/usr/bin/env python3
"""Keep EAS/HMP placement independent from the selected CPUFreq governor."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: apply_governor_independent_eas.py SOURCE_DIR AUDIT_FILE")

root = Path(sys.argv[1]).resolve()
audit = Path(sys.argv[2])

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)

def function_region(source, pattern, label):
    match = re.search(pattern, source, re.M)
    if not match:
        raise SystemExit(f"{label}: function not found")
    brace = source.find("{", match.end())
    if brace < 0:
        raise SystemExit(f"{label}: opening brace not found")
    depth = 0
    for pos in range(brace, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                return match.start(), pos + 1
    raise SystemExit(f"{label}: closing brace not found")

# 1. EAS must not be disabled merely because CPUFreq is using ondemand,
# conservative, WALT, or another governor instead of schedutil.
topology_path = root / "kernel/sched/topology.c"
topology = topology_path.read_text()
topology = replace_once(
    topology,
    "extern struct cpufreq_governor schedutil_gov;\n",
    "",
    "remove schedutil runtime dependency declaration",
)
start, end = function_region(
    topology, r"static\s+bool\s+build_perf_domains\s*\(", "build_perf_domains"
)
region = topology[start:end]
region = replace_once(
    region,
    "\tstruct cpufreq_policy *policy;\n\tstruct cpufreq_governor *gov;\n",
    "",
    "remove governor lookup locals",
)
governor_gate = """\t\t/* Do not attempt EAS if schedutil is not being used. */
\t\tpolicy = cpufreq_cpu_get(i);
\t\tif (!policy)
\t\t\tgoto free;
\t\tgov = policy->governor;
\t\tcpufreq_cpu_put(policy);
\t\tif (gov != &schedutil_gov) {
\t\t\tif (rd->pd)
\t\t\t\tpr_warn("rd %*pbl: Disabling EAS, schedutil is mandatory\\n",
\t\t\t\t\t\tcpumask_pr_args(cpu_map));
\t\t\tgoto free;
\t\t}

"""
region = replace_once(
    region,
    governor_gate,
    "\t\t/* Scheduler placement is governor-independent; CPUFreq controls frequency only. */\n\n",
    "remove EAS schedutil-only gate",
)
if any(token in region for token in (
    "schedutil_gov", "cpufreq_cpu_get", "policy->governor",
    "schedutil is mandatory",
)):
    raise SystemExit("build_perf_domains still has a CPUFreq governor dependency")
if "tmp = pd_init(i);" not in region or "EM_MAX_COMPLEXITY" not in topology:
    raise SystemExit("EAS Energy Model construction/complexity checks were unexpectedly changed")
topology = topology[:start] + region + topology[end:]
topology_path.write_text(topology)

# 2. A governor switch must not rebuild sched_domains and reset/recreate
# root-domain state. EAS is no longer conditional on the governor.
cpufreq_path = root / "drivers/cpufreq/cpufreq.c"
cpufreq = cpufreq_path.read_text()
cpufreq = replace_once(
    cpufreq,
    "\t\t\tsched_cpufreq_governor_change(policy, old_gov);\n",
    "",
    "remove scheduler callback from cpufreq governor switch",
)
cpufreq_path.write_text(cpufreq)

header_path = root / "include/linux/cpufreq.h"
header = header_path.read_text()
header_block = """#if defined(CONFIG_ENERGY_MODEL) && defined(CONFIG_CPU_FREQ_GOV_SCHEDUTIL)
void sched_cpufreq_governor_change(struct cpufreq_policy *policy,
\t\t\tstruct cpufreq_governor *old_gov);
#else
static inline void sched_cpufreq_governor_change(struct cpufreq_policy *policy,
\t\t\tstruct cpufreq_governor *old_gov) { }
#endif

"""
header = replace_once(
    header, header_block, "", "remove scheduler governor-change declaration"
)
header_path.write_text(header)

# This callback only existed to rebuild EAS domains when entering/leaving
# schedutil. With the governor gate removed it is both unnecessary and a
# source of migration-state resets during governor transitions.
sugov_path = root / "kernel/sched/cpufreq_schedutil.c"
sugov = sugov_path.read_text()
tail_pattern = re.compile(
    r"\n#ifdef CONFIG_ENERGY_MODEL\nextern bool sched_energy_update;"
    r"[\s\S]*?\n#endif\s*$"
)
sugov, removed = tail_pattern.subn("\n", sugov, count=1)
if removed != 1:
    raise SystemExit(
        "schedutil EAS governor-change callback tail missing/duplicated; refusing partial isolation"
    )
sugov = sugov.rstrip() + "\n"
if "sched_cpufreq_governor_change" in sugov or "rebuild_sd_work" in sugov:
    raise SystemExit("scheduler-domain rebuild callback remains in schedutil")
sugov_path.write_text(sugov)

# 3. Static post-patch assertions.
start, end = function_region(
    topology, r"static\s+bool\s+build_perf_domains\s*\(", "post-patch build_perf_domains"
)
region = topology[start:end]
if any(token in region for token in (
    "schedutil_gov", "cpufreq_cpu_get", "policy->governor"
)):
    raise SystemExit("post-patch EAS governor-independence assertion failed")
if "sched_cpufreq_governor_change" in cpufreq + header + sugov:
    raise SystemExit("post-patch governor-switch callback reference remains")
if "tmp = pd_init(i);" not in region:
    raise SystemExit("post-patch EAS Energy Model construction is missing")
if "if (!sysctl_sched_energy_aware)" not in region:
    raise SystemExit("user EAS enable/disable control was unexpectedly removed")

audit.parent.mkdir(parents=True, exist_ok=True)
audit.write_text(
    "result=PASS\n"
    "governor_runtime_gate=removed from EAS build_perf_domains\n"
    "governor_switch_sched_domain_rebuild=removed\n"
    "EAS_enable_conditions=Energy Model, asymmetric capacity, complexity, sched_energy_aware\n"
    "HMP_placement=retained; WALT task demand and static MT6781 topology unchanged\n"
    "CPUFreq_role=selected governor controls frequency only\n"
    "thermal_limits=unchanged; CPUFreq policy and thermal cooling paths retained\n"
    "frequency_mapping=unchanged by this patch\n"
    "energy_prediction_note=EAS placement remains active across governors; non-schedutil frequency response may differ from the utilization-based Energy Model estimate\n"
    "hardware_validation=requires on-device governor-switch test\n"
)
print(audit.read_text(), end="")
