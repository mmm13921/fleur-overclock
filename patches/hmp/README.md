> **وضعیت پروژه 2026-12-02:** نامزد MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ آخرین بررسی در مرحله کامپایل بود و هنوز artifact یا تأیید بوت ثبت نشده. این README درباره آرشیو/حوزه patch است؛ وجود patch در آرشیو به معنی اعمال آن در build جاری نیست. مرجع جامع: [knowledge/current-state.md](../../knowledge/current-state.md).

---

# HMP — Fleur MT6781 / Fleux V12

This folder archives the HMP integration patch and the Fleur 4.14 reference implementation.

## Contents
- `apply_hmp_mt6781.py`: integrates HMP into Fleux V12, adapts the cluster topology to MT6781 (CPU0–5 LITTLE, CPU6–7 BIG), and connects the HMP/EAS/Hybrid scheduler-mode integration.
- `reference/`: vendor HMP source and scheduler header reference files.

The HMP integration is an adapted port; do not describe it as a bit-for-bit copy of the complete original platform scheduler. Build/boot/runtime validation must be tracked separately.

The active build entry point remains `scripts/apply_hmp_mt6781.py`; keep this archive synchronized with it and `vendor/hmp-fleur-4.14/`.
