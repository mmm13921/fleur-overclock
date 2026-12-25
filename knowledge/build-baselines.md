# Build baseline update — 2026-12-25

## Current boot-confirmed MEYS V9.2 baseline

- Actions run: [51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325), workflow run #22, completed `success`.
- Branch: `test/meys-v9.2-cpu-software`.
- Commit: `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`.
- Toolchain: Clang 24 / LLD 24 / ThinLTO.
- Verified build config: LSE atomics, default CFQ, MQ deadline, SUGOV_EXT, 8 CPUs, ThinLTO. Workflow also explicitly checks WALT, HMP, HMP_PLUS and VSMT are disabled in this isolated experiment.
- AnyKernel3 ZIP artifact: [artifact 17859822303](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17859822303); 16,030,913 bytes.
- Inner file: `MEYS.V9.2-AnyKernel3.zip`; SHA-256: `5d2755dfe6f17713d6635df1e20389213290d3dbe561cd90b255e3608d93ebf5`.
- Diagnostic artifact: [17860271303](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17860271303), containing generated `.config` and `Image.gz-dtb`.
- Packaging script ran shell syntax checks, installer executable checks, ZIP integrity checks and SHA-256 generation; the AnyKernel3 artifact upload completed.
- **Device boot:** explicitly confirmed by the user for this exact run/commit on 2026-12-25. This is the current working baseline for subsequent V9.2 changes.

## Previous boot-confirmed V9.2 reference (historical)

- Earlier user-confirmed boot point: MEYS V9.2 CPU-effective, branch `test/meys-v9.2-cpu-effective`, commit `164230d863b926a826efee162f9d80ee0286ee99`. Superseded as the working baseline by `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`.
- This confirmation applies only to that exact source/build, not automatically to later commits or the CPU-software experiment.

## Current main documentation state

- Main HEAD at this update: `d261662e2e9cb0d9568cf8e9d126ab3ec0759cf1`.
- Full repository history ledger: [MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md](../ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md).
- All-branch Git archive snapshot (2026-12-20): 171 branch refs, 2,740 unique commits; current branch tips and later changes are tracked separately in current-state.

---

# Build baseline update — 2026-12-07

## MEYS V7.9 / V8.0 BPF status — 2026-12-07

- BPF-enabled V7.9 source: branch `feature/android-bpf-v7.9`, commit `67e2b37ae73fb5ead84d37d1899e92124d22c2c8`.
- Successful Actions run: [47862582480](https://github.com/mmm13921/fleur-overclock/actions/runs/47862582480); conclusion `success`; BPF config audit passed; artifact `MEYS-V7.9` uploaded.
- Fresh V8.0 branch: `feature/meys-v8.0-bpf`, based on the exact successful BPF commit. Workflow: [build-meys-v8.0.yml](../../.github/workflows/build-meys-v8.0.yml).
- V8.0 compile/package outcome is pending its new Actions run.
- CI success does not establish device boot or Android userspace BPF runtime. ROM-side bpfloader, ELF objects, bpffs setup/pinning and SELinux policy remain separate.
- Technical archive: [BPF/README.md](../../BPF/README.md).

# Build baseline update — 2026-12-02

## V7.3 experimental candidate (not promoted)
- Run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472), #175; branch `fs-4.14-port`; commit `f6e4a834310f2dd0f7a9164b3f3aa50246b57cdf`.
- Profile `meys-v12-build62-walt-full-mt6781`; label `MEYS-V7.3`; intended kernel string `4.19.325-MEYS-V7.3`.
- Fleux V12 pinned to `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9`; Clang r563880c.
- Last checked: kernel compile in progress; no artifact, ZIP, release or boot evidence.
- Capacity monitor requested; exact implementation and packaging await artifact inspection.
- Does not replace last documented device-confirmed scheduler baseline Build 132 (run 46352247078, commit `92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`).
- Details: [V7.3 run record](builds/MEYS-V7.3-run-46765745472.md).

---

# Build baselines و سوابق انتشار

## مرجع فعال — 2026-11-30

<badge>DEVICE-CONFIRMED BASELINE</badge>

- Kernel: **MEYS V7 LITTLE PAIR**
- Device: Redmi Note 11S 4G / fleur / MT6781
- Source: Fleux V12, branch `little-pair-load`
- Device-confirmed Build 132 source commit: `92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`
- GitHub Actions: [run 46352247078](https://github.com/mmm13921/fleur-overclock/actions/runs/46352247078)
- Device status: **user confirmed boot**. This remains the last confirmed scheduler-feature baseline.

## Latest corrective candidate

- Build 156, run [46362084329](https://github.com/mmm13921/fleur-overclock/actions/runs/46362084329)
- Branch: `little-pair-load`; head commit: `f6b2362b006345fce5559fab00df05ba1ad761a7`
- Status at documentation update: workflow pending; no build artifact claimed.
- Includes busy-first LITTLE initial selection, locked-core HMP idle-pull guard, highest-load eligible fallback, live CPU6 frequency sampling, and corrected BIG release threshold 2050000 kHz.
- BIG root cause: Fleux V12 MT6781 level-0 BIG OPP max is 2050000 kHz, while prior gate required 2055000 kHz. The prior frequency condition could never be met.
- Device boot/runtime: **not validated**.

Build 150 (run [46358853561](https://github.com/mmm13921/fleur-overclock/actions/runs/46358853561)) compiled and packaged but user-reported scheduler behavior was incorrect; it is superseded, not a stable baseline. Build 132 remains the last device-confirmed rollback point. Do not mark Build 156 stable until CI succeeds and the user confirms boot and behavior.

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


## MEYS V7.7 Virtual Core experimental track — 2026-12-06

- Build #335, [run 47677300372](https://github.com/mmm13921/fleur-overclock/actions/runs/47677300372): CI success; user confirmed boot for that build.
- Subsequent changes: duplicated and doubled per-CPU `/proc/stat` busy accounting; compile-time `CONFIG_NR_CPUS=16`; latest checked patcher-order correction commit `f0c9229f13928a1877fd18a039e48df2594af15d`.
- Build #339, [run 47679645654](https://github.com/mmm13921/fleur-overclock/actions/runs/47679645654): in progress at last check (kernel compilation); no package/artifact yet.
- This is an experimental side track and does not replace the previously recorded stable baseline until the user explicitly confirms the latest build boots and behaves correctly.
- Full technical record: [virtual-core/README.md](../virtual-core/README.md).
