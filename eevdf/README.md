# EEVDF — Linux 6.18 completion port for Fleux V12

این شاخه برای تکمیل EEVDF موجود در Fleux V12 است؛ نه جایگزینی scheduler از صفر.

## مبنای ثابت
- Build پایه: `46297850616`
- Branch پایه: `mdm`
- Commit پایه: `a85e97680870642a0a855c4f73b6477ba1051cb0`
- Fleux V12: `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9`
- شاخه کاری: `E6.18`
- خروجی آزمایشی هدف: `MEYS-1` — Build 1

شاخه `mdm` دست‌نخورده می‌ماند و تغییرات EAS/MDM در شاخه کاری حفظ می‌شوند. تاریخچه قبلی `E6.18` نیز در `E6.18-old-base` نگهداری شده است.

## آنچه پورت شده است

### هسته EEVDF
- حفظ `avg_vruntime`، eligibility، virtual deadline و augmented RB-tree موجود.
- تکمیل لایه‌های EEVDF 6.18 شامل min-vruntime/min-slice augmentation، protected slice، preemption و custom slice.
- افزودن featureهای `DELAY_DEQUEUE` و `DELAY_ZERO`.

### چرخه کامل Delayed Dequeue
- افزودن `sched_delayed` به task و group sched_entityها.
- تبدیل قرارداد dequeue به نتیجهٔ bool و جداکردن `block_task()` از `__block_task()`؛ task فقط پس از dequeue واقعی از runqueue خارج می‌شود.
- نگه‌داشتن entityهای delayed در EEVDF timeline، با حذف آن‌ها در زمان eligibility.
- پشتیبانی از delayed group entityها و پاک‌سازی سلسله‌مراتبی parentها.
- بازفعال‌سازی task و ancestor groupها در wakeup، از مسیر remote و local.
- حفظ state در migration و جابه‌جایی cgroup، بدون انتقال اشتباه accounting.
- رعایت مرزهای CFS bandwidth/throttling، PELT، `h_nr_running`، `nr_running`، util-est، schedtune و MTK HMP accounting.
- جلوگیری از preemption توسط task delayed و اعمال `DELAY_ZERO` در transitionهای مربوط.

این پورت، قراردادهای شمارندهٔ Linux 6.18 را کورکورانه روی 4.19 کپی نمی‌کند؛ حسابداری قدیمی Fleux و hookهای MTK/EAS حفظ و با state delayed تطبیق داده شده‌اند.

## اعتبارسنجی

- ممیزی ساختاری و اجرای patcher: موفق در run شمارهٔ 66 تا مرحلهٔ ممیزی کامل؛ خود ممیزی کامل به علت خطای ورودی audit script متوقف شد و اصلاح شده است.
- کامپایل کرنل: هنوز تأیید نشده است.
- تست runtime scheduler: انجام نشده است.
- تست بوت روی Redmi Note 11S 4G: انجام نشده است.

عبور از ممیزی منبع یا کامپایل، اثبات صحت runtime و boot نیست. هیچ ادعای تست دستگاه بدون اجرای واقعی آن ثبت نمی‌شود.

## فایل‌ها
- `patches/0001-eevdf-core-618.py`: لایهٔ پایه EEVDF.
- `patches/0002-delayed-dequeue-618.py`: state machine و lifecycle مربوط به Delayed Dequeue.
- `audit_eevdf_618.py`: ممیزی اتصال مسیرها و invariantهای ساختاری.
- `baseline-audit.md`: وضعیت EEVDF پایه Fleux V12.
- `delayed-dequeue-port-map.md`: تطبیق مسیرهای upstream با قراردادهای 4.19.

Upstream references:
- https://docs.kernel.org/scheduler/sched-eevdf.html
- https://github.com/torvalds/linux/tree/v6.18/kernel/sched
