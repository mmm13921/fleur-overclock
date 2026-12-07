# VSMT Interfaces

## Proposed sysctls

| Path | Purpose | Current state |
|---|---|---|
| `/proc/sys/kernel/sched_vsmt_enable` | Enable/disable VSMT placement policy | Not present/verified on current main baseline |
| `/proc/sys/kernel/sched_vsmt_nr` | Configure logical lane count/factor | Not present/verified on current main baseline |

The ABI is provisional. Before adding it, inspect existing kernel sysctl tables, naming collisions, handler types and 4.19 callback signatures in the exact Fleux V12 source. Define defaults, minimum, maximum, write validation and behavior when disabled. Reject invalid values safely.

## Compatibility requirements

- Disabled mode must preserve the pre-VSMT scheduler path.
- Writes must not change physical CPU masks, cpufreq policies or online state.
- Affinity/cpuset remain physical CPU masks; no fake CPU ID translation is implied.
- Readback must report the accepted effective value, not merely echo an unchecked request.
- Runtime control changes must be synchronized with scheduler readers and must not introduce lock inversions.

## Do not confuse with existing interfaces

The separate Virtual Core experiment has documented `sched_nr_cpu` and `sched_vcore_enable` names. Those interfaces are not aliases for VSMT and do not prove any VSMT scheduler behavior.
