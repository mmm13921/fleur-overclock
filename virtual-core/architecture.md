# Virtual CPU Architecture

## Physical topology

MT6781 on Redmi Note 11S 4G has eight physical CPUs: CPU0–CPU5 are LITTLE Cortex-A55 and CPU6–CPU7 are BIG Cortex-A76.

## Virtual alias mapping

Every physical CPU is represented by two display/accounting IDs:

- virtual IDs 0–11 map in pairs to physical LITTLE CPUs 0–5.
- virtual IDs 12–15 map in pairs to physical BIG CPUs 6–7.
- Formula: `physical_cpu = floor(virtual_cpu / 2)` for the fixed 0–15 mapping.
- Reverse mapping: `virtual_cpu = 2 * physical_cpu + replica`, where replica is 0 or 1.

These aliases share the same underlying physical execution resource. They are not SMT siblings and cannot run two independent instructions streams on one physical core.

## Scheduler lanes

The scheduler experiment divides its configured lane budget proportionally between the discovered capacity clusters. On the full 2+6 topology, a budget of 16 produces 4 BIG and 12 LITTLE lanes. It still selects one of the eight physical CPUs. Affinity, online state, isolation, capacity fit and fallback to the existing scheduler path must remain authoritative.

Controls:
- `/proc/sys/kernel/sched_nr_cpu`: configured virtual lane count; default 16; implementation clamps the effective value to the physical CPU count minimum and 256 maximum.
- `/proc/sys/kernel/meys_vcore_enable`: opt-in scheduler placement switch; default 0.

The lane model is disabled until explicitly enabled. Changing the lane count does not create CPU devices or increase throughput.
