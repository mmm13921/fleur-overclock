> **وضعیت پروژه 2026-12-02:** نامزد MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ آخرین بررسی در مرحله کامپایل بود و هنوز artifact یا تأیید بوت ثبت نشده. این README درباره آرشیو/حوزه patch است؛ وجود patch در آرشیو به معنی اعمال آن در build جاری نیست. مرجع جامع: [knowledge/current-state.md](../../knowledge/current-state.md).

---

# MT6781 modem power-management compatibility

This folder archives the DPMAIF syscore suspend/resume compatibility patch and its comparison notes.

The patch adds modem-state and DPMAIF-state guards around resume restoration and keeps the existing Fleux syscore path. It is a targeted PM compatibility change, not a general modem performance patch.

The active build entry point remains `scripts/apply_modem_pm_compat.py`; keep the archived copy synchronized.
