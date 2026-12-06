# MEYS Virtual Core Scheduler (experimental)

Target: Redmi Note 11S 4G / fleur / MT6781, Fleux V12 / Linux 4.19.325.

## Logical layout

- 4 BIG scheduling lanes mapped over the two physical Cortex-A76 CPUs.
- 12 LITTLE scheduling lanes mapped over the six physical Cortex-A55 CPUs.
- Two logical lanes account for each physical CPU.

The 16 lanes are a scheduler accounting and placement model. They do not create 16 hardware CPUs, 16 simultaneously executing threads, SMT, or extra compute capacity. All tasks still execute on the original eight physical CPUs.

## Placement policy

When enabled, the fair scheduler estimates normalized utilization on the allowed online CPUs, compares the projected load per logical lane in the BIG and LITTLE clusters, and chooses a CPU in the less-loaded cluster. It respects task CPU affinity, excludes offline and isolated CPUs, avoids a cluster when the task does not fit its current capacity, and falls back to the existing scheduler decision when the topology is homogeneous or neither cluster has a fitting CPU.

The existing EAS/HMP decision remains the fallback. The policy does not alter CPU frequencies, voltage tables, thermal limits, CPU online state, or the number of CPUs reported by the kernel.

## Runtime control

Disabled by default for safe first boot. Enable after boot:

```sh
echo 1 > /proc/sys/kernel/meys_vcore_enable
```

Disable / restore the existing HMP/EAS placement path:

```sh
echo 0 > /proc/sys/kernel/meys_vcore_enable
```

Check current state:

```sh
cat /proc/sys/kernel/meys_vcore_enable
```

Root permission is required to change the value. The setting is runtime-only and resets to the default on reboot unless the user applies it from an init script.

## Validation

CI validates patch anchors, scheduler source structure, compilation, kernel image packaging, and AnyKernel3 ZIP integrity. CI cannot validate frame pacing, touch latency, thermal behavior, or game performance on the physical phone. Compare COD Mobile frame pacing, CPU migration, temperature, and battery drain with the switch both off and on before keeping it enabled.
