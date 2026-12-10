# MEYS V8.8 scheduler mode separation

## Mode contract

The selector remains `/proc/sys/kernel/sched_cpu_mode`:

- `0 = HMP`: Fleur HMP placement and migration are active. EAS energy-aware placement is disabled.
- `1 = EAS`: Fleux V12's native EAS placement, migration, generic load balancing, scheduler-domain hierarchy and `next_balance` cadence remain authoritative. No HMP placement, active migration, periodic push or idle pull may override them.
- `2 = Hybrid`: Fleux EAS remains active. Fleur HMP placement/migration is admitted only when the relevant root domain is overutilized.

EAS is the boot default (`sched_cpu_mode=1`, `sched_energy_aware=1`).

## Separation of topology and balancing

HMP's `hmp_domains` is a separate cluster map used by HMP policy. On MT6781 it must remain two physical clusters: CPUs 0–5 (LITTLE/A55) and CPUs 6–7 (BIG/A76). It is not a replacement for Linux `sched_domain`.

The generic Fleux scheduler-domain hierarchy and its load-balance flags are not rewritten by the HMP port. HMP active migration only walks the existing domain hierarchy and selects a domain carrying `SD_LOAD_BALANCE`; it does not mutate domain flags. In EAS mode, generic Fleux `load_balance()`, periodic balancing, newly-idle balancing, misfit handling and `next_balance` cadence remain intact. The custom 16 ms HMP timer is removed.

## Runtime mode-switch safety

Both mode sysctls parse writes into temporary values before publishing them. During a transition, a gate disables HMP hooks while the EAS energy-aware static key and scheduler domains are updated under `sched_energy_mutex`. The requested mode is published only after the EAS state is ready. This prevents a transient interval in which EAS and HMP both control placement or migration.

Writing the legacy `sched_energy_aware` interface continues to select mode 1 (EAS) or mode 0 (HMP). Writing `sched_cpu_mode` selects 0, 1 or 2 and synchronizes the EAS energy-aware state.

## Capacity margin

Only `/proc/sys/kernel/sched_capacity_margin` is exposed. It writes directly to Fleux's live `capacity_margin` backing variable, read dynamically by EAS `fits_capacity()` and the governor-independent HMP capacity checks. Default 1280, range 0–4096, scale 1024.

## Vcore boundary

Vcore controls are kept separate from `sched_cpu_mode`. This patch set does not add a `sched_vcore_enable` scheduler implementation or use Vcore state to select HMP/EAS migration. Existing Vcore behavior must not be changed by the scheduler-mode patch.

## Validation

CI audits mode gates, serialized transitions, HMP's two-cluster map, use of existing `SD_LOAD_BALANCE` domains without changing their flags, native Fleux load-balancing cadence, removal of `sched_migration_mode`, and the single live capacity-margin sysctl. CI compilation is not a substitute for on-device validation of load balance, migration, frame times and mode switching.
