# MEYS V7.9 — VCore modes, VSMT Domain2 and load balancing

## Baseline

- Exact scheduler base: MEYS V7.8 build commit `59b91f889b88de3cbd59b4a532136a5f2dc21dd9`.
- Kernel source: Fleux V12 / Linux 4.19.325.
- Target: Redmi Note 11S 4G / fleur / MT6781.
- Physical execution CPUs remain CPU0–CPU7: six Cortex-A55 and two Cortex-A76.
- The single mode control is `/proc/sys/kernel/sched_vcore_enable`, range 0..2, default 0.
- `/proc/sys/kernel/sched_vsmt_ratio` remains independent, range 2..128, default 2.
- Software lanes are scheduler tags only; they do not create hardware SMT or extra execution CPUs.

## VCore mode control

| Value | Mode | Scheduler behavior |
|---|---|---|
| 0 | Normal | Stock EEVDF ordering and stock scheduler placement/load balancing. VSMT pair domain0 and VSMT domain2 are pruned; original MC and DIE domains remain. |
| 1 | Software SMT mode 1 | Enables software-lane placement and EEVDF lane tie-breaks. Domain0 physical-pair and full-system Domain2 are enabled; Domain2 uses standard load balancing. |
| 2 | Software SMT mode 2 | Mode 1 plus lane-aware FAIR task-detach preference in Domain2, with bounded candidate scan and normal migration fallback. |

Writing a new value to `sched_vcore_enable` automatically calls `rebuild_sched_domains()`, so switching to mode 0 removes the custom domains and switching to mode 1 or 2 creates them again without rebooting.

Example:

```sh
echo 0 > /proc/sys/kernel/sched_vcore_enable
echo 1 > /proc/sys/kernel/sched_vcore_enable
echo 2 > /proc/sys/kernel/sched_vcore_enable
```

## Sched-domain hierarchy

With `CONFIG_SCHED_SMT` disabled and `CONFIG_SCHED_MC=y`, modes 1 and 2 use:

| Path | Domain | CPU span / purpose |
|---|---|---|
| `domain0` | `VSMT_PAIR` | Adjacent pairs of real CPUs: 0–1, 2–3, 4–5, 6–7. Pairwise local balancing only; these are not SMT siblings. |
| `domain1` | `MC` | Existing firmware capacity/package cluster, expected to preserve LITTLE 0–5 and BIG 6–7. |
| `domain2` | `VSMT` | Full `cpu_possible_mask`, intersected with the active root-domain CPU map. This is the cross-cluster balancing domain. |

Mode 0 makes both custom topology callbacks return a singleton CPU mask. The scheduler prunes these degenerate levels, while the original MC and DIE topology levels remain available. This restores the normal scheduler topology rather than leaving an inert Domain2 behind.

The custom `SD_VSMT` marker keeps the active full-system VSMT level distinct from the ordinary MC level. The scheduler still intersects its mask with each active root-domain CPU map. Domain2 therefore spans CPUs 0–7 when all eight CPUs belong to the same root domain; cpuset partitions and CPU hotplug can legitimately produce smaller per-root-domain trees.

## Domain2 load-balancing behavior

- Mode 0: custom Domain2 is absent; stock scheduler load balancing is restored.
- Mode 1: Domain2 exists and uses standard kernel load balancing.
- Mode 2: during FAIR task detachment in Domain2, the scheduler scans a bounded number of candidates and prefers a task whose software lane maps to the destination physical cluster using `sched_vsmt_ratio`, and whose affinity includes the destination CPU.

Existing `can_migrate_task()` checks remain authoritative, including running-task state, cache-hot/locality, cpuset/affinity and throttling checks. Rejected candidates follow the normal kernel path. If no preferred candidate is found within the bounded scan, normal detach order is used.

## Runtime inspection

After boot, inspect the active mode and actual per-CPU domain tree:

```sh
cat /proc/sys/kernel/sched_vcore_enable
for c in 0 1 2 3 4 5 6 7; do
  echo "cpu$c"
  ls /proc/sys/kernel/sched_domain/cpu$c/
done
```

In mode 1 or 2, inspect Domain2 parameters where it exists:

```sh
cat /proc/sys/kernel/sched_domain/cpu0/domain2/busy_factor
cat /proc/sys/kernel/sched_domain/cpu0/domain2/imbalance_pct
cat /proc/sys/kernel/sched_domain/cpu0/domain2/min_interval
```

Check every CPU. Expected active topology: pair groups at domain0, capacity clusters at domain1, and CPUs 0–7 at domain2 when all eight CPUs are online in the same root domain. If CPU6–7 still lack that span, inspect cpuset/root-domain partitioning and CPU online masks; a scheduler domain cannot legally cross root-domain partitions.

## Safety and evidence

- No fake CPUs, synthetic CPU IDs, or changes to possible/present/online/active CPU masks.
- No per-lane runqueues or false CPU capacity/utilization.
- Lane identity remains a task tag, not a Linux CPU identifier.
- Domain2 is a real sched_domain with standard sysctl parameters, not a manually-created sysctl directory.
- A successful patch audit and compile prove source integration only. Boot, domain-tree inspection, scheduler stress, suspend/resume, radio, thermal and game frame-time tests are still required.
