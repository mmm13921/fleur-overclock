# Virtual CPU Interface Coverage

| Interface | Intended behavior | Current evidence / limitation |
|---|---|---|
| /proc/cpuinfo | Two virtual processor labels per physical CPU. | Experimental patch; runtime mapping needs device verification. |
| /proc/stat rows | Paired rows; virtual busy accounting doubled and capped at 100%. | Reporting only; verify row IDs and counters on device. |
| /proc/stat aggregate | Preserve native aggregate accounting. | Must remain the real eight-CPU aggregate. |
| /proc/interrupts and /proc/softirqs | Duplicate physical counter columns. | Experimental; verify exact pairing. |
| CONFIG_NR_CPUS | Compile-time ceiling 16. | Does not enumerate or online extra CPUs. |
| /sys/devices/system/cpu/cpuN | Optional read-only aliases. | Never imply aliases are independent online CPUs. |
| online/possible/present/active | Keep physical masks 0–7. | Do not forge bits 8–15. |
| cpufreq | Alias frequency data to mapped physical policy. | Must map virtual 12–15 to physical BIG CPUs 6–7. |
| cpuset/affinity | Continue using physical masks. | No virtual write translation verified. |
| topology/capacity | Keep physical topology and capacity. | Native eight-CPU model. |
| Android applications | May read procfs, sysfs, cpufreq or vendor interfaces. | No universal 16-core display guarantee. |

## Virtual load formula

virtual_busy = min(total, 2 × physical_busy)
virtual_idle = total - virtual_busy

A physical busy value of 40% may be shown as approximately 80% on each alias. This is accounting manipulation for display only.

## Scheduler controls

- /proc/sys/kernel/sched_nr_cpu: default 16; accepted range 8–1024 in the experimental patch. It is not a physical CPU count and currently has no verified load-balancing effect.
- /proc/sys/kernel/sched_vcore_enable: reserved toggle; no verified scheduler effect currently.

## Safety boundary

Do not set virtual IDs in cpu_possible_mask, cpu_present_mask, cpu_online_mask or cpu_active_mask. These masks drive per-CPU initialization, scheduling and hotplug invariants. A compile-time maximum does not initialize or register independent hardware CPUs.
