# Scheduler and VM tunable limits

The active patch is `scripts/apply_tunable_limits.py`; the archived copy in this folder must be byte-for-byte identical.

## Type-aware numeric handling

- Numeric scheduler controls use a zero lower bound where supported and have no artificial `.extra2` ceiling. Their native C storage type remains the ultimate limit.
- Signed `int`, unsigned `int`, and unsigned `long` use separate parser wrappers. The input `-1` maps to the maximum positive value of the backing type: `INT_MAX`, `UINT_MAX`, or `ULONG_MAX`.
- All custom `-1` adapters must match the Linux 4.19 `proc_handler` ABI: `void *buffer` is a kernel buffer. The previous adapters incorrectly declared `void __user *buffer` and called `memdup_user_nul()`, even though `proc_sys_call_handler()` had already copied userspace input into kernel memory. That ABI mismatch was the reason the sentinel writes were not reliable.
- The adapters now copy the callback's kernel buffer with `kmalloc()` and `memcpy()`, recognize the exact `-1` token, and otherwise delegate to the native signed/unsigned parser. The build audit verifies the callback signature and rejects usercopy helpers in these handlers.
- `sched_base_slice` is an unsigned-int EEVDF control. It uses the unsigned parser, an unsigned zero minimum, and the dedicated `sched_proc_douintvec_minus_one` wrapper. Writing `-1` stores `UINT_MAX`; ordinary writes accept `0..UINT_MAX`.
- `sched_nr_migrate` and `sched_walt_cpu_high_irqload` are unsigned-int controls; `-1` maps to `UINT_MAX`. For `sched_nr_migrate`, the scheduler clamps that scan budget to the number of runnable tasks on the busiest runqueue.
- `sched_migration_cost_ns` has an upstream `UINT_MAX` sentinel that means every CFS task is treated as cache-hot, which suppresses migration. Its dedicated handler therefore maps `-1` to `0` (no cache-hot delay) and rejects the reserved `UINT_MAX` value; ordinary positive values remain nanoseconds.
- `sched_migration_mode` remains bounded to `0..1` and is the Hybrid HMP-fallback gate; `sched_cpu_mode` selects HMP/EAS/Hybrid.
- Boolean, enumeration, percentage, window-size, utilization-clamp, HMP threshold-array, and coupled RT controls retain semantic bounds. They are not converted to unlimited numeric values; WALT flags and policies must remain within their documented domains.
- Unsupported custom numeric handlers cause the patch audit to fail rather than silently claiming `-1` support.

## Other tunables

- `extfrag_threshold`, `watermark_scale_factor`, and `swappiness` retain the existing targeted VM-bound treatment.
- Conservative and Ondemand `sampling_rate` use the separate unlimited-input patch with overflow protection.

The native C type and scheduler arithmetic remain finite. Accepting a value does not make an extreme value safe. CI audit, compilation, AnyKernel ZIP validation, and device runtime validation are separate states; a green source audit is not proof of device behavior.
