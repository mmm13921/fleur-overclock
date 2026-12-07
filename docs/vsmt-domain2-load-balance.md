# MEYS V7.9 — VSMT Domain2 and load balancing

## Baseline

- Exact source baseline: MEYS V7.8 build commit `59b91f889b88de3cbd59b4a532136a5f2dc21dd9`.
- Kernel source: Fleux V12 / Linux 4.19.325.
- Target: Redmi Note 11S 4G / fleur / MT6781.
- Physical execution CPUs remain CPU0–CPU7: six Cortex-A55 and two Cortex-A76.
- `sched_vsmt_enable` remains disabled by default; mode 2 is opt-in.

## Sched-domain hierarchy

With `CONFIG_SCHED_SMT` disabled and `CONFIG_SCHED_MC=y`, the intended domain order is:

| Path | Domain | CPU span / purpose |
|---|---|---|
| `domain0` | `VSMT_PAIR` | Adjacent pairs of real CPUs: 0–1, 2–3, 4–5, 6–7. Pairwise local balancing only; these are not SMT siblings. |
| `domain1` | `MC` | Existing firmware capacity/package cluster, expected to preserve LITTLE 0–5 and BIG 6–7. |
| `domain2` | `VSMT` | `cpu_possible_mask` (all possible physical CPUs), intersected by the scheduler with the active root-domain CPU map. This is the VSMT-aware cross-cluster balancing domain. |

The custom `SD_VSMT` flag marks the top domain and prevents the generic equal-span pruning rule from discarding it. Its topology callback now returns `cpu_possible_mask`, rather than the architecture's `cpu_cpu_mask` (which can be limited to a narrower topology scope). The scheduler intersects that mask with each active root-domain CPU map. Domain2 therefore spans CPUs 0–7 when they belong to the same root domain; cpuset partitions and CPU hotplug can still create legitimately smaller per-root-domain trees. No virtual CPU IDs are added to scheduler masks.

## Domain2 load-balancing behavior

When `sched_vsmt_enable=2`:

1. The normal load balancer still computes physical group/runqueue load and imbalance.
2. During FAIR task detachment in Domain2, the scheduler scans a bounded number of candidates.
3. It prefers a task whose software lane maps to the destination physical cluster using the configured `sched_vsmt_ratio` (never a hard-coded factor of two), and whose affinity includes the destination CPU.
4. Existing `can_migrate_task()` checks remain authoritative, including running-task, cache-hot, cpuset/affinity and throttling checks.
5. A rejected candidate follows the kernel's normal `next` path and is moved to the head of the source task list. Reverse scanning therefore advances to other candidates instead of repeatedly selecting the same rejected task.
6. If no preferred candidate is found within the bounded scan, the normal detach order is used. This keeps balancing bounded and preserves fallback migration.

Modes 0 and 1 retain the normal Domain2 detach order. The domain exists in the topology regardless of mode, but lane-aware candidate preference is active only in mode 2.

## Runtime inspection

After boot, inspect the actual per-CPU domain tree:

```sh
ls /proc/sys/kernel/sched_domain/cpu0/
cat /proc/sys/kernel/sched_domain/cpu0/domain2/busy_factor
cat /proc/sys/kernel/sched_domain/cpu0/domain2/imbalance_pct
cat /proc/sys/kernel/sched_domain/cpu0/domain2/min_interval
```

Check each physical CPU because cpuset partitions and CPU hotplug can produce different domain trees:

```sh
for c in 0 1 2 3 4 5 6 7; do
  echo "cpu$c"
  ls /proc/sys/kernel/sched_domain/cpu$c/
done
```

Expected full-topology spans: pair groups at domain0, capacity clusters at domain1, and CPUs 0–7 at domain2 when all eight CPUs are online in the same root domain. If CPU6–7 still lack that span, inspect cpuset/root-domain partitioning and CPU online masks; a scheduler domain cannot legally cross root-domain partitions. If the device-tree topology does not expose distinct capacity clusters, domain2 can still exist but cross-cluster grouping must be verified before claiming that balancing is using two clusters.

## Safety and evidence

- No fake CPUs, synthetic CPU IDs, or changes to `cpu_possible_mask`, `cpu_present_mask`, `cpu_online_mask`, or `cpu_active_mask`.
- No per-lane runqueues or false CPU capacity/utilization.
- Lane identity remains a task tag, not a Linux CPU identifier.
- `domain2` is a real `sched_domain` with standard sysctl parameters, not a manually-created sysctl directory.
- A successful patch audit and compile prove source integration only. Boot, domain-tree inspection, scheduler stress, suspend/resume, radio, thermal and COD Mobile frame-time tests are still required.
