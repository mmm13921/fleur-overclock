# Scheduler tunable limits

The active patch is `scripts/apply_tunable_limits.py`; keep `patches/limits/apply_tunable_limits.py` byte-for-byte identical.

## Scope
This layer repairs scheduler sysctls only. It does not redefine or tune VM sysctls. Existing VM and governor patches remain separate and unchanged.

## Type-aware numeric handling
- Numeric scheduler controls use a zero lower bound where supported and do not retain artificial `.extra2` ceilings. The native C storage type remains the hard limit.
- Signed `int`, unsigned `int`, and unsigned `long` use distinct parser wrappers. Writing `-1` maps to the maximum positive value for the backing type: `INT_MAX`, `UINT_MAX`, or `ULONG_MAX`.
- `sched_base_slice` is an unsigned-int EEVDF control. It uses the unsigned parser, a zero minimum, and the dedicated `sched_proc_douintvec_minus_one` wrapper. It accepts `0..UINT_MAX`; `-1` maps to `UINT_MAX`. The previous signed parser and 100,000,000 cap were incorrect.
- Explicit unsigned-int controls include `sched_nr_migrate`, `sched_migration_cost_ns`, and `sched_walt_cpu_high_irqload`.
- Boolean, enumeration, percentage, window-size, utilization-clamp, vendor-threshold, and coupled RT controls retain their semantic ranges. This includes EEVDF feature switches, WALT bool/enum/percentage/window controls, uclamp controls, and vendor scheduler handlers.
- Custom numeric scheduler handlers without a type-safe adapter fail the patch audit; they are not silently claimed as supporting `-1`.

## Validation
CI audit, compilation, AnyKernel ZIP integrity, and on-device runtime behavior are separate validation stages. A successful CI build does not prove that the device accepts every sysctl write or remains stable at extreme values.
