# Virtual CPU Interface Coverage

| Interface | Current behavior | Status |
|---|---|---|
| `/proc/cpuinfo` | Each online physical CPU record is emitted twice; processor IDs become 0–15. | Implemented in patcher; build/runtime must be verified per revision. |
| `/proc/stat` per-CPU rows | Each physical row is emitted twice using virtual IDs. Busy time is doubled and capped at total time; idle is reduced to preserve row total. | Implemented in patcher; latest load-doubling change awaits Build #339 result. |
| `/proc/stat` aggregate row | Left unchanged; remains aggregate accounting for 8 physical CPUs. | Intentional. Do not double aggregate totals. |
| `CONFIG_NR_CPUS` | Compile-time ceiling raised to 16. | Implemented in build patcher; not CPU enumeration. |
| `/sys/devices/system/cpu/cpuN` | Real CPU device directories remain cpu0–cpu7. | Not virtualized. |
| `online`, `possible`, `present`, `active` | Real kernel masks remain physical. | Not virtualized; do not forge actual mask bits. |
| cpufreq / policy | Physical policies and frequency readers remain attached to real CPUs. | Not virtualized; CPU14/15 frequency alias is not yet provided through standard sysfs. |
| cpuset / affinity | Kernel task masks remain physical CPU masks. | Not virtualized; any future interface needs explicit virtual-to-physical translation. |
| topology / capacity | Physical topology and capacity data remain based on 8 CPUs. | Not virtualized. |
| Android apps | Apps can choose procfs, sysfs, cpuset, cpufreq or vendor interfaces. | No universal 16-core display guarantee. |

## Load presentation

For each duplicated virtual row:
`virtual_busy = min(total, 2 × physical_busy)`
`virtual_idle = total - virtual_busy`

The two virtual aliases each show the transformed physical load. A physical 40% busy value is therefore presented as approximately 80% for both aliases; values saturate at 100%. This is display/accounting manipulation only and does not mean twice the real CPU work occurred.

## Safety boundary

Do not set CPU8–CPU15 bits in `cpu_possible_mask`, `cpu_present_mask`, `cpu_online_mask` or `cpu_active_mask` as a shortcut. Those masks drive scheduler and CPU-hotplug invariants. Compile-time `CONFIG_NR_CPUS=16` does not initialize per-CPU data, register CPU devices, or bring CPUs online.

A future read-only sysfs alias layer may expose cpu8–cpu15 as synthetic kobjects, but writes must be translated safely and must never pretend those aliases are independent online CPUs. Frequency aliases must resolve to the mapped physical CPU's current policy/frequency. The alias design needs kernel-source review and device tests before implementation.
