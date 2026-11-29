# Scheduler and VM tunable limits

The active patch is `scripts/apply_tunable_limits.py`; the archived copy in this folder must be byte-for-byte identical.

## Type-aware numeric handling

- Numeric scheduler controls use a zero lower bound where supported and have no artificial `.extra2` ceiling. Their native C storage type remains the ultimate limit.
- Signed `int`, unsigned `int`, and unsigned `long` use separate parser wrappers. The input `-1` maps to the maximum positive value of the backing type: `INT_MAX`, `UINT_MAX`, or `ULONG_MAX`. Signedness is never inferred from `.maxlen` alone.
- `sched_base_slice` is an unsigned-int EEVDF control. It uses the unsigned parser, an unsigned zero minimum, and the dedicated `sched_proc_douintvec_minus_one` wrapper. Writing `-1` stores `UINT_MAX`; ordinary writes accept `0..UINT_MAX`. The old signed parser and 100,000,000 cap were incorrect.
- `sched_nr_migrate`, `sched_migration_cost_ns`, and `sched_walt_cpu_high_irqload` are explicitly treated as unsigned-int controls and use `-1 -> UINT_MAX`.
- Boolean, enumeration, percentage, window-size, utilization-clamp, HMP threshold-array, and coupled RT controls retain semantic bounds. This includes EEVDF switches; WALT flags, enums, percentages and windows; uclamp controls; and vendor switches such as `sched_cstate_aware`, `sched_sync_hint_enable`, `sched_is_big_little`, and `sched_use_walt_cpu_util/task_util`.
- Unsupported custom numeric handlers cause the patch audit to fail rather than silently claiming `-1` support. Known semantic custom handlers (uclamp, energy-aware, RT and migration threshold handlers) are preserved.

## Other tunables

- `extfrag_threshold`, `watermark_scale_factor`, and `swappiness` retain the existing targeted VM-bound treatment.
- Conservative and Ondemand `sampling_rate` use the separate unlimited-input patch with overflow protection.

The native C type and scheduler arithmetic remain finite. Accepting a value does not make an extreme value safe. CI audit, compilation, AnyKernel ZIP validation, and device runtime validation are separate states; a green source audit is not proof of device behavior.
