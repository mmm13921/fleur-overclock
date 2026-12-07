# وضعیت جاری دانش پروژه — 2026-12-02

نامزد فعلی MEYS V7.3: run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، شاخه `fs-4.14-port`، commit `f6e4a834310f2dd0f7a9164b3f3aa50246b57cdf`. آخرین بررسی: کامپایل در حال اجرا؛ artifact/release/boot تأیید نشده. Capacity monitor درخواست شده اما محتویات خروجی باید پس از اتمام run بررسی شود. baseline بوت‌تأییدشده Build 132 جدا حفظ می‌شود. گزارش: [V7.3 run record](builds/MEYS-V7.3-run-46765745472.md) و [وضعیت جامع](current-state.md).

---

# Kernel Project Knowledge Base

این پوشه مرجع مرکزی و دائمی دانش پروژه MEYS VX برای Redmi Note 11S 4G / fleur است. تاریخچه از شروع پروژه، تصمیم‌ها، baselineها، patchها، باگ‌های مودم و دیتای برنامه‌ها، HMP/EAS، EEVDF، فایل‌سیستم، DTB، عملکرد و تمام خطاهای شناخته‌شده باید اینجا نگهداری شود.

## مرجع قطعی وضعیت فعلی

**ابتدا [وضعیت فعلی و دانش جامع پروژه](current-state.md) را بخوان.** این سند مرجع baseline، patchها، عیب‌یابی‌ها و تست‌های باز است.

- **آخرین مبنای scheduler با بوت تأییدشده:** Build 132، branch `little-pair-load`، run [46352247078](https://github.com/mmm13921/fleur-overclock/actions/runs/46352247078)، commit `92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`.
- **کاندیدای اصلاحی فعلی:** Build 156، run [46362084329](https://github.com/mmm13921/fleur-overclock/actions/runs/46362084329)، commit `f6b2362b006345fce5559fab00df05ba1ad761a7). آخرین وضعیت بررسی‌شده: pending؛ ZIP هنوز تأیید نشده.
- **علت قطعی کارنکردن BIG:** جدول OPP سطح 0 در Fleux V12 سقف BIG برابر 2050000 kHz دارد؛ شرط قدیمی 2055000 kHz غیرقابل‌دستیابی بود. کد جدید شرط را به 2050000 کاهش می‌دهد و فرکانس CPU6 را به‌صورت زنده می‌خواند.
- **اصلاح LITTLE:** انتخاب اولیه بر اساس بیشترین PELT نرمال‌شده، جلوگیری از HMP idle-pull روی هسته‌های قفل‌شده و انتخاب fallback از میان هسته‌های مجاز با بیشترین بار.
- **مستندات scheduler:** [core-pair/README.md](../core-pair/README.md) و [Build 150 record](../core-pair/build-150-record.md).
- Build 132 تا زمان تأیید بوت و رفتار Build 156 مبنای بازگشت باقی می‌ماند.


## قانون اصلی قبل از هر تغییر یا بیلد

**ابتدا [چک‌لیست اجباری پیش از بیلد](preflight.md) را بخوان.** سپس اسناد حوزه‌ای را مرور کن، خطاهای قبلی را جست‌وجو کن و source ref/commit واقعی را بررسی کن. هیچ patch یا workflow را صرفاً برای سبز شدن CI تکرار یا حدس نزن.

## قوانین غیرقابل‌چشم‌پوشی

- هر بیلد، حتی موفق، باید گزارش مستقل در `builds/` داشته باشد.
- هر خطا باید با run ID، URL، branch، commit SHA، workflow/job/step، اولین خطای واقعی، علت ریشه‌ای، فایل و commit اصلاح و نتیجهٔ rerun ثبت شود.
- وضعیت‌های source audit، patch generation، compile، AnyKernel packaging، artifact upload، boot و تست واقعی دستگاه جدا هستند.
- موفقیت audit یا compile به معنی ZIP سالم، بوت، پایداری مودم یا سلامت داده نیست.
- پیش از استفاده از symbol/field/enum جدید در backport، وجود و امضای آن را در سورس مقصد بررسی کن.
- patcher باید هم از نظر anchor و هم از نظر فایل C نهایی inspect شود؛ substring در comment، تعریف واقعی function/macro نیست.
- تغییرات modem، storage، scheduler، DTB و performance تا جای ممکن مستقل و قابل rollback باشند.
- برای storage، حفظ user data، FBE/fscrypt، inline crypto، F2FS و deletion fix الزامی است؛ هیچ format، wipe یا پاک‌سازی داده انجام نشود.
- workaround اپ (مانند reinstall) را fix کرنل ثبت نکن.
- هر ادعای تأییدنشده را با «نامشخص/تأییدنشده» برچسب بزن.
- baseline فقط با اعلام صریح کاربر مبنی بر stable شدن تغییر می‌کند؛ بیلد آزمایشی، ناموفق یا صرفاً CI-green مبنا را عوض نمی‌کند.
- مبنای سورس کارهای آینده Fleux V12 است؛ workflowهایی که هنوز V11 می‌گیرند باید پیش از اجرا اصلاح یا صریحاً به‌عنوان V11 ثبت شوند.
- Credits در release/readme باید عبارت Based on Fleux و لینک https://github.com/daliboss/Fleux را حفظ کند.
- پس از هر patch/change باید Git commit و build آزمایشی ارائه شود؛ تغییر بدون commit یا بدون build رها نشود.

## مرجع پروژه و baseline

- مخزن: https://github.com/mmm13921/fleur-overclock
- دستگاه: Redmi Note 11S 4G / `fleur` / MT6781 / Helio G96
- **Baseline تأییدشدهٔ scheduler:** Build 132، run 46352247078، commit `92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`.
- **کاندیدای جدید:** Build 150، run 46358853561؛ CI موفق، بوت دستگاه تأییدنشده.
- Build 30، 38، 49 و 116 همچنان نقاط تاریخی مهم‌اند؛ آن‌ها را حذف یا با baseline فعلی اشتباه نکن.
- سورس توسعهٔ بعدی: Fleux V12، مگر درخواست صریح دیگر.

## راهنمای اسناد

| سند | موضوع |
|---|---|
| [وضعیت فعلی و دانش جامع](current-state.md) | baseline فعال، patch stack، همهٔ حوزه‌ها و تست‌های باز |
| [تاریخچه جامع](history.md) | مسیر پروژه و تصمیم‌های مهم |
| [دستگاه و پلتفرم](device-platform.md) | مشخصات fleur، DTB، CPU/GPU و سازگاری |
| [Boot و AnyKernel](boot-anykernel.md) | boot image، DTB، خطای Unsupported device و انتشار ZIP |
| [Build baselines](build-baselines.md) | baselineهای تاریخی و فعال |
| [مودم و DPMAIF](modem-dpmaif.md) | مرجع رسمی 4.14.186، DPMAIF، PM و تست رادیو |
| [باگ داده و storage](storage-data.md) | Telegram، Recorder، FUSE، F2FS، Project ID و MediaProvider |
| [Screen Recorder EACCES](screenrecorder-eacces.md) | شکست open فایل موقت MediaStore و بررسی FUSE/مجوزها |
| [HMP/EAS/Hybrid](hmp-scheduler.md) | selector، topology و تنظیمات scheduler |
| [Performance و Touch/GPU](performance-touch-gpu.md) | COD، لمس، فرکانس‌ها، VM و app retention |
| [EEVDF 6.18](builds/eevdf-618.md) | بک‌پورت، خطاهای compile و بررسی معنایی |
| [Scheduler sysctl repair](builds/scheduler-sysctl-repair-2026-11-30.md) | اصلاح نوع داده، محدودیت‌ها و ABI callback |
| [CPU capacity margin](builds/cpu-capacity-margin-sysctl.md) | sysctl زنده و استقلال HMP/schedutil |
| [Build 46319173094](builds/build-46319173094.md) | گزارش بیلد مبنای فعلی و بوت تأییدشده |
| [خطاهای CI](builds/known-ci-failures.md) | خطاهای عمومی workflow/build |
| [فهرست خطاهای بیلد](builds/build-failures-index.md) | index خطاهای شناخته‌شده و root causeها |
| [Preflight](preflight.md) | روند اجباری قبل از هر build و جلوگیری از تکرار خطا |

## قالب گزارش هر بیلد

`builds/build-<id>.md` باید شامل baseline/source ref، هدف، تغییرات و commitها، workflow/run IDs، نتایج مستقل audit/compile/package/artifact، خطاها و root cause، fix/rerun، تست دستگاه و باگ‌های باز باشد.

## وضعیت آرشیو

این دانش از گفتگوها، release notes، branch names و سوابق قابل بازیابی GitHub گردآوری شده است. هر جا log کامل یا commit دقیق موجود نبوده، مورد به‌عنوان گزارش تاریخی یا علت نامشخص ثبت می‌شود. branch-dump فعلی فقط inventory متادیتا است، نه نسخهٔ کامل patchهای تمام branchها. این آرشیو باید در هر بیلد جدید به‌روزرسانی شود.


## MEYS Virtual Core — 2026-12-06

- **مرجع کامل مدل ۱۶ شناسهٔ مجازی:** [virtual-core/README.md](../virtual-core/README.md)
- نگاشت CPU0/1 تا CPU14/15: [architecture](../virtual-core/architecture.md)
- وضعیت procfs/sysfs/cpuset/cpufreq و مرزهای ایمنی: [interface coverage](../virtual-core/interfaces.md)
- commitها و runهای #335/#339: [build history](../virtual-core/build-history.md)
- دستورات بررسی و تست دستگاه: [validation](../virtual-core/validation.md)
- patcher اجرایی: [`scripts/apply_virtual_cores.py`](../scripts/apply_virtual_cores.py)

Build #339 در آخرین بررسی هنوز در حال کامپایل بود؛ این موضوع در اسناد جدید ثبت شده و نباید به‌عنوان بیلد موفق یا artifact آماده گزارش شود.


## MEYS V7.9 BPF / V8.0 — 2026-12-07

- [BPF implementation archive](../BPF/README.md)
- Successful BPF build: [run 47862582480](https://github.com/mmm13921/fleur-overclock/actions/runs/47862582480), commit `67e2b37ae73fb5ead84d37d1899e92124d22c2c8`.
- Fresh V8.0 build branch: `feature/meys-v8.0-bpf`; [workflow](../.github/workflows/build-meys-v8.0.yml).
- Kernel-side audit passed; Android runtime and device boot remain unverified.


## MEYS VSMT — 2026-12-07

- [VSMT design and status](../VSMT/README.md): scheduler-level software lanes, not hardware SMT.
- [Architecture and capacity invariant](../VSMT/architecture.md).
- [Proposed controls](../VSMT/interfaces.md): `sched_vsmt_enable` and `sched_vsmt_nr`; neither is implemented/verified on main.
- [Scheduler integration matrix](../VSMT/integration.md): CFS/EEVDF, wakeup, migration, WALT, HMP/EAS, RT/DL and hotplug.
- [Validation gates](../VSMT/validation.md).
- This documentation commit does not implement kernel code, register a patcher/workflow, or claim a build/runtime result.
