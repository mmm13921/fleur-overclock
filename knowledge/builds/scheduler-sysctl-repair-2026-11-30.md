# Scheduler sysctl type, limit and callback ABI repair — 2026-11-30

## Objective
Repair the EEVDF `sched_base_slice` control and make the `-1` maximum sentinel work for all supported numeric scheduler controls. Preserve the MEYS V7 Fleux V12 build profile and unrelated filesystem, modem, HMP, WALT, GPU, and EEVDF changes.

## Initial defect
The EEVDF patch declared `sysctl_sched_base_slice` as `unsigned int` but exposed it through the signed `proc_dointvec_minmax` parser and imposed a 100,000,000 ceiling. This prevented values above `INT_MAX` and prevented the intended `-1` sentinel. The original limit patch also needed separate signed/unsigned handling and protection for semantic Boolean/enum controls.

## Follow-up root cause — why the previous repair still did not write values
The first repair introduced custom `-1` adapters but used the wrong callback buffer contract:
- Linux 4.19 declares `proc_handler` with `void *buffer`.
- `fs/proc/proc_sysctl.c:proc_sys_call_handler()` allocates a kernel buffer, copies userspace input into it with `copy_from_iter_full()`, then passes that kernel buffer to `table->proc_handler()`.
- The previous adapters incorrectly declared `void __user *buffer` and called `memdup_user_nul()`. That attempted a second userspace copy from a kernel pointer, so both ordinary writes and `-1` writes through those adapters could fail at runtime even though the kernel compiled and the static patch audit passed.

## Corrective implementation
- All three custom adapters now use the exact callback signature `void *buffer`.
- They duplicate the already-kernel-resident input using `kmalloc(len + 1, GFP_KERNEL)` and `memcpy()`, append a NUL byte, trim whitespace, recognize the exact `-1` token, and otherwise delegate to the native signed/unsigned parser.
- The active patcher checks the destination `include/linux/sysctl.h` callback typedef and fails if the kernel-buffer ABI changes.
- The generated-source audit checks every adapter for `void *buffer`, `kmalloc` + `memcpy`, and absence of `memdup_user_nul`.
- `scripts/apply_tunable_limits.py` and `patches/limits/apply_tunable_limits.py` are byte-for-byte identical on both `main` and `sched-minus-one`.
- Documentation in `patches/limits/` and `docs/` records the ABI contract and the regression.

## Supported values and semantic protections
- `sched_base_slice`: unsigned parser, minimum 0, no artificial upper bound, `-1 -> UINT_MAX`; ordinary writes accept `0..UINT_MAX`.
- Explicit unsigned-int targets: `sched_nr_migrate`, `sched_migration_cost_ns`, and `sched_walt_cpu_high_irqload`; `-1 -> UINT_MAX`.
- Signed and unsigned-long generic adapters use `INT_MAX` and `ULONG_MAX` respectively when applicable.
- Boolean, enumeration, percentage, window-size, utilization-clamp, HMP threshold-array, and coupled RT controls retain their semantic limits. They are intentionally not turned into unbounded controls. Native RT runtime already has its own `-1` semantics.
- Numeric maximums remain limited by their C storage type and downstream scheduler arithmetic. `-1` is a sentinel for the supported numeric controls, not a promise that an extreme value is safe.

## Corrected experimental build
- Build label: `MEYS V7`
- Branch: `sched-minus-one`
- Source patch commit: `367b87fc9560161d8d19019e16cf72874cdecf59`
- Workflow run #99: https://github.com/mmm13921/fleur-overclock/actions/runs/46316865185
- Result: **success** — patch generation and scheduler ABI audit PASS; kernel compile PASS; AnyKernel3 packaging PASS; ZIP integrity PASS; artifact upload PASS.
- Scheduler audit records:
  - `handler_buffer_abi=void *kernel buffer; kmalloc+memcpy; no usercopy from proc_handler`
  - `sched_base_slice`: `-1 -> UINT_MAX`
  - `sched_nr_migrate`, `sched_migration_cost_ns`, `sched_walt_cpu_high_irqload`: `-1 -> UINT_MAX`
- Artifact: `MEYS-V7`, 28,767,609 bytes.
- Flashable ZIP: `MEYS-V7-AnyKernel3.zip`, 15,886,809 bytes.
- ZIP SHA-256: `b7eb2d29e254479e1fb66c8a8fe3be5c8c8364e9213510a2e4f8380fc4470f8c`.
- Outer artifact SHA-256: `62fa3f87f3e9bf71097e5b5937a69bd5a4bc7b1fff2969e17ce7cc90fffec250`.

## Device validation and safety
The source fix and new image are CI-verified, but the device runtime behavior and boot are not yet user-confirmed. First test ordinary writes and read-back on the device (for example `sched_base_slice=700000`), then test values above `INT_MAX`. Only briefly test `-1` / `UINT_MAX` on a tunable whose downstream arithmetic has been checked; extreme timeslices can make the scheduler unusable. Restore normal values immediately after testing. Do not promote this build to the stable baseline until the user explicitly confirms boot and runtime behavior.


## وضعیت baseline پس از این گزارش — 2026-11-30

این گزارش، run 46316865185 / checkpoint قبلی scheduler ABI را مستند می‌کند. کاربر پس از آن build، MEYS V7 با sysctl ظرفیت را بوت کرد و run [46319173094](https://github.com/mmm13921/fleur-overclock/actions/runs/46319173094) را صریحاً به‌عنوان baseline جدید پذیرفت. بنابراین این run دیگر baseline فعال نیست؛ اصلاح callback ABI `void *buffer` + `kmalloc/memcpy` همچنان باید در patch stack حفظ شود. وضعیت جاری در [current-state.md](../current-state.md) آمده است.
