# Project history update — 2026-12-25

## Latest confirmed build milestone

- MEYS V9.2 CPU software experiment: [Actions run 51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325), branch `test/meys-v9.2-cpu-software`, commit `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`.
- Compile and AnyKernel3 packaging succeeded with Clang 24 / LLD 24 / ThinLTO.
- Artifact [17859822303](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17859822303) contains `MEYS.V9.2-AnyKernel3.zip`; SHA-256 `5d2755dfe6f17713d6635df1e20389213290d3dbe561cd90b255e3608d93ebf5`.
- The user subsequently confirmed that this exact run/commit booted successfully on Redmi Note 11S (`fleur`) on 2026-12-25; it is now the working V9.2 baseline.
- Previous V9.2 CPU-effective build commit `164230d863b926a826efee162f9d80ee0286ee99` remains an earlier historical boot-confirmed point.

## Repository-wide change inventory

The complete history index and archived Git bundle are linked from the [full change ledger](../ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md). The archived graph snapshot dated 2026-12-20 contains 171 branch refs and 2,740 unique commits. The main branch subsequently gained documentation and workflow commits; the current live branch heads are listed in [current-state.md](current-state.md). The archive snapshot must not be described as containing commits created after 2026-12-20.

## Branch distinction

`MEYS-V9.2`, `test/meys-v9.2-cpu-effective`, `test/meys-v9.2-cpu-software`, and `test/meys-v9.2-arm64-backports` are separate lines. The latest CPU-software run does not automatically include the separate scheduler Kconfig redesign or ARM64 errata branch. A green build on one branch is not evidence that the others build or boot.

---

# تاریخچهٔ جامع پروژه

این فایل نمای کلی مسیر پروژه از کارهای اولیه تا شاخه‌های فعلی است. جزئیات هر حوزه در فایل مستقل آمده است.

## خط زمانی و نقاط مرجع

- **پایه‌های اولیه fleur:** کار روی سورس‌های Xiaomi/Fleux و هدف‌گیری MT6781؛ در تاریخچهٔ قدیمی، سورس رسمی fleur با Linux 4.14.x و Fleux با Linux 4.19.325 دو شاخهٔ متمایز بوده‌اند. این دو را نباید بدون بررسی vendor modules/DTB/ROM با هم مخلوط کرد.
- **Build 30 / `meys-projectid-30`:** مرجع مهم Project ID و F2FS؛ شامل HMP/EAS/Hybrid selector با HMP به‌عنوان حالت پیش‌فرض و پیاده‌سازی native F2FS Project ID برگرفته از Xiaomi sea-t-oss 4.19.191.
- **Build 38 / `meys-projectid-30-eevdf-modem-38`:** انتشار مهم پروژه؛ تغییرات Build 30 در Project ID/F2FS را حفظ کرد و لایهٔ اولیهٔ EEVDF و guard مربوط به MT6781 DPMAIF PM را افزود.
- **Build 49 / `scheduler-hmp-eas-hybrid-49`:** انتشار MEYS VX V15 روی Fleux V11 / Linux 4.19.325؛ AnyKernel3 package و HMP/EAS/Hybrid work. وضعیت release آن «successful build — device testing required» ذکر شده؛ این عبارت به‌تنهایی اثبات تست کامل رادیو/پایداری نیست.
- **شاخه‌های EEVDF 6.18:** چند شاخهٔ آزمایشی برای انتقال تدریجی EEVDF؛ شاخهٔ فعال ثبت‌شده `meys-eevdf-618-porting` است. نسخهٔ ورودی CI در این مسیر Fleux V11 است، درحالی‌که ترجیح ثبت‌شده برای کارهای آتی استفاده از Fleux V12 است.
- **Storage / MediaProvider:** بررسی جداگانهٔ FUSE، F2FS Project ID و Android 13 MediaProvider؛ bridge مربوط به MediaProvider یک patch سمت userspace است، نه بخشی از ZIP کرنل.

## تصمیم‌های لازم‌الاجرا

1. Build 30 را به‌عنوان مرجع پایدار Project ID/F2FS حفظ کن؛ baseline نهایی فقط با اعلام صریح کاربر تغییر می‌کند.
2. سورس پایهٔ کارهای آینده Fleux V12 باشد، مگر درخواست صریح دیگر؛ هر workflow که هنوز V11 می‌گیرد باید این موضوع را آشکارا گزارش کند.
3. هر تغییر مودم، فایل‌سیستم، scheduler یا DTB باید مستقل و قابل ردیابی باشد.
4. ادعای «بیلد موفق»، «فلش‌شدنی»، «بوت‌شده» و «تست‌شده روی دستگاه» را از هم جدا کن.
5. برای تغییرات مرتبط با داده، FBE/fscrypt، inline crypto، F2FS، FUSE و Project ID، حفظ دادهٔ کاربر اولویت اجباری است؛ هرگز فرمت یا پاک‌سازی داده انجام نده.
6. برای هر release نام کوتاه مانند `meys-patched` و توضیح کوتاه ترجیح داده شده؛ در Credits عبارت Based on Fleux و لینک منبع حفظ شود.

## منابع و نقاط بازیابی

- Build 30: https://github.com/mmm13921/fleur-overclock/releases/tag/meys-projectid-30
- Build 38: https://github.com/mmm13921/fleur-overclock/releases/tag/meys-projectid-30-eevdf-modem-38
- Build 49: https://github.com/mmm13921/fleur-overclock/releases/tag/scheduler-hmp-eas-hybrid-49
- همهٔ Releaseها: https://github.com/mmm13921/fleur-overclock/releases
- شاخه‌ها: https://github.com/mmm13921/fleur-overclock/branches
- Fleux upstream: https://github.com/daliboss/Fleux
- Xiaomi kernel sources: https://github.com/MiCode/Xiaomi_Kernel_OpenSource

## تکمیل تاریخچه از گفتگوهای قدیمی‌تر تا 2026-11-23

### شاخه‌های اولیه و سورس‌ها
- پروژه بین سورس رسمی Xiaomi fleur با Linux 4.14.x و Fleux با Linux 4.19.325 حرکت کرده است. این دو درخت API، driver integration و DTB یکسان ندارند؛ cherry-pick یا جایگزینی driver باید موردی باشد.
- هدف نام محصول MEYS VX است. کاربر محیط توسعهٔ بدون PC محلی را گزارش کرده؛ workflowهای GitHub Actions و خروجی AnyKernel3 باید قابل استفاده باشند.
- ترجیح نهایی کاربر برای کارهای آینده: Fleux V12. هر workflow قدیمی که V11 یا source قدیمی‌تر را می‌گیرد باید پیش از build مشخص و اصلاح شود.

### مودم و آنتن‌دهی
- در 2026-11-22 کاربر خواست مسیر modem/radio از سورس رسمی fleur 4.14.186 بررسی و با Fleux تطبیق داده شود تا آنتن‌دهی قطع نشود.
- شاخهٔ پژوهشی `meys-vx-modem-4.14-port` و اسناد `modem/README.md`، `modem/fleur-4.14-reference.config`، `modem/PORT_STATUS.md` در سوابق ذکر شده‌اند؛ مرجع شامل ECCCI، MD6295، MD1 و C2K بوده است.
- به علت نبود سورس کامل/وابستگی‌های لازم در آن مرحله، full driver port و ZIP اصلاح‌شده تولید نشدند. اجرای جمع‌آوری log در MT Manager با `Bad system call` شکست خورد؛ علت محیط اجرا نامشخص ماند.
- پورت کورکورانهٔ DPMAIF 4.14 به مسیر syscore در Fleux 4.19 رد شد؛ ساختار PM این دو نسخه لزوماً یکسان نیست.

### Storage و دادهٔ برنامه‌ها
- Build 48 مشکل storage را حل نکرد. در سوابق، FUSE 4.14 در آن build پورت نشده بود؛ HMP V2 باید دست‌نخورده می‌ماند.
- Build 49 نیز باگ app-data را رفع نکرد. کاربر گفت Telegram پس از uninstall/reinstall درست شد، ولی Recorder و برخی برنامه‌ها همچنان مشکل داشتند. این reinstall فقط workaround برنامه است و اثبات fix کرنل نیست.
- علت قطعی هنوز از شواهد موجود استخراج نشده؛ مسیر private app data، FUSE/emulated storage، MediaProvider، SELinux/AppOps و F2FS/Project ID باید جدا بررسی شوند.

### HMP و boot patches
- Build 30 به‌عنوان baseline مهم Project ID/F2FS و HMP/EAS/Hybrid حفظ شود؛ baseline هرگز با build آزمایشی یا CI صرفاً سبز عوض نشود.
- کاربر برای Build 38 boot-patches خواست: sched-u32 min/max، vm.extfrag_threshold، حذف حداقل ondemand sampling_rate، cpu_capacity per-CPU و حذف سقف 1024، جدول‌های CPU/GPU/DTB. گزینه‌های sysctl-all، ged-all، cpuset-empty، swap-max و wm-max اعمال نشدند؛ حداقل فرکانس CPU به علت bootloop غیرفعال ماند.
- این patch list گزارش درخواست/تلاش است؛ قبل از استفاده باید با commit و سورس همان شاخه تطبیق داده شود.

### EEVDF و CI
- Build 14 با SHA `3db23a1ab1f880e436e8daad8a8a440426b229fb` در یک مرحله به‌عنوان EEVDF build موفق و AnyKernel3 package موفق گزارش شده؛ انتشار جدیدتر Build 14 شکست خورده و baseline نشد.
- شاخهٔ `meys-eevdf-baseline-test` run #1 با commit `8db50399b2` آماده‌سازی را آغاز کرد اما Cancelled شد؛ compile و ZIP نهایی تأیید نشدند.
- فهرست کامل‌تر خطاهای EEVDF در `builds/eevdf-618.md` ثبت شده است. compile/audit failures نباید به‌عنوان بیلد قابل فلش تلقی شوند.

### قاعدهٔ baseline نهایی
آخرین buildی که کاربر صریحاً stable اعلام کرده ملاک است. Build 30 به‌عنوان مرجع پایدار قبلی و Build 38 به‌عنوان انتشار تاریخی مهم حفظ شوند؛ اگر نام stable متفاوتی در گفتگوی بعدی تعیین شد، همان تصمیم صریح جدید اولویت دارد. سورس توسعهٔ بعدی Fleux V12 است.


## آخرین به‌روزرسانی وضعیت — 2026-11-30

- کاربر بوت MEYS V7 را تأیید کرد؛ بنابراین baseline فعال از run 46316865185 به run [46319173094](https://github.com/mmm13921/fleur-overclock/actions/runs/46319173094) ارتقا یافت.
- Source commit مبنای جدید: `463c8c356f47c9becb8cefaaffadae906b078a1f`؛ kernel release: `4.19.325-MEYS-V7`.
- قابلیت جدید: `/proc/sys/kernel/sched_capacity_margin` با default=1280 و range=0..4096. HMP guard با `HMP_CAPACITY_MARGIN=1280` مستقل است؛ schedutil capacity/frequency reads در audit برابر صفر است.
- اصلاح callback ABI برای `sched_base_slice` و sentinelهای `-1` همچنان بخشی از دانش لازم‌الاجراست؛ run #99 اکنون checkpoint تاریخی است.
- تمام جزئیات به‌روز دستگاه، scheduler، WALT، HMP/EAS، governors، cgroups، modem، filesystem، GPU، RAM OC، خطاهای patcher و تست‌های باز در [current-state.md](current-state.md) ثبت شده است. این سند مرجع خلاصهٔ جاری است و سوابق تاریخی قبلی را حذف نمی‌کند.


## 2026-12-02 — V7.3 candidate tracking
- Run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472), branch `fs-4.14-port`, commit `f6e4a834310f2dd0f7a9164b3f3aa50246b57cdf`.
- Profile `meys-v12-build62-walt-full-mt6781`, label `MEYS-V7.3`, intended kernel string `4.19.325-MEYS-V7.3`.
- Last checked: compile in progress; packaging/release/artifact pending. No boot/runtime claim.
- Capacity monitor requested; exact path/behavior and ZIP inclusion await artifact inspection.
- Keep V7.3 FS/modem work separate from core-pair experiments; do not promote without explicit device confirmation.


## 2026-12-06 — MEYS V7.7 Virtual Core experiment

- شاخهٔ آزمایشی: `feature/meys-virtual-16core`; مستندات و snapshot patcher در پوشهٔ [virtual-core](../virtual-core/README.md) روی `main` آرشیو شده‌اند.
- نگاشت موردنظر: هر هستهٔ فیزیکی دو alias دارد؛ CPU0/1 ← physical CPU0، CPU2/3 ← physical CPU1، ...، CPU14/15 ← physical CPU7. در این دستگاه virtual IDs 0–11 به خوشهٔ LITTLE و 12–15 به BIG تعلق دارند.
- Build #335، run [47677300372](https://github.com/mmm13921/fleur-overclock/actions/runs/47677300372)، موفق شد و کاربر بوت موفق را گزارش کرد؛ این تأیید فقط مربوط به کد همان run است.
- Commitهای بعدی بار نمایشی `/proc/stat` را دوبرابر و سقف `CONFIG_NR_CPUS` را ۱۶ کردند. آخرین commit بررسی‌شده `f0c9229f13928a1877fd18a039e48df2594af15d` است.
- Build #339، run [47679645654](https://github.com/mmm13921/fleur-overclock/actions/runs/47679645654)، در آخرین بررسی در مرحلهٔ کامپایل بود؛ package/artifact هنوز آماده نبود. وضعیت جدید باید پیش از هر ادعای موفقیت دوباره بررسی شود.
- این مدل ۱۶ CPU واقعی نمی‌سازد. sysfs topology، online masks، cpufreq و cpuset هنوز بر پایهٔ ۸ CPU واقعی هستند؛ بیت‌های CPU8–15 نباید مستقیماً در maskهای واقعی کرنل فعال شوند.


## MEYS V7.9 / V8.0 BPF status — 2026-12-07

- BPF-enabled V7.9 source: branch `feature/android-bpf-v7.9`, commit `67e2b37ae73fb5ead84d37d1899e92124d22c2c8`.
- Successful Actions run: [47862582480](https://github.com/mmm13921/fleur-overclock/actions/runs/47862582480); conclusion `success`; BPF config audit passed; artifact `MEYS-V7.9` uploaded.
- Fresh V8.0 branch: `feature/meys-v8.0-bpf`, based on the exact successful BPF commit. Workflow: [build-meys-v8.0.yml](../../.github/workflows/build-meys-v8.0.yml).
- V8.0 compile/package outcome is pending its new Actions run.
- CI success does not establish device boot or Android userspace BPF runtime. ROM-side bpfloader, ELF objects, bpffs setup/pinning and SELinux policy remain separate.
- Technical archive: [BPF/README.md](../../BPF/README.md).

