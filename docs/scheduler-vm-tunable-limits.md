# Scheduler and VM tunable limits

The active patch is `scripts/apply_tunable_limits.py`; the archived copy in this folder must be byte-for-byte identical.

## Type-aware numeric handling

- Numeric scheduler controls use a zero lower bound where supported. Generic numeric controls have no artificial `.extra2` ceiling; their native C storage type remains the ultimate limit.
- Signed `int`, unsigned `int`, and unsigned `long` use separate parser wrappers. Generic `-1` sentinels map to the maximum positive value of the backing type: `INT_MAX`, `UINT_MAX`, or `ULONG_MAX`.
- All custom `-1` adapters must match the Linux 4.19 `proc_handler` ABI: `void *buffer` is a kernel buffer. The previous adapters incorrectly declared `void __user *buffer` and called `memdup_user_nul()`, even though `proc_sys_call_handler()` had already copied userspace input into kernel memory. That ABI mismatch was the reason the sentinel writes were not reliable.
- The adapters copy the callback's kernel buffer with `kmalloc()` and `memcpy()`, recognize the exact `-1` token, and otherwise delegate to the native signed/unsigned parser. The build audit verifies the callback signature and rejects usercopy helpers in these handlers.
- `sched_base_slice` is a live unsigned EEVDF request-size control. It uses `proc_douintvec_minmax` with a safe range of **100,000–100,000,000 ns** (100 µs–100 ms); default is 700,000 ns. Zero and `-1` are rejected to avoid zero-length or unreasonably long EEVDF requests.
- The five EEVDF feature controls are live unsigned booleans with exact `0..1` bounds. Their scheduler call sites read the backing variables with `READ_ONCE()`; they are not merely exported names.
- `sched_capacity_margin` is a live unsigned EAS control with range `0..4096`, default `1280`, and scale `1024`. EAS fit, overutilization, spare-capacity, and group-capacity decisions read the same backing variable with `READ_ONCE()`; the sysctl is not governor-specific.
- EAS misfit migration bypasses cache-hot suppression only when `sched_energy_aware=1` and the destination has greater effective CPU capacity. A sole runnable task may use active balance only for that upward misfit move; down-migration protection remains.
- `sched_migration_cost_ns` is an unsigned-int control with range `0..UINT_MAX-1`. Writing `-1` maps to **0** (disable cache-hot migration delay); `UINT_MAX` is reserved and rejected because the upstream `task_hot()` sentinel treats every CFS task as cache-hot.
- `sched_nr_migrate` and, when WALT is built, `sched_walt_cpu_high_irqload` are unsigned-int controls whose `-1` sentinel maps to `UINT_MAX`.
- Boolean, enumeration, percentage, window-size, utilization-clamp, HMP threshold-array, and coupled RT controls retain semantic bounds. They are not converted to unlimited numeric values; WALT flags and policies must remain within their documented domains.
- Unsupported custom numeric handlers cause the patch audit to fail rather than silently claiming `-1` support.

## Other tunables

- `extfrag_threshold`, `watermark_scale_factor`, and `swappiness` retain the existing targeted VM-bound treatment.
- Conservative and Ondemand `sampling_rate` use the separate unlimited-input patch with overflow protection.

The native C type and scheduler arithmetic remain finite. Accepting a value does not make an extreme value safe. CI audit, compilation, AnyKernel ZIP validation, and device runtime validation are separate states; a green source audit is not proof of device behavior.
