# Mandatory Build Preflight — جلوگیری از تکرار خطا

این سند قبل از **هر** بیلد و هر backport باید خوانده و تیک‌خورده شود. هدف آن جلوگیری از تکرار خطاهای شناخته‌شده و حفظ تغییرات تأییدشده است.

## 1. تثبیت baseline و سورس

- [ ] baseline فعال را از [current-state.md](current-state.md) و [build-baselines.md](build-baselines.md) بخوان؛ اکنون run **46319173094** با source commit `463c8c356f47c9becb8cefaaffadae906b078a1f` است.
- [ ] این baseline توسط کاربر boot-confirmed شده است؛ run #99 / 46316865185 فقط سابقهٔ قبلی است.
- [ ] برای کارهای آینده از Fleux V12 استفاده کن. اگر workflow هنوز V11 را clone می‌کند، قبل از build آن را اصلاح کن یا mismatch را آشکارا گزارش کن.
- [ ] branch، commit SHA، tag، kernel version و source URL را ثبت کن.
- [ ] تغییرات را نسبت به baseline پایدار مقایسه کن؛ فایل‌ها/patchهای تأییدشده را بی‌دلیل overwrite یا حذف نکن.
- [ ] پیش از ایجاد workflow جدید، workflowهای موجود را بررسی کن؛ jobهای تکراری نساز و فقط یک مسیر build مرجع نگه دار.

## 2. جست‌وجوی دانش پیشین

- [ ] `knowledge/current-state.md` را بخوان؛ سپس `knowledge/builds/build-failures-index.md` و `known-ci-failures.md` را بخوان.
- [ ] اگر EEVDF تغییر می‌کند، `knowledge/builds/eevdf-618.md` و تمام patcher/auditهای مربوط را بخوان.
- [ ] اگر modem/DPMAIF تغییر می‌کند، `knowledge/modem-dpmaif.md` را بخوان.
- [ ] اگر app data/storage/FUSE/F2FS تغییر می‌کند، `knowledge/storage-data.md` را بخوان.
- [ ] اگر HMP/EAS/Hybrid تغییر می‌کند، `knowledge/hmp-scheduler.md` را بخوان.
- [ ] اگر boot/DTB/AnyKernel تغییر می‌کند، `knowledge/boot-anykernel.md` را بخوان.

## 3. قوانین backport و patcher

- [ ] هر symbol، struct field، enum، callback و helper را در **سورس مقصد** پیدا کن؛ وجود آن در Linux 6.18 یا سورس upstream به‌تنهایی کافی نیست.
- [ ] ترتیب declaration/definition و prototypeها را کنترل کن.
- [ ] هیچ API نسخهٔ جدید را بدون adapter/compat layer به کرنل 4.19 وارد نکن.
- [ ] patcher باید fail-fast باشد: تعداد anchorهای مورد انتظار را دقیق assert کند و در صورت نبودن/تکرار anchor متوقف شود.
- [ ] جست‌وجوی substring داخل comment را به‌عنوان وجود macro/function/guard نپذیر.
- [ ] پس از patch، فایل C/headers تولیدشده را بازبینی کن؛ صرف موفقیت Python یا static audit کافی نیست.
- [ ] patcher و audit باید دقیقاً یک رفتار/guard را assert کنند؛ assertionهای قدیمی را بعد از تغییر patcher اصلاح کن.
- [ ] از حذف guard، خاموش‌کردن warning یا تغییر بی‌ضابطهٔ منطق برای سبز شدن CI خودداری کن.

## 4. حوزه‌های حساس

### Modem / DPMAIF
- DPMAIF syscore PM guard را با full modem 4.14 port اشتباه نگیر.
- سورس مرجع رسمی fleur 4.14.186، ECCCI/MD6295/MD1/C2K و وابستگی‌های IRQ/clock/regulator/IOMMU/PM را قبل از هر port کامل بررسی کن.
- تغییر مودم باید مستقل باشد و تست SIM registration، تماس، SMS، mobile data، airplane toggle، suspend/resume و reboot داشته باشد.

### App data / storage
- هیچ format/wipe/data cleanup انجام نده.
- FBE/fscrypt، inline crypto، F2FS، FUSE و deletion fix را حفظ کن.
- Telegram reinstall شدن را fix کرنل تلقی نکن؛ Recorder و MediaProvider را جداگانه بررسی کن.
- مسیر private app data را از emulated storage/FUSE و MediaStore جدا کن.
- FUSE 4.19 را بدون بررسی کامل قابلیت‌ها با درخت 4.14 جایگزین نکن.
- کاربر ترجیح داده در کارهای نامرتبط scheduler به filesystem دست زده نشود.

### HMP / EAS / EEVDF
- HMP/EAS/Hybrid را از EEVDF semantic changes جدا نگه دار.
- `sched_capacity_margin` فقط به EAS/MTK fits_capacity مربوط است؛ HMP guard مستقل `HMP_CAPACITY_MARGIN=1280` است و schedutil frequency از آن استفاده نمی‌کند.
- در EEVDF delayed dequeue، rb-tree membership، rq locking، migration, wakeup, entity lifetime، cgroup, PELT/PSI، IOWAIT، throttling، task exit، policy change و CPU hotplug را بررسی کن.
- Compile success به معنی scheduler correctness نیست.

### Boot / AnyKernel
- DTB را در محل صحیح boot image/header قرار بده؛ کورکورانه به Image.gz-dtb append نکن.
- ramdisk، cmdline، AVB و header را ناخواسته تغییر نده.
- device props واقعی ROM و whitelist AnyKernel را تطبیق بده؛ خطای شناخته‌شده `Unsupported device Aborting` را دوباره ایجاد نکن.

## 5. ترتیب مراحل CI و gateها

1. Source checkout و ثبت SHA.
2. Preflight source/config.
3. Patch generation و fail-fast anchor checks.
4. Static audit روی source واقعی تولیدشده.
5. Syntax/build compile کامل.
6. Kernel image/DTB validation.
7. AnyKernel3 packaging و device detection validation.
8. ZIP integrity + artifact existence + checksum.
9. Release فقط پس از موفقیت مراحل لازم و با وضعیت تست صادقانه.
10. تست واقعی دستگاه: boot، radio/data، storage/app data، scheduler/performance، thermal.

هر مرحله status مستقل داشته باشد: `PASS`, `FAIL`, `SKIPPED`, `NOT TESTED`. هیچ مرحله‌ای را با نتیجهٔ مرحلهٔ دیگر جایگزین نکن.

## 6. ثبت خطا و جلوگیری از تکرار

برای هر خطا فوراً یک گزارش در `knowledge/builds/build-<run-id>.md` یا گزارش جلسه ایجاد کن و index را به‌روز کن:

- Date/time:
- Workflow / job / step:
- Run ID + URL:
- Branch + commit SHA:
- Source baseline/version:
- First real error (log excerpt):
- Root cause: confirmed / probable / unknown:
- Affected file(s):
- Fix commit + exact change:
- Rerun IDs and outcomes:
- Compile / package / artifact / boot / device-test status:
- Regression risk and prevention rule:

اگر علت هنوز مشخص نیست، آن را حدس نزن. لاگ کامل را دریافت کن، اولین خطای واقعی را پیدا کن و تا آن زمان فقط «علت نامشخص» ثبت کن.

## 7. پایان هر بیلد

- [ ] گزارش build کامل شد.
- [ ] خطاهای جدید به failure index اضافه شدند.
- [ ] درس جدید به سند حوزه‌ای مربوطه اضافه شد.
- [ ] نتیجهٔ موفق/ناموفق و تست دستگاه جداگانه ثبت شد.
- [ ] هیچ تغییر آزمایشی به‌عنوان stable ثبت نشد.
- [ ] هر تغییر commit شده و برای آن build آزمایشی ارائه شده است.

## وضعیت ref upstream در 2026-11-24

بررسی مستقیم GitLab پروژهٔ رسمی `daliboss/fleux` نشان داد آخرین tag منتشرشده `v11` با commit `e2d900276a445fc9e31592c80df89a6f5e24175d` است و branch پیش‌فرض `lineage-24.0` نیز به همان commit اشاره می‌کند. tag یا branch قابل مشاهده‌ای با نام `v12` وجود ندارد. بنابراین workflowهایی که `SOURCE_REF: v11` دارند، V12 محسوب نمی‌شوند. تا وقتی ref واقعی V12 در upstream قابل resolve نباشد، آن را جعل نکن و بدون تأیید کاربر به V11 downgrade نکن.


## V7.3 release checks — 2026-12-02
- Confirm run 46765745472 and head SHA `f6e4a834310f2dd0f7a9164b3f3aa50246b57cdf` on `fs-4.14-port`.
- Verify manifest kernel string `4.19.325-MEYS-V7.3`, source pin `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9`, and profile.
- Inspect generated audits; declared patches are not equivalent to passing audits.
- Verify AnyKernel3 ZIP integrity and checksum.
- Inspect actual artifact for the Capacity monitor; record exact filename, source, fields, invocation and ZIP inclusion. Do not invent a path or assume it is included.
- Confirm GitHub Release `meys-v7.3` contains ZIP and SHA-256.
- Keep compile/package/release/boot/runtime/modem/storage results separate. Promote only after explicit user boot/behavior confirmation.
- Preserve the V7.3 kernel name for subsequent builds unless the user changes it.


## Virtual Core preflight — 2026-12-06

- [ ] پیش از هر تغییر virtual-core، [مستند معماری](../virtual-core/architecture.md)، [پوشش رابط‌ها](../virtual-core/interfaces.md) و [تست دستگاه](../virtual-core/validation.md) را بخوان.
- [ ] `CONFIG_NR_CPUS=16` را فقط compile-time capacity بدان؛ این تنظیم به‌تنهایی CPU devices یا online CPUs ایجاد نمی‌کند.
- [ ] هر دو alias را به یک physical CPU نگاشت کن؛ هیچ ادعای parallelism یا SMT مطرح نکن.
- [ ] aggregate `/proc/stat` را دوباره‌حساب یا دوبرابر نکن؛ فقط ردیف‌های per-CPU مجازی هستند.
- [ ] بار نمایشی را با فرمول `min(total, 2 × busy)` محدود کن و مقدار idle را طوری تنظیم کن که مجموع ردیف ثابت بماند.
- [ ] maskهای واقعی `cpu_possible/present/online/active` را برای CPU8–15 دستکاری نکن.
- [ ] cpuset/affinity write path را بدون ترجمهٔ دقیق virtual-to-physical تغییر نده.
- [ ] نتیجهٔ CI، ZIP integrity، بوت و runtime app visibility را جداگانه ثبت کن.


## VSMT preflight — 2026-12-07

- [ ] Read [VSMT overview](../VSMT/README.md), [architecture](../VSMT/architecture.md), [integration matrix](../VSMT/integration.md) and [validation plan](../VSMT/validation.md).
- [ ] Treat VSMT as scheduler metadata/placement policy over eight physical CPUs, never as hardware SMT or extra CPU capacity.
- [ ] Keep physical CPU masks, topology, cpufreq policies and capacity accounting unchanged.
- [ ] Verify the exact Fleux V12 scheduler structures, callbacks and locking before adding any hook; do not guess anchors or transplant newer-kernel APIs.
- [ ] Define and validate the ABI, defaults and bounds for `sched_vsmt_enable` and `sched_vsmt_nr`; avoid collisions with Virtual Core's `sched_vcore_enable` and `sched_nr_cpu`.
- [ ] Preserve CFS/EEVDF, PELT/WALT, HMP/EAS, RT/DL, affinity/cpuset, hotplug and isolation invariants.
- [ ] Add fail-fast patcher + matching source audit + isolated experimental workflow; commit every change and run a new Actions build.
- [ ] Record source audit, compile, package, artifact, boot and runtime validation independently. Documentation-only status must never be reported as implementation.
