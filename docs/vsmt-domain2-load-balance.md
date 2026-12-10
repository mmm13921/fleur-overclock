# MEYS V7.9 — VSMT-aware DIE load balancing

## Baseline

- Exact scheduler base: MEYS V7.8 build commit 59b91f889b88de3cbd59b4a532136a5f2dc21dd9.
- Kernel source: Fleux V12 / Linux 4.19.325.
- Target: Redmi Note 11S 4G / fleur / MT6781.
- Physical execution CPUs remain CPU0–CPU7: six Cortex-A55 and two Cortex-A76.
- /proc/sys/kernel/sched_vcore_enable: 0..2, default 0.
- /proc/sys/kernel/sched_vsmt_ratio: 2..128, default 2.
- Software lanes are task scheduling tags only; they do not create hardware SMT or extra execution CPUs. The EAS/HMP selector (sched_cpu_mode) is independent of the VCore selector (sched_vcore_enable).

## Correct scheduler topology

Linux scheduler domains are built bottom-up: each parent domain must contain the child domain and its groups. The physical-pair mask (0–1, 2–3, etc.) is smaller than the system-wide DIE domain. Appending a pair-mask domain after DIE violates that hierarchy: the builder expands the mask to contain its child, leaving a redundant/single-group level that cannot provide the intended balancing.

The corrected design keeps the native topology exactly:

| Index | Domain | Purpose |
|---|---|---|
| domain0 | MC | Native architecture coregroup/cache cluster |
| domain1 | DIE | Native system-wide domain with MC child groups |

VSMT is integrated into the existing DIE domain through a custom flag. This preserves the real MC groups and the kernel's normal SD_LOAD_BALANCE, periodic rebalance, idle pull, and active migration paths. No fake domain levels or synthetic CPU masks are added. A separate VSMT_PAIR sched_domain cannot validly be stacked above DIE on this topology; pair/lane preference is applied during task selection inside DIE balancing instead.

## VCore modes

| Value | Mode | Behavior |
|---|---|---|
| 0 | Normal | Native MC/DIE scheduler topology and stock load-balancing behavior |
| 1 | Software lanes | Lane-aware placement and EEVDF tie-breaks; native DIE uses standard load balancing |
| 2 | VSMT-aware balancing | Mode 1 plus lane-aware FAIR task-detach preference inside the existing DIE domain; ordinary migration checks and fallback remain authoritative |

Changing sched_vcore_enable rebuilds scheduler domains at runtime. Mode 0 removes the VSMT marker without removing MC/DIE. Only mode 2 marks DIE as the VSMT-aware balancing level; mode 1 retains the native DIE flags.

## Migration path

- VSMT mode 2 only changes candidate preference; it does not disable normal balancing.
- Candidate affinity, task state, cache-hot/locality, cgroup throttling, and physical CPU constraints remain checked by the kernel's normal can_migrate_task().
- If no lane-preferred task is found, the original detach order is used.
- The candidate scan has a minimum bound of one even if sched_nr_migrate_break is configured as zero.
- The existing DIE groups are the physical MC groups. Migration across LITTLE/BIG clusters therefore runs through the actual DIE load-balancing path, rather than a synthetic one-group VSMT level.

## Runtime inspection

```sh
cat /proc/sys/kernel/sched_vcore_enable
for c in 0 1 2 3 4 5 6 7; do
  echo "===== CPU$c ====="
  for d in /sys/devices/system/cpu/cpu$c/sched_domain/domain*; do
    [ -d "$d" ] || continue
    echo "$(basename "$d")"
    cat "$d/name" 2>/dev/null
    cat "$d/span" 2>/dev/null
    cat "$d/flags" 2>/dev/null
    cat "$d/imbalance_pct" 2>/dev/null
  done
done
```

Expected hierarchy in all modes: MC at domain0 and DIE at domain1. Only in mode 2, the DIE flags additionally include the VSMT marker. Switching VCore 1→2 therefore changes domain1/flags while retaining the same MC/DIE names and CPU spans. Domain1 should expose the normal balancing tunables. Runtime migration counters and device stress testing are still required; source audit and successful compilation cannot prove actual on-device migrations.

## Safety and evidence

- No changes to possible/present/online/active CPU masks.
- No fake CPU IDs, per-lane runqueues, or false capacity/utilization.
- No bypass of normal affinity, cpuset, cgroup, thermal, or migration checks.
- Hardware boot, cross-cluster stress, suspend/resume, radio, thermal, and game frame-time tests remain required.

## EAS/Hybrid interaction

sched_cpu_mode controls EAS versus HMP; sched_vcore_enable controls the independent software-lane policy. In EAS mode (1), EAS retains wake/fork placement while HMP active up/down migration and idle pull are independently triggered every 16 ms. In Hybrid mode (2), HMP placement and active migration remain gated until the root domain is overutilized and sched_migration_mode=1. VCore mode 1 adds lane-based placement/tie-breaks while leaving generic load balancing standard. VCore mode 2 adds a bounded lane-preferred candidate scan inside the existing DIE domain; if it finds no eligible task, normal detachment remains the fallback.

## Migration versus load balancing

- **Generic load balancing** is driven by scheduler domains (SD_LOAD_BALANCE) and handles periodic, newly-idle and nohz runqueue/group imbalance. It retains the normal affinity, throttling, task-state and cache-hot checks.
- **HMP migration** is a cluster policy: WALT task demand and dynamic thresholds choose whether a selected task should move up from LITTLE to BIG or down from BIG to LITTLE. Active migration requests that specific task; the HMP callback applies the normal migration checks before moving it.
- These are complementary paths. HMP does not replace the generic domain balancer, and VCore mode 2 changes candidate preference rather than bypassing normal migration eligibility.
