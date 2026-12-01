> **وضعیت پروژه 2026-12-02:** نامزد جاری MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ کامپایل هنوز تأیید نهایی نشده و artifact/boot موجود نیست. این پوشه را با فهرست patchهای فعال build یکی فرض نکن؛ manifest و audit را ملاک قرار بده. مرجع: [knowledge/current-state.md](../../knowledge/current-state.md).

---

# Scheduler modes and scheduler experiments

This folder archives the HMP/EAS/Hybrid mode patch and the scheduler latency experiment.

- `apply_scheduler_modes.py`: adds the Fleur scheduler-mode interface and its mode selection integration.
- `apply_sched_nr_latency_1.sh`: historical latency experiment; this is not the default scheduler configuration and should not be assumed active in current builds.

EEVDF core and legacy-interface cleanup are archived separately under `patches/eevdf/`. Active build scripts remain under `scripts/`.
