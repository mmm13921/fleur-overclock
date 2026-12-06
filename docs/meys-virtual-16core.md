# MEYS Virtual Core Scheduler (experimental)

Target: Redmi Note 11S 4G / fleur / MT6781, Fleux V12 / Linux 4.19.325.

## Logical layout

- 4 BIG scheduling lanes mapped over the two physical Cortex-A76 CPUs.
- 12 LITTLE scheduling lanes mapped over the six physical Cortex-A55 CPUs.
- Two logical lanes account for each physical CPU.

The kernel build now sets `CONFIG_NR_CPUS=16`, expanding compile-time cpumask/per-CPU array capacity and making `kernel_max` report 15. This is only a maximum capacity: the device tree still enumerates eight physical CPUs, so `nr_cpu_ids`, actual online CPUs, and scheduler execution remain eight. The 16 lanes are a scheduler accounting and placement model. They do not create 16 hardware CPUs, 16 simultaneously executing threads, SMT, or extra compute capacity. All tasks still execute on the original eight physical CPUs.

## Userspace CPU reporting

The build also duplicates each online physical CPU's record in `/proc/cpuinfo`: physical CPU 0 is reported as virtual processors 0 and 1, physical CPU 1 as 2 and 3, continuing through physical CPU 7 as 14 and 15. Each pair carries the same MIDR/features/BogoMIPS data from its physical CPU. This is display-only reporting; Linux still has eight real CPU devices, and `/sys/devices/system/cpu/` online topology plus CPU affinity masks remain based on eight physical CPUs. `CONFIG_NR_CPUS=16` does not create eight additional CPUs. Apps that parse `/proc/cpuinfo` can therefore show 16 entries. Per-CPU accounting rows in `/proc/stat` are duplicated as pairs. Each virtual row doubles busy-time accounting and reduces idle time accordingly, so a physical 40% load is reported as 80% on each virtual ID. The displayed value saturates at 100%; the two rows are aliases, not independent work. The aggregate CPU line remains unchanged. The aggregate CPU line remains the real 8-CPU total. The real cpufreq and CPU topology sysfs directories remain 8 physical CPUs; frequency readers using those standard paths still see 8 devices. No claim is made that every app will show 16.

## Placement policy

When enabled, the fair scheduler estimates normalized utilization on the allowed online CPUs, compares the projected load per logical lane in the BIG and LITTLE clusters, and chooses a CPU in the less-loaded cluster. It respects task CPU affinity, excludes offline and isolated CPUs, avoids a cluster when the task does not fit its current capacity, and falls back to the existing scheduler decision when the topology is homogeneous or neither cluster has a fitting CPU.

The existing EAS/HMP decision remains the fallback. The policy does not alter CPU frequencies, voltage tables, thermal limits, CPU online state, or the number of real CPUs available to the scheduler.

## Runtime controls

The virtual lane count defaults to 16. The allowed effective range is 8–256; values below the physical CPU count are raised to the online topology minimum, and values above 256 are capped by the scheduler.

Set the virtual lane count (example: 16, 24, 32, or 64):

```sh
echo 16 > /proc/sys/kernel/sched_nr_cpu
```

Read the current configured value:

```sh
cat /proc/sys/kernel/sched_nr_cpu
```

On the MT6781 2+6 topology, 16 lanes are divided proportionally into 4 BIG and 12 LITTLE lanes. Other values are divided proportionally while retaining at least one lane per cluster.

The scheduler placement policy remains separately opt-in. Enable it:

```sh
echo 1 > /proc/sys/kernel/meys_vcore_enable
```

Disable it and restore the existing HMP/EAS placement path:

```sh
echo 0 > /proc/sys/kernel/meys_vcore_enable
```

Both controls are runtime-only and reset on reboot unless applied from an init script. Root permission is required. These controls do not create Linux CPUs or change what CPU-Z and Android report; they tune the scheduler's virtual load model only.

## Validation

CI validates patch anchors, scheduler source structure, compilation, kernel image packaging, and AnyKernel3 ZIP integrity. CI cannot validate frame pacing, touch latency, thermal behavior, or game performance on the physical phone. Compare COD Mobile frame pacing, CPU migration, temperature, and battery drain with the switch both off and on before keeping it enabled.
