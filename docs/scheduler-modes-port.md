# Fleux-native migration in EAS mode

## Policy

The MEYS V8.8 EAS mode uses Fleux V12's original Linux 4.19 scheduler migration and load-balancing path. The additional Fleur 4.14 HMP active-migration engine is not allowed to override EAS migration in mode 1.

- `sched_cpu_mode=0`: explicit Fleur HMP policy, including its HMP placement and migration paths.
- `sched_cpu_mode=1`: Fleux-native EAS placement and Fleux-native scheduler migration/load balancing. No HMP active migration, idle pull, or independent 16 ms HMP trigger is run.
- `sched_cpu_mode=2`: Hybrid policy; HMP placement/migration becomes eligible only when the EAS root domain is overutilized.

The separate `sched_migration_mode` sysctl and backing variable are removed. `sched_cpu_mode` remains the only policy selector. The legacy `sched_energy_aware` interface continues to map 0 to HMP mode and 1 to EAS mode.

## Migration separation

EAS task placement and Fleux's scheduler migration are retained as the normal mode-1 path. Generic scheduler-domain load balancing, periodic balancing, newly-idle balancing, and native misfit handling are not replaced with the custom HMP task-specific active balancer. The HMP engine remains available to the explicit HMP and Hybrid policies, but its migration hooks are gated off in EAS mode.

## Capacity margin

Both `/proc/sys/kernel/sched_capacity_margin` and `/proc/sys/kernel/cpu_capacity_margin_value` address the same live `capacity_margin` variable. The EAS `fits_capacity()` test reads it using `READ_ONCE()`. The governor-independent HMP capacity admission/down-migration checks also read the same live value. Default is 1280, valid range is 0–4096, with a 1024 capacity scale.

## Validation

CI verifies that the migration-mode sysctl/global are absent, the custom 16 ms EAS-mode HMP timer is removed, Fleux's native `load_balance()` and `next_balance` path remain present, and both capacity sysctl names share the live backing variable. A successful build/audit is not a substitute for on-device validation of migration behavior and frame-time stability.
