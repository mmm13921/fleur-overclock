# MEYS Virtual Core — مستند مرجع

وضعیت: آزمایشی؛ هدف، نمایش و حسابداری ۱۶ شناسهٔ مجازی روی ۸ هستهٔ فیزیکی MT6781 است. این طرح **۱۶ هستهٔ سخت‌افزاری یا ۱۶ مسیر اجرای مستقل ایجاد نمی‌کند**.

## نگاشت مورد توافق

| شناسهٔ مجازی | هستهٔ فیزیکی | خوشه |
|---|---:|---|
| CPU0, CPU1 | CPU0 | LITTLE / Cortex-A55 |
| CPU2, CPU3 | CPU1 | LITTLE / Cortex-A55 |
| CPU4, CPU5 | CPU2 | LITTLE / Cortex-A55 |
| CPU6, CPU7 | CPU3 | LITTLE / Cortex-A55 |
| CPU8, CPU9 | CPU4 | LITTLE / Cortex-A55 |
| CPU10, CPU11 | CPU5 | LITTLE / Cortex-A55 |
| CPU12, CPU13 | CPU6 | BIG / Cortex-A76 |
| CPU14, CPU15 | CPU7 | BIG / Cortex-A76 |

در نتیجه ۱۲ شناسهٔ مجازی LITTLE و ۴ شناسهٔ مجازی BIG داریم. هر جفت، alias یک هستهٔ فیزیکی است؛ CPU14 و CPU15 هر دو وضعیت CPU7 واقعی را بازتاب می‌دهند.

## آنچه در patcher فعلی پیاده شده

- افزایش سقف کامپایل cpumask با `CONFIG_NR_CPUS=16`. این فقط ظرفیت آرایه‌ها و maskها را بالا می‌برد؛ CPU واقعی جدید ایجاد نمی‌کند.
- تکرار رکوردهای هسته‌ها در `/proc/cpuinfo` با شناسه‌های ۰ تا ۱۵.
- تکرار ردیف‌های per-CPU در `/proc/stat` با شناسه‌های مجازی.
- تبدیل بار نمایشی هر ردیف مجازی به `min(100%, 2 × بار فیزیکی)`؛ بنابراین بار فیزیکی ۴۰٪ تقریباً ۸۰٪ در هر دو alias نمایش داده می‌شود. خط aggregate در `/proc/stat` دست‌نخورده می‌ماند.
- پارامتر `/proc/sys/kernel/sched_nr_cpu` با مقدار پیش‌فرض ۱۶ و سقف مؤثر ۲۵۶ برای تعداد laneهای مدل scheduler.
- کلید `/proc/sys/kernel/meys_vcore_enable` برای فعال‌سازی اختیاری منطق انتخاب CPU؛ پیش‌فرض خاموش است.

## آنچه هنوز ۱۶تایی نشده

دستگاه همچنان ۸ CPU واقعی دارد. دایرکتوری‌های واقعی `/sys/devices/system/cpu/cpu0..cpu7`، وضعیت online واقعی، cpufreq، topology و maskهای affinity/cpuset همچنان بر اساس همان ۸ CPU هستند. `CONFIG_NR_CPUS=16` به‌تنهایی این رابط‌ها را مجازی نمی‌کند. بنابراین نمی‌توان تضمین کرد CPU-Z یا تمام برنامه‌ها ۱۶ هسته را در همهٔ صفحات نشان دهند.

برای کامل‌کردن لایهٔ نمایشی باید aliasهای sysfs و خواندن/نوشتن maskها جداگانه طراحی و آزمایش شوند. هر نوشتن cpuset یا affinity باید شناسه‌های مجازی را به CPUهای فیزیکی ترجمه کند. **نباید** بیت‌های CPU8 تا CPU15 را مستقیماً در `cpu_possible_mask`، `cpu_present_mask`، `cpu_online_mask` یا `cpu_active_mask` فعال کرد؛ بدون bring-up واقعی per-CPU این کار می‌تواند scheduler، hotplug و ساختارهای per-CPU را ناسازگار کند.

## وضعیت بیلدها

- Build #335، run [47677300372](https://github.com/mmm13921/fleur-overclock/actions/runs/47677300372): CI موفق؛ کاربر بوت موفق را گزارش کرده است. این build شامل تکثیر ردیف‌های `/proc/stat` بود.
- Build #339، run [47679645654](https://github.com/mmm13921/fleur-overclock/actions/runs/47679645654)، commit `f0c9229f13928a1877fd18a039e48df2594af15d`: در آخرین بررسی در مرحلهٔ کامپایل بود؛ package و artifact هنوز آماده نشده بودند.
- بوت Build #335، تأیید کامپایل Build #339 و عملکرد runtime سه سطح شواهد جدا هستند. تا پایان Build #339 و تست گوشی، تغییرات جدید را تأییدشده تلقی نکن.

## فایل‌های این پوشه

- [architecture.md](architecture.md): نگاشت و مدل طراحی.
- [interfaces.md](interfaces.md): وضعیت procfs، sysfs، cpuset و cpufreq.
- [build-history.md](build-history.md): تاریخچهٔ commitها و runها.
- [validation.md](validation.md): تست‌های لازم روی گوشی.
- [patches/apply_virtual_cores.py](patches/apply_virtual_cores.py): نسخهٔ آرشیوی patcher شاخهٔ آزمایشی؛ برای اجرا باید با سورس و workflow همان build تطبیق داده شود.

مبنای سخت‌افزاری: Redmi Note 11S 4G / fleur / MediaTek MT6781 / Helio G96؛ ۶ هستهٔ A55 و ۲ هستهٔ A76.
