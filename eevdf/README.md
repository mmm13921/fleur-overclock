# EEVDF — Linux 6.18 completion port for Fleux V12

این شاخه برای **تکمیل EEVDF موجود** در Fleux V12 است، نه جایگزینی Scheduler از صفر.

## مبنای ثابت
- Build: `46297850616`
- Branch: `mdm`
- Commit: `a85e97680870642a0a855c4f73b6477ba1051cb0`
- Fleux source: V12، commit `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9`
- شاخه کاری: `E6.18`

شاخه `mdm` و تغییرات EAS/MDM آن دست‌نخورده می‌مانند. تاریخچه قبلی E6.18 نیز در `E6.18-old-base` نگهداری شده است.

## وضعیت بررسی اولیه
در سورس پایه Fleux V12، `avg_vruntime`، `entity_eligible()`، virtual deadline، مسیر `pick_eevdf()` و augmented RB-tree مبتنی بر minimum deadline وجود دارند.

اما delayed dequeue، `sched_delayed` lifecycle، `DEQUEUE_DELAYED`، حسابداری سلسله‌مراتبی delayed tasks و custom slice مخصوص EEVDF در سورس پایه وجود ندارند.

پوشه `eevdf/baseline-audit.md` گزارش کامل ممیزی اولیه و مرز اعتبارسنجی را نگه می‌دارد.

## ترتیب پیاده‌سازی
1. حفظ و ممیزی دقیق EEVDF فعلی
2. تکمیل delayed dequeue و delayed wakeup/requeue
3. تطبیق حسابداری Runqueue و Cgroup
4. تکمیل pick-next، preemption، migration و throttling
5. تکمیل custom slice با بررسی ABI مربوط به fair scheduling
6. ممیزی معنایی، کامپایل و تست runtime

وجود یک نماد یا عبور از grep به‌تنهایی به معنای تکمیل قابلیت نیست. هیچ ادعای بوت یا تست دستگاه بدون اجرای واقعی آن ثبت نمی‌شود.

مرجع upstream: https://github.com/torvalds/linux/tree/v6.18/kernel/sched
