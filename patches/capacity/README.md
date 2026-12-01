> **وضعیت پروژه 2026-12-02:** نامزد MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ آخرین بررسی در مرحله کامپایل بود و هنوز artifact یا تأیید بوت ثبت نشده. این README درباره آرشیو/حوزه patch است؛ وجود patch در آرشیو به معنی اعمال آن در build جاری نیست. مرجع جامع: [knowledge/current-state.md](../../knowledge/current-state.md).

---

# CPU capacity and schedutil integration

This folder contains the capacity-margin variants and schedutil capacity/frequency integration patches.

## Contents
- `apply_capacity_margin_1.py`, `apply_capacity_margin_10.py`, `apply_capacity_margin_stock.py`, `apply_capacity_margin_zero.py`: explicit capacity-margin variants. Their values and semantics are distinct; do not substitute one for another without a requested test.
- `apply_schedutil_capacity_frequency.py`, `apply_schedutil_static_capacity.py`: schedutil capacity/frequency behavior patches.

Only the variant explicitly selected by a build workflow is active in that build. The presence of a patch here does not mean it is enabled in the current kernel.

Active build scripts remain under `scripts/`; synchronize archive copies after any change.

## Runtime EAS capacity margin

The MT6781 WALT/HMP/EEVDF profile exposes Fleux's EAS/MTK capacity margin at
`/proc/sys/kernel/sched_capacity_margin`. It defaults to 1280 (25% headroom on
a 1024 scale), accepts 0..4096, and takes effect immediately. The native HMP
migration guard remains an independent 1280 constant; do not couple it to this
sysctl because that guard also participates in down-migration decisions.
