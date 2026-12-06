# Virtual CPU Architecture

## Physical topology

Redmi Note 11S 4G / MT6781 exposes eight physical CPUs: CPU0–CPU5 are six LITTLE Cortex-A55 cores; CPU6–CPU7 are two BIG Cortex-A76 cores.

## Requested virtual presentation

| Virtual IDs | Physical CPU | Cluster |
|---|---:|---|
| 0–1 | 0 | LITTLE |
| 2–3 | 1 | LITTLE |
| 4–5 | 2 | LITTLE |
| 6–7 | 3 | LITTLE |
| 8–9 | 4 | LITTLE |
| 10–11 | 5 | LITTLE |
| 12–13 | 6 | BIG |
| 14–15 | 7 | BIG |

Formula: physical_cpu = floor(virtual_cpu / 2); reverse mapping: virtual_cpu = 2 * physical_cpu + replica, where replica is 0 or 1.

These are presentation aliases only, not SMT threads or independent execution resources.

## Scheduler boundary

The real Linux scheduler must continue to schedule on physical CPUs 0–7. Native sched_domain, EAS/HMP capacity, affinity, cpuset, hotplug and cpufreq policy must not include fake CPUs 8–15.

The experimental sched_nr_cpu sysctl defaults to 16 and is bounded to 8–1024. The attempted fair.c hook did not match the pinned Fleux V12 source and was removed rather than guessing a migration loop. Therefore this sysctl is not currently a verified load-balancing control.

sched_vcore_enable is reserved pending a source-verified scheduler implementation. Do not describe it as an active scheduling switch.

## Limitation

Procfs may expose 16 processor labels while sysfs, affinity and vendor interfaces still expose eight physical CPUs. Android monitoring apps choose different data sources; universal 16-core presentation is not guaranteed.
