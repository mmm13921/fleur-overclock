# Fleur 4.14 HMP engine and HMP/EAS/Hybrid backport to Fleux V12 / 4.19

## Source and destination

- Reference: Xiaomi official Fleur kernel, MiCode/Xiaomi_Kernel_OpenSource, branch fleur-s-oss, Linux 4.14.186.
- Reference commit used by the HMP port: 32022887f842ec64e317fc22745fedf35e982837.
- Target: daliboss/fleux, ref v12, Linux 4.19.325.
- The reference mode decision is the official should_hmp() logic in kernel/sched/hmp.h, together with the SELECT_TASK_RQ_FAIR() HMP path in the official kernel/sched/fair.c.

## Runtime controls: keep the two selectors separate

/proc/sys/kernel/sched_cpu_mode chooses the EAS/HMP policy:

| Value | Mode | Placement and migration policy |
|---|---|---|
| 0 | HMP | Native Fleur HMP placement, WALT-demand-based up/down migration and idle pull; EAS disabled. |
| 1 | EAS + migration | EAS owns wake/fork CPU placement. Fleur HMP active up/down migration and idle pull run from an independent 16 ms trigger; HMP does not replace the EAS placement decision. |
| 2 | Hybrid | EAS remains first. HMP placement and active migration are allowed only after the root domain becomes overutilized and sched_migration_mode=1. |

Default at boot: **1 (EAS + independent cluster migration)**. Mode 1 and Mode 2 intentionally retain the same physical MC→DIE domain hierarchy because both keep EAS enabled; their difference is policy gating, not a new domain level. The 1-to-2 transition does not need a scheduler-domain rebuild: the Hybrid gate is evaluated on the live HMP path. Transitions that enable or disable EAS update sched_energy_aware and rebuild scheduler domains through the existing handler.

/proc/sys/kernel/sched_migration_mode is an additional Hybrid fallback gate, not a second EAS/HMP mode selector:

- 0: disable the Hybrid HMP placement/migration fallback; mode 2 behaves as EAS-only.
- 1: allow HMP placement/migration fallback only when sched_cpu_mode=2 and the root domain is overutilized. It does not disable the independent Mode 1 migration path. Default 1.

The critical separation is intentional: sched_cpu_mode=1 keeps EAS as the sole wake/fork placement policy, while a separate 16 ms trigger runs HMP's WALT/capacity/threshold-based active migration and idle pull. Mode 2 adds HMP placement fallback, but only when the root domain is overutilized and sched_migration_mode=1.

Examples as root:

    cat /proc/sys/kernel/sched_cpu_mode
    cat /proc/sys/kernel/sched_energy_aware
    cat /proc/sys/kernel/sched_migration_mode
    echo 1 > /proc/sys/kernel/sched_cpu_mode  # strict EAS
    echo 2 > /proc/sys/kernel/sched_cpu_mode  # EAS + conditional HMP fallback
    echo 0 > /proc/sys/kernel/sched_migration_mode  # suppress Hybrid fallback
    echo 1 > /proc/sys/kernel/sched_migration_mode  # allow Hybrid fallback

Writing the legacy /proc/sys/kernel/sched_energy_aware remains supported: 0 maps to HMP mode 0 and 1 maps to EAS mode 1.

## HMP migration versus Linux load balancing

These mechanisms solve related but different problems and must remain enabled as complementary paths:

| Path | Trigger and scope | Main responsibility |
|---|---|---|
| EAS placement | Task wake/fork; energy model and CPU capacity | Select an energy-efficient CPU while keeping the task within available capacity. |
| Generic scheduler load balancing | Periodic domain rebalance, newly-idle balance and nohz balance on domains with SD_LOAD_BALANCE | Correct runqueue/group imbalance using normal affinity, throttling, running-task and cache-hot checks. |
| Fleur HMP migration | HMP wake/fork selection, periodic migration checks and idle pull | Select tasks using WALT loadwop_avg, cluster capacity and dynamic up/down thresholds; request targeted cross-cluster movement. |

HMP active migration is not a replacement for generic load_balance(). It requests movement of a specific HMP-selected task, while the ported active-balance callback still applies can_migrate_task() and normal task-affinity checks before detaching and attaching it. Generic load balancing remains the fallback and continues to operate through the native scheduler-domain hierarchy.

## VCore controls are orthogonal

/proc/sys/kernel/sched_vcore_enable independently selects software-lane policy. It does not choose EAS versus HMP:

| Value | Effect on topology and load balancing |
|---|---|
| 0 | Native MC/DIE scheduler domains; stock task selection and load balancing. |
| 1 | Lane-aware wake/idle tie-break and EEVDF equal-vruntime tie-break; generic DIE load balancing remains standard. |
| 2 | Mode 1 plus a bounded lane-preferred FAIR detach scan in the existing DIE domain; normal migration checks and generic detach fallback remain intact. |

The combined settings are therefore meaningful: EAS + vcore 1/2 keeps EAS placement; Hybrid + vcore 1/2 adds conditional HMP migration when overutilized, with vcore 2 additionally biasing eligible DIE-domain load-balance candidates by software lane. Software lanes never create CPUs, extra capacity or simultaneous execution contexts.

## Port boundary

The official 4.14 HMP implementation depends on WALT (loadwop_avg), HMP cluster domains, dynamic up/down migration thresholds, active migration, periodic migration and idle pull. Fleux 4.19 does not carry that full HMP/WALT implementation, so copying hmp.c directly is not a valid 4.19 backport.

The Fleur 4.14 MTK HMP engine is adapted as a dedicated scheduler component: HMP cluster domains, fork/wake placement, dynamic up/down migration, periodic forced up-migration, idle pull and CPU-hotplug integration. Native Fleur WALT runnable-demand accounting is retained as the internal HMP task-load source. The WALT CPUFreq governor and standalone WALT tuning interface are not required for this HMP policy. Qualcomm RTG and Qualcomm-specific core_ctl are not imported.

## Validation boundary

Build-time audits verify the mode gate, HMP hook integration, native MC/DIE topology, VCore domain marker and bounded lane-aware detach. CI compilation and ZIP integrity do not establish device runtime migration or gaming performance. Hardware validation is still required for mode transitions, cross-cluster migration, suspend/resume, thermals and frame-time consistency.
