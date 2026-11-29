# Build baselines و سوابق انتشار

## مرجع فعال — 2026-11-30

<badge>ACTIVE BASELINE</badge>

- Kernel: **MEYS V7**
- Kernel release: `4.19.325-MEYS-V7`
- Device: Redmi Note 11S 4G / fleur / MT6781
- Source: Fleux V12 profile, branch `sched-minus-one`
- Source commit: `463c8c356f47c9becb8cefaaffadae906b078a1f`
- GitHub Actions: [run 46319173094](https://github.com/mmm13921/fleur-overclock/actions/runs/46319173094)
- Device status: **boot confirmed by user**.
- New feature: live `/proc/sys/kernel/sched_capacity_margin`, default 1280, writable range 0..4096.
- Build audit: capacity sysctl registration and bounds PASS; `READ_ONCE` live read; no schedutil capacity/frequency reads; independent HMP guard.
- This baseline explicitly supersedes run [46316865185](https://github.com/mmm13921/fleur-overclock/actions/runs/46316865185).

The user confirmed boot on 2026-11-30. Do not claim that every runtime value or every workload has been fully validated unless separately reported. The previous run #99 remains a historical scheduler ABI milestone.

## Historical reference points

| نام | نقش | جزئیات ثبت‌شده |
|---|---|---|
| Build 30 / `meys-projectid-30` | پایهٔ Project ID | HMP/EAS/Hybrid selector؛ HMP default؛ F2FS Project ID backport از Xiaomi sea-t-oss 4.19.191 |
| Build 38 / `meys-projectid-30-eevdf-modem-38` | انتشار مهم و مرجع میانی | حفظ Build 30 filesystem/F2FS/Project ID؛ EEVDF semantic layer اولیه؛ DPMAIF PM guard |
| Build 49 / `scheduler-hmp-eas-hybrid-49` | انتشار MEYS VX V15 | Fleux V11، Linux 4.19.325، AnyKernel3؛ HMP/EAS/Hybrid |
| Build 62 | baseline تاریخی کاربر | patch stack پایدارتر؛ حفظ برای ردیابی تغییرات بعدی |
| Build 100/101 | WALT checkpoints | WALT integration و عیب‌یابی frequency behavior |
| Build 116 | WALT frequency fix milestone | کاربر گزارش کرد مشکل فرکانس WALT رفع شده است |
| Run 46316865185 / prior #99 | scheduler ABI milestone | callback buffer ABI repair؛ قبلاً baseline و اکنون superseded |
| Run 46319173094 | **baseline فعال فعلی** | runtime capacity margin sysctl؛ boot-confirmed |

## نکات تاریخی مهم

- Build 30 مرجع تاریخی Project ID/F2FS است؛ آن را به‌عنوان baseline فعال فعلی معرفی نکن.
- Build 38 release notes صریحاً می‌گوید EEVDF `DELAY_DEQUEUE` و `DELAY_ZERO` هنوز وجود نداشتند؛ پس آن build «پورت کامل EEVDF 6.18» نیست.
- Build 38 DPMAIF change یک PM safety guard است، نه full modem driver port.
- Android 13 MediaProvider bridge یک asset جداگانه است و داخل kernel ZIP نیست.
- Build 48 و Build 49 مشکل app-data را حل نکردند.
- Build 49 release قبلی را با storage fix اشتباه نگیر؛ storage fix اثبات نشده است.
- Build 14 با SHA `3db23a1ab1f880e436e8daad8a8a440426b229fb` در سوابق به‌عنوان EEVDF build موفق و AnyKernel3 package موفق گزارش شده؛ اجرای انتشار جدیدتر Build 14 شکست خورد.
- Run #1 در شاخهٔ `meys-eevdf-baseline-test` با commit کوتاه‌شدهٔ `8db50399b2` لغو شد؛ compile و AnyKernel artifact نهایی تأیید نشد.
- EEVDF branches و builds مختلف ممکن است patchها یا auditهای ناقص داشته باشند؛ نام branch به‌تنهایی evidence پیاده‌سازی نیست.

## قواعد baseline

- فقط buildی که کاربر صریحاً stable اعلام کند جایگزین baseline قبلی می‌شود.
- پس از اعلام صریح کاربر مبنی بر بوت موفق، baseline را ارتقا بده؛ سابقهٔ قبلی را پاک نکن.
- build CI-green بدون boot confirmation baseline نیست.
- baseline فعال فعلی run 46319173094 است؛ تا زمانی که کاربر تغییر دیگری اعلام نکرده، تمام patchها و buildهای بعدی باید از همین مبنا مشتق شوند.
- برای هر تغییر: commit + experimental build + گزارش کامل الزامی است.

## Release references

- Build 30: https://github.com/mmm13921/fleur-overclock/releases/tag/meys-projectid-30
- Build 38: https://github.com/mmm13921/fleur-overclock/releases/tag/meys-projectid-30-eevdf-modem-38
- Build 49: https://github.com/mmm13921/fleur-overclock/releases/tag/scheduler-hmp-eas-hybrid-49
- همهٔ Releaseها: https://github.com/mmm13921/fleur-overclock/releases
