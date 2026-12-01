> **وضعیت پروژه 2026-12-02:** نامزد MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ آخرین بررسی در مرحله کامپایل بود و هنوز artifact یا تأیید بوت ثبت نشده. این README درباره آرشیو/حوزه scheduler است؛ وجود patch در آرشیو به معنی اعمال آن در build جاری نیست. مرجع جامع: [knowledge/current-state.md](../knowledge/current-state.md).

---

# Meys V1 — EEVDF Linux 6.18 backport

این پوشه محل اصلی نگهداری فایل‌های EEVDF است.

## ساختار
- `audit_eevdf_618.py`: ممیزی نمادها و قابلیت‌های EEVDF موجود در سورس V11 در برابر قابلیت‌های موردنیاز Linux 6.18.
- `patches/0001-eevdf-core-618.py`: لایه اول بک‌پورت اجرایی؛ در build روی سورس V11 اعمال می‌شود.
- پارامترهای `/proc/sys/kernel`: `sched_base_slice`, `sched_eevdf_place_lag`, `sched_eevdf_place_deadline_initial`, `sched_eevdf_place_rel_deadline`, `sched_eevdf_run_to_parity`, `sched_eevdf_preempt_short`.
- `sched_attr.sched_runtime` برای custom slice وظیفه‌های fair؛ مقدار صفر یعنی استفاده از base slice.
- `series`: ترتیب اعمال پچ‌ها پس از آماده‌شدن اولین پچ.

## وضعیت فعلی
لایه اول شامل min_vruntime/min_slice tree، protected slice، PREEMPT_SHORT، PLACE_REL_DEADLINE و sched_base_slice است. DELAY_DEQUEUE/DELAY_ZERO و custom_slice هنوز در لایه‌های بعدی پیاده‌سازی می‌شوند؛ build و بوت دستگاه باید جداگانه تأیید شوند.

## قواعد حفظ مبنا
شاخه‌ی کار `meys-v1-eevdf` است. مبنای فایل‌سیستم، F2FS، Project ID/Quota و HMP همان Build 30 با تگ `meys-projectid-30` باقی می‌ماند. تغییرات EEVDF نباید این مبنا را بازنویسی یا حذف کنند.

مرجع upstream: https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/tree/kernel/sched/fair.c?h=v6.18
