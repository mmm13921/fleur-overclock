# Scheduler and VM tunable limits

The active patch is `scripts/apply_tunable_limits.py`; the archived copy in this folder must be byte-for-byte identical.

## Type-aware numeric handling

- Numeric scheduler controls use a zero lower bound where supported and have no artificial `.extra2` ceiling. Their native C storage type remains the ultimate limit.
- Signed `int`, unsigned `int`, and unsigned `long` use separate parser wrappers. The input `-1` maps to the maximum positive value of the actual storage type: `INT_MAX`, `UINT_MAX`, or `ULONG_MAX`. The implementation does not infer signedness from `.maxlen`.
- `sched_base_slice` is an unsigned-int EEVDF control. It uses the unsigned parser, an unsigned zero minimum, and the dedicated `sched_proc_douintvec_minus_one` wrapper. Writing `-1` stores `UINT_MAX`; ordinary writes accept `0..UINT_MAX`. The old signed parser and 100,000,000 cap were incorrect.
- `sched_nr_migrate`, `sched_migration_cost_ns`, and `sched_walt_cpu_high_irqload` are explicitly treated as unsigned-int controls and use `-1 -> UINT_MAX`.
- Boolean, enumeration, percentage, window-size, and coupled RT controls retain semantic bounds. This includes the EEVDF feature switches and WALT bool/enum/percentage/window controls.
- Custom scheduler handlers that do not have a type-safe sentinel adapter cause the patch audit to fail; they are not silently reported as supporting `-1`.

## Other tunables

- `extfrag_threshold`, `watermark_scale_factor`, and `swappiness` retain the existing targeted VM-bound treatment.
- Conservative and Ondemand `sampling_rate` use the separate unlimited-input patch with overflow protection.

The native C type and scheduler arithmetic remain finite. Accepting a value does not make an extreme value safe. CI audit, compilation, AnyKernel ZIP validation, and device runtime validation are separate states; a green source audit is not proof of device behavior.
