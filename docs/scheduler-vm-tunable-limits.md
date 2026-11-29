# Scheduler and VM tunable limits

The active patch is `scripts/apply_tunable_limits.py`; the archived copy in this folder must be byte-for-byte identical.

## Scheduler policy

- Preserve Boolean, enumeration, percentage, window-size, and coupled RT controls with their semantic bounds. This includes the five EEVDF feature switches and WALT bool/enum/percentage/window controls.
- Numeric scheduler controls use a zero lower bound where their handler supports it; no artificial `.extra2` cap is retained unless required by the handler's contract.
- Signed, unsigned-int, and unsigned-long sysctl entries must retain a matching parser and bound-pointer type. Never infer the C storage type from `.maxlen` alone.
- `sched_base_slice` is an unsigned-int EEVDF control. It uses the unsigned parser, an unsigned zero minimum, and the dedicated `sched_proc_douintvec_minus_one` wrapper. Writing `-1` stores `UINT_MAX`; ordinary writes accept `0..UINT_MAX`. The old signed parser and 100,000,000 cap were incorrect.
- `sched_nr_migrate`, `sched_migration_cost_ns`, and `sched_walt_cpu_high_irqload` are treated as unsigned-int controls and use the same type-correct `-1 -> UINT_MAX` handling.
- Custom scheduler handlers (including `sched_proc_update_handler`) retain their original semantics. They are not reported as supporting `-1` unless an explicit type-correct wrapper is installed and audited.

## Other tunables

- `extfrag_threshold`, `watermark_scale_factor`, and `swappiness` retain the existing targeted VM-bound treatment.
- Conservative and Ondemand `sampling_rate` use the separate unlimited-input patch with overflow protection.

The native C type and scheduler arithmetic remain finite. Accepting a value does not make an extreme value safe. CI audit, compilation, AnyKernel ZIP validation, and device runtime validation are separate states; a green source audit is not proof of device behavior.
