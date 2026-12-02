# CPU capacity and schedutil integration

This folder contains the capacity-margin variants and schedutil capacity/frequency integration patches.

## Contents
- `apply_capacity_margin_1.py`, `apply_capacity_margin_10.py`, `apply_capacity_margin_stock.py`, `apply_capacity_margin_zero.py`: explicit capacity-margin variants. Their values and semantics are distinct; do not substitute one for another without a requested test.
- `apply_schedutil_capacity_frequency.py`, `apply_schedutil_static_capacity.py`: schedutil capacity/frequency behavior patches.

Only the variant explicitly selected by a build workflow is active in that build. The presence of a patch here does not mean it is enabled in the current kernel.

Active build scripts remain under `scripts/`; synchronize archive copies after any change.

## Runtime governor-independent capacity margin

The MT6781 WALT/HMP/EEVDF profile exposes one live margin at
`/proc/sys/kernel/sched_capacity_margin`. It defaults to 1280 (25% headroom on
a 1024 scale), accepts 0..4096, and takes effect immediately. Both EAS
`fits_capacity()` and the native HMP spare-capacity migration guard read this
same value with `READ_ONCE()`.

EAS remains enabled only with schedutil, as required by its utilization-based
Energy Model. The existing cpufreq governor-change work rebuilds scheduler
domains when entering or leaving schedutil. In EAS-only mode, HMP is used as
the fallback only while the EAS static key is inactive; when EAS is active,
the original EAS placement path is preserved. No governor gate or governor
switch callback is removed, and CPU frequency selection remains the selected
governor's responsibility.
