# MEYS Virtual Core — مستند مرجع

وضعیت: آزمایشی؛ هدف نمایش ۱۶ شناسهٔ مجازی روی ۸ هستهٔ فیزیکی MT6781 است. این طرح ۱۶ هستهٔ سخت‌افزاری یا ۱۶ مسیر اجرای مستقل ایجاد نمی‌کند.

> **مرزبندی مهم:** Virtual Core صرفاً نمایش/حسابداری شناسه‌های مجازی را پوشش می‌دهد. این قابلیت، VSMT یا پیاده‌سازی Scheduler نیست. طرح مستقل VSMT در [VSMT/](../VSMT/README.md) مستند شده و هنوز پیاده‌سازی/اعتبارسنجی نشده است.

## نگاشت موردنظر

| شناسه‌های مجازی | هستهٔ فیزیکی | خوشه |
|---|---:|---|
| CPU0, CPU1 | CPU0 | LITTLE / Cortex-A55 |
| CPU2, CPU3 | CPU1 | LITTLE / Cortex-A55 |
| CPU4, CPU5 | CPU2 | LITTLE / Cortex-A55 |
| CPU6, CPU7 | CPU3 | LITTLE / Cortex-A55 |
| CPU8, CPU9 | CPU4 | LITTLE / Cortex-A55 |
| CPU10, CPU11 | CPU5 | LITTLE / Cortex-A55 |
| CPU12, CPU13 | CPU6 | BIG / Cortex-A76 |
| CPU14, CPU15 | CPU7 | BIG / Cortex-A76 |

هر جفت فقط دو شناسه برای یک هستهٔ فیزیکی است؛ SMT واقعی نیست و دو جریان دستور مستقل اجرا نمی‌کند.

## وضعیت فنی فعلی

- CONFIG_NR_CPUS=16 فقط سقف ساختاری آرایه‌ها و maskها را افزایش می‌دهد؛ CPU جدید راه‌اندازی نمی‌کند.
- patcher آزمایشی شامل تکرار داده‌های procfs است؛ نگاشت نهایی جفت‌ها و نمایش آن در اپ‌ها نیازمند تست runtime است.
- منطق آزمایشی /proc/stat بار busy هر ردیف مجازی را دو برابر و در ۱۰۰٪ محدود می‌کند؛ این فقط گزارش‌دهی است.
- sched_nr_cpu مقدار پیش‌فرض ۱۶ و محدودهٔ ۸ تا ۱۰۲۴ دارد؛ در وضعیت فعلی نباید آن را تعداد CPU واقعی یا کنترل مهاجرت Scheduler دانست.
- sched_vcore_enable رزرو شده است؛ اتصال آن به الگوریتم Scheduler هنوز با سورس دقیق و تست معتبر اثبات نشده.
- Build #18 به علت anchor نامنطبق در fair.c قبل از کامپایل متوقف شد. hook حدسی حذف شده و build تازه لازم است.

## مرزهای ایمنی

CPUهای واقعی دستگاه همچنان ۰ تا ۷ هستند: CPU0–5 از نوع A55 و CPU6–7 از نوع A76. sched_domain، affinity، cpuset، hotplug، ظرفیت و cpufreq باید بر اساس همین هشت CPU فیزیکی بمانند. بیت‌های مجازی ۸ تا ۱۵ نباید به maskهای واقعی possible/present/online/active اضافه شوند.

برخی برنامه‌های اندروید sysfs، cpufreq یا رابط‌های vendor را می‌خوانند؛ بنابراین نمایش ۱۶ شناسه در procfs تضمین نمی‌کند همهٔ اپ‌ها ۱۶ هسته نشان دهند.

## کنترل‌ها

    cat /proc/sys/kernel/sched_nr_cpu
    echo 16 > /proc/sys/kernel/sched_nr_cpu
    cat /proc/sys/kernel/sched_vcore_enable
    echo 1 > /proc/sys/kernel/sched_vcore_enable

تا زمان پیاده‌سازی و اثبات مسیر Scheduler، تغییر sched_vcore_enable اثر زمان‌بندی تضمین‌شده‌ای ندارد.

## فایل‌های این پوشه

- architecture.md: معماری و نگاشت هدف.
- interfaces.md: وضعیت رابط‌های procfs/sysfs و محدودیت‌ها.
- build-history.md: commitها و شواهد build.
- validation.md: چک‌های لازم روی گوشی.

سخت‌افزار هدف: Redmi Note 11S 4G / fleur / MediaTek MT6781 / Helio G96.
