# CURRENT PROJECT STATE — 2026-12-25 (latest verified update)

## Current boot-confirmed baseline — MEYS V9.2 CPU software

- **Status:** GitHub Actions run completed successfully; build, kernel compile, AnyKernel3 packaging and artifact upload all passed.
- **Run:** [51814186325](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325) — workflow run #22, “MEYS V9.2 CPU-effective experiment”.
- **Branch / commit:** `test/meys-v9.2-cpu-software` / `d425e53f2998d3fc83bba5f05a060a5d5831ba5f`.
- **Compiler/linker:** Clang 24 / LLD 24; ThinLTO.
- **Verified configuration assertions:** `CONFIG_ARM64_LSE_ATOMICS=y`, `CONFIG_DEFAULT_CFQ=y`, `CONFIG_MQ_IOSCHED_DEADLINE=y`, `CONFIG_CPU_FREQ_GOV_SUGOV_EXT=y`, `CONFIG_NR_CPUS=8`, `CONFIG_LTO_CLANG=y`, `CONFIG_THINLTO=y`. The same workflow asserts WALT, HMP, HMP_PLUS and VSMT are disabled in this experiment. This is branch-specific experimental config, not a promotion of these choices to the stable baseline.
- **Flashable artifact:** [MEYS V9.2 - fleur AnyKernel3](https://github.com/mmm13921/fleur-overclock/actions/runs/51814186325/artifacts/17859822303), artifact ID `17859822303`, 16,030,913 bytes. The exact inner ZIP is `MEYS.V9.2-AnyKernel3.zip`; SHA-256 `5d2755dfe6f17713d6635df1e20389213290d3dbe561cd90b255e3608d93ebf5`. ZIP integrity and checksum were independently verified after downloading the artifact.
- **Diagnostics artifact:** ID `17860271303`; includes generated `.config` and `Image.gz-dtb`.
- **Device status:** user explicitly confirmed that this exact build boots successfully on Redmi Note 11S (`fleur`) on 2026-12-25. Treat this exact commit as the current boot-confirmed V9.2 baseline.
- **Previous V9.2 reference:** `164230d863b926a826efee162f9d80ee0286ee99` on `test/meys-v9.2-cpu-effective` remains a historical boot-confirmed point; it is superseded as the working baseline by the newer boot-confirmed CPU-software commit.

## Main branch documentation refresh — 2026-12-25

The following documentation commits updated the main branch after the all-branch archive snapshot. They do not change kernel source or constitute a new kernel build:
- [`99292d6`](https://github.com/mmm13921/fleur-overclock/commit/99292d6b4e17ac27210f7148e65f3dc9e30b66e9) — root README: latest successful build and navigation to the full change ledger.
- [`0953fc6`](https://github.com/mmm13921/fleur-overclock/commit/0953fc65baf3643a95c6b41baf59a9b33ed62286) — authoritative current project state.
- [`f59acd7`](https://github.com/mmm13921/fleur-overclock/commit/f59acd77091747cb390fc9f2cc21544296223fc0) — build baselines and CI/boot evidence.
- [`358cdd6`](https://github.com/mmm13921/fleur-overclock/commit/358cdd609313a890947cfeb607fdaba4e5cfcae1) — project chronology.
- [`dddda9f`](https://github.com/mmm13921/fleur-overclock/commit/dddda9f3a4af46914eec60599a8a89555561189e) — repository directory map.
- [`66fad53`](https://github.com/mmm13921/fleur-overclock/commit/66fad539b4fe9e1e4b7b258a3fe9f5c64452d740) — documentation index.
- [`b6e80ec`](https://github.com/mmm13921/fleur-overclock/commit/b6e80ec925782cbb0ceb0a8a85037c9ca559e3fa) — corrected root README links.

The full first-build-to-current-history ledger is at [ali changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md](../ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md). The 2026-12-20 Git bundle is an immutable historical snapshot, not a live mirror of branch tips changed afterward.

---

## Current live branch tips checked 2026-12-25

| Branch | Head SHA | Latest known purpose/status |
|---|---|---|
| `main` | [live main branch](https://github.com/mmm13921/fleur-overclock/tree/main) | Documentation refresh committed on 2026-12-25; use the live branch link for the current tip. |
| `MEYS-6.18` | `7a07713a066ffdfdff2235a4cc1acbd2d33890cb` | Separate Linux 6.18 source/porting line; pinctrl ACK API adaptation. |
| `MEYS-V9.0` | `ed68edda7029e1139325965581e3828fd7e2f612` | V9.0 line; AnyKernel installer newline packaging fix. |
| `MEYS-V9.1` | `61befcfa5aa9f289ce2675a1fa2a87d5a90e19b6` | V9.1 integrated line; build/publish commit. |
| `MEYS-V9.2` | `12e691034b8181a18268455bb13788c92c611387` | Separate V9.2 scheduler Kconfig/I/O scheduler experiment; not the CPU-software branch. |
| `test/meys-v9.2-arm64-backports` | `dd336e89370a879b668b63fabd517bf625c8b69c` | Isolated ARM64 errata experiment; no boot confirmation recorded. |
| `test/meys-v9.2-cpu-effective` | `456bd30ef372b39b22a7b88b3f8cd3b9cf858002` | CPU-effective line with DC ZVA fallback; newer boot status must be tied to the exact build/commit. |
| `test/meys-v9.2-cpu-software` | `d425e53f2998d3fc83bba5f05a060a5d5831ba5f` | Current V9.2 working baseline; run #22 compiled, packaged and user-confirmed boot. |

The branch refs are independent. Do not merge branch experiments into `main` or into one another solely because they share the V9.2 label. The full commit graph snapshot is archived in [commits/](../commits/README.md), while [the complete change ledger](../ali%20changes/MEYS-V9.2-ALL-CHANGES-SINCE-BUILD-6.md) records the first-build-to-current-history scope and its audit boundaries.

---

# CURRENT PROJECT STATE — 2026-12-07

## MEYS V7.9 / V8.0 BPF status — 2026-12-07

- BPF-enabled V7.9 source: branch `feature/android-bpf-v7.9`, commit `67e2b37ae73fb5ead84d37d1899e92124d22c2c8`.
- Successful Actions run: [47862582480](https://github.com/mmm13921/fleur-overclock/actions/runs/47862582480); conclusion `success`; BPF config audit passed; artifact `MEYS-V7.9` uploaded.
- Fresh V8.0 branch: `feature/meys-v8.0-bpf`, based on the exact successful BPF commit. Workflow: [build-meys-v8.0.yml](../../.github/workflows/build-meys-v8.0.yml).
- V8.0 compile/package outcome is pending its new Actions run.
- CI success does not establish device boot or Android userspace BPF runtime. ROM-side bpfloader, ELF objects, bpffs setup/pinning and SELinux policy remain separate.
- Technical archive: [BPF/README.md](../../BPF/README.md).

# CURRENT PROJECT STATE — 2026-12-02

> This dated section supersedes stale candidate-status statements below. Historical reports remain historical.

## Active V7.3 candidate
- Branch: `fs-4.14-port`; run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472), workflow run #175.
- Commit: `f6e4a834310f2dd0f7a9164b3f3aa50246b57cdf`.
- Profile: `meys-v12-build62-walt-full-mt6781`; label `MEYS-V7.3`; intended kernel string `4.19.325-MEYS-V7.3`.
- Fleux V12 pinned source commit: `6f0f7bc23999e9d16a61cff0e22d39a2c3cbe4d9`; Android Clang r563880c.
- Last checked: build step still running at kernel compilation; setup/dependencies/toolchain passed; packaging/release/upload pending; no artifact returned.
- Full evidence and release gates: [V7.3 run record](builds/MEYS-V7.3-run-46765745472.md).

## Evidence boundaries and baseline
- V7.3 remains experimental. No V7.3 boot, runtime, modem recovery, storage migration or Capacity-monitor validation is established.
- Last documented device-confirmed scheduler rollback point: Build 132, branch `little-pair-load`, run [46352247078](https://github.com/mmm13921/fleur-overclock/actions/runs/46352247078), commit `92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`.
- Build 150 compiled/packaged but user reported incorrect LITTLE idle-load behavior and BIG single-core mode failure; do not promote it.
- Keep core-pair experiments separate from V7.3 FS/modem/stability work. Do not replace the known rollback point without explicit boot confirmation.
- Capacity monitor was requested; exact filename, fields and ZIP inclusion are pending artifact inspection.

## V7.3 pipeline inventory (not runtime proof)
Additive FS 4.14.186 missing-file import; official Fleur 4.19.191 mount compatibility; F2FS Project ID/quota; FUSE passthrough coherency; HMP/EAS/Hybrid; Fleur-native HMP/WALT; WALT controls/governor; EEVDF layer 1 and legacy cleanup; Conservative/Ondemand with schedutil default; runtime capacity-margin interface (stock default 1280; audit pending); Mali-G57 GPU governor/top OPP 1003 MHz; DPMAIF/CLDMA PM guards; cgroup v2/cpuset helpers. This inventory describes the pipeline, not proof that the final kernel boots or each interface works.

## Naming
Keep `BUILD_LABEL=MEYS-V7.3` and intended kernel string `4.19.325-MEYS-V7.3` for subsequent builds on the V7.3 workflow path unless the user explicitly changes the version.

---

# MEYS V7 — authoritative project state
Updated: 2026-11-30
Repository: https://github.com/mmm13921/fleur-overclock

> This file is the current cross-domain source of truth. Historical reports remain historical; when they conflict with this file on the active baseline, this file and the latest explicit user confirmation take precedence.

## 1. Active stable baseline

- Device-confirmed scheduler rollback point: **Build 132**, branch `little-pair-load`, commit `92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`, Actions run [46352247078](https://github.com/mmm13921/fleur-overclock/actions/runs/46352247078). The user confirmed that this build boots.
- Build 150 (run [46358853561](https://github.com/mmm13921/fleur-overclock/actions/runs/46358853561)) compiled and packaged, but the user reported incorrect LITTLE idle-core load and that BIG single-core mode did not operate. Do not treat Build 150 as acceptable.
- **Latest corrective candidate: Build 156**, run [46362084329](https://github.com/mmm13921/fleur-overclock/actions/runs/46362084329), branch `little-pair-load`, head commit `f6b2362b006345fce5559fab00df05ba1ad761a7`. The workflow was pending at the time of this update; no artifact or device validation is claimed yet.
- Corrective commits in the candidate:
  - `11772c6`: busy-first LITTLE initial pair and HMP idle-pull guard for locked LITTLE/BIG CPUs; fallback chooses the most-loaded eligible CPU.
  - `d057638`: replace one-shot cpufreq notifier cache with a live CPU6 frequency read.
  - `0215ddc`: lower BIG release threshold from 2055000 to 2050000 kHz.
  - `3bae107`: update embedded build manifest.
  - `f6b2362`: document the reachable frequency ceiling.
- **Confirmed BIG root cause in Fleux V12 source:** `drivers/misc/mediatek/base/power/cpufreq_v1/src/mach/mt6781/mtk_cpufreq_opp_table.h` defines the level-0 BIG maximum as `CPU_DVFS_FREQ0_L_6781T 2050000` kHz; the prior gate required 2055000 kHz, which is unreachable. The device level resolver initializes to `CPU_LEVEL_0` in `mtk_cpufreq_platform.c`. See [the Fleux V12 OPP table](https://gitlab.com/daliboss/fleux/-/blob/v12/drivers/misc/mediatek/base/power/cpufreq_v1/src/mach/mt6781/mtk_cpufreq_opp_table.h).
- LITTLE's initial pair is now selected by highest normalized PELT utilization; one further CPU is admitted only after every admitted LITTLE CPU individually reaches the common threshold. HMP idle-pull is blocked on locked LITTLE CPUs and on CPU7 while BIG gate is closed. No CPU hotplug is intended.
- Shared controls remain `/proc/sys/kernel/sched_single_mode` and `/proc/sys/kernel/sched_single_threshold`; both cluster gates are controlled together.
- Do not promote Build 156 to the device-confirmed baseline until it compiles, packages, boots, and the user confirms the observed LITTLE and BIG behavior. Preserve Build 132 as rollback point.


## 2. Device and build environment

- ROM: HyperOS 1 / Android 13.
- CPU: 8 cores, 6× Cortex-A55 + 2× Cortex-A76; big CPUs are CPU6/CPU7 in the reported topology.
- GPU: Mali-G57 MC2.
- RAM: 8 GB.
- User-reported stock/reference kernel: `4.19.191-g6e5440f6a542`.
- User-reported working kernel family: `4.19.325-MEYS-V7`.
- User-reported DRAM data rate: 4266; a 4300 experiment was discussed, but it is not part of this baseline unless separately implemented and verified.
- Reported config/platform values include `CONFIG_MACH_MT6781=y`, `CONFIG_MTK_PLATFORM="mt6785"`, `CONFIG_MTK_QOS_V2=y`, `CONFIG_MTK_TINYSYS_SSPM_SUPPORT=y`, and `CONFIG_MTK_DRAMC=y`.
- Development is performed mainly from Android/mobile using GitHub Actions. Do not assume a local PC.
- User prefers raw Android shell commands without `su -c`; do not include `su -c` in scripts or instructions.

## 3. Permanent patch layers to preserve

Treat the current baseline as a cumulative patch stack. Do not remove or overwrite successful layers while adding a new feature. Keep unrelated subsystems isolated and preserve rollback paths.

- Scheduler tunable limit/ABI repairs, including the supported `-1` sentinel adapters.
- EEVDF implementation and cleanup layers carried in the current profile.
- WALT implementation and its validated frequency behavior.
- HMP/EAS/Hybrid scheduler support and the native HMP migration guard.
- Conservative and Ondemand governor support; Schedutil remains part of the governor set.
- CPU capacity/frequency decoupling fixes: capacity margin must not be used to pin schedutil frequency at the floor.
- Runtime EAS/MTK CPU capacity-margin sysctl described below.
- Existing GPU overclock and touch/performance work; do not silently alter OPP/voltage/thermal tables.
- CPUSET/cgroup v2 work.
- Modem/DPMAIF workaround layers already carried by the baseline.
- Existing F2FS/Project ID, FUSE, mount compatibility, and data-preservation fixes. The user specifically prefers not to touch filesystem code in future unrelated scheduler work.

Every patch/change must be committed, and an experimental build must be produced after each change. A successful CI run is not a substitute for device testing. Promote a new baseline only after explicit user confirmation.

## 4. Runtime CPU capacity margin

The accepted build exposes:

`/proc/sys/kernel/sched_capacity_margin`

- Backing variable: Fleux/MTK `capacity_margin`.
- Boot default: `1280` (stock Fleux value; scale 1024, i.e. 25% extra headroom).
- Accepted unsigned range: `0..4096`.
- `1024`: no additional capacity headroom.
- `0`: disables the EAS/MTK capacity-headroom comparison for positive capacities.
- `4096`: maximum accepted value.
- Uses `READ_ONCE(capacity_margin)` for the live MTK `fits_capacity()` comparison.
- Writes are intended to take effect immediately without reboot.
- **Important separation:** the Fleur-native HMP migration guard remains independently fixed at `HMP_CAPACITY_MARGIN=1280`; it is not tied to this sysctl because it also affects down-migration.
- **Important separation:** the build audit reports `schedutil_capacity_frequency_reads=0`; schedutil frequency mapping is intentionally not coupled to this margin. Do not document that changing this sysctl directly changes schedutil frequency.
- Boot persistence can be set after procfs is mounted, for example in a root boot script:
  ```sh
  #!/system/bin/sh
  echo 1024 > /proc/sys/kernel/sched_capacity_margin
  ```
- Runtime read/write/readback test:
  ```sh
  cat /proc/sys/kernel/sched_capacity_margin
  echo 1024 > /proc/sys/kernel/sched_capacity_margin
  cat /proc/sys/kernel/sched_capacity_margin
  ```
- Run 46319173094 audit record: `result=PASS`, `sysctl=/proc/sys/kernel/sched_capacity_margin`, `backing_variable=capacity_margin`, `boot_default=1280`, `range=0..4096`, `scale=1024`, `runtime_read=READ_ONCE`, `schedutil_capacity_frequency_reads=0`, `hmp_guard=independent;HMP_CAPACITY_MARGIN=1280`.
- The user has confirmed the exact V9.2 CPU-software build boots. This does not imply long-duration stability or every runtime feature has been individually validated.

## 5. Scheduler sysctl ABI and limits — root cause knowledge

A previous attempt to repair EEVDF `sched_base_slice` and support `-1` compiled and passed static checks but failed at runtime because custom `proc_handler` adapters used the wrong callback buffer contract.

Confirmed Linux 4.19 behavior:
- `proc_handler` receives a kernel `void *buffer`, not a userspace pointer.
- `proc_sys_call_handler()` has already copied userspace input into a kernel buffer before invoking the handler.
- Calling `memdup_user_nul()` on that kernel pointer performs an invalid second user copy and can make ordinary writes and `-1` writes fail despite successful compilation.

Correct implementation:
- Use the exact `void *buffer` signature.
- Copy the kernel buffer with `kmalloc(len + 1, GFP_KERNEL)` and `memcpy()`, NUL-terminate, trim whitespace, recognize exact `-1`, and delegate normal values to the native signed/unsigned parser.
- Audit generated C source and verify the callback typedef in the destination tree.
- Keep `scripts/apply_tunable_limits.py` and `patches/limits/apply_tunable_limits.py` synchronized byte-for-byte.

Known supported `-1 -> UINT_MAX` controls include `sched_base_slice`, `sched_nr_migrate`, `sched_migration_cost_ns`, and `sched_walt_cpu_high_irqload`, as recorded by the scheduler ABI audit. Do not blindly uncap Boolean, enum, percentage, window-size, uclamp, HMP threshold-array, or coupled RT controls. A sentinel being accepted does not make an extreme value safe for scheduler arithmetic.

Historical verified checkpoint:
- Run [46316865185](https://github.com/mmm13921/fleur-overclock/actions/runs/46316865185), source commit `367b87fc9560161d8d19019e16cf72874cdecf59`, passed the scheduler ABI audit, compile, AnyKernel packaging, ZIP integrity, and artifact upload. It was accepted as the previous baseline before the capacity-margin build.
- The current active baseline is run 46319173094, not run 46316865185.

## 6. HMP / EAS / Hybrid and CPU capacity

- HMP/EAS/Hybrid selector and native migration behavior are part of the historical patch stack.
- HMP native migration guard is independent of the runtime EAS/MTK capacity margin.
- Earlier capacity-margin experiments showed that using capacity margin in the schedutil frequency path could pin frequency at the floor. Keep capacity-based placement/migration logic separate from frequency selection.
- User previously requested capacity margin tests such as 0, 1, 10, and 15 on older experimental branches; those are historical test values, not the current default.
- CPU capacity reported in earlier topology inspection was around 427 for big cores; re-read actual DT/topology on the current image before changing capacities.
- Do not impose CPU affinity or IRQ affinity limits without explicit need. Validate task placement with traces rather than assumptions.

## 7. EEVDF and WALT

- EEVDF work is a 4.19-compatible backport/implementation, not a claim that the entire Linux 6.18 scheduler has been transplanted unchanged.
- Preserve the prior EEVDF patch layers and audit semantics: delayed dequeue, RB-tree membership, entity lifetime, rq locking, migration/wakeup, CPU hotplug, cgroup accounting, PELT/PSI, IOWAIT, throttling, task exit, and policy changes.
- A legacy CFS tunable may not exist or may have different semantics under EEVDF. Never recreate a control solely because it exists in another kernel.
- The previous `sched_base_slice=700000` issue was caused by the proc handler ABI misuse above; the corrected handler path uses a kernel buffer.
- WALT was integrated in the earlier full-port work. Build 100/101 were reported as WALT checkpoints; a frequency issue was observed and manually isolated by writing `0` to `/proc/sys/kernel/sched_use_walt_cpu_util`; a later build 116 was reported to resolve the frequency issue. Preserve WALT runtime tunables and do not reintroduce the old frequency regression.
- Reported WALT controls included `sched_walt_disabled`, `sched_walt_cpu_high_irqload`, `sched_walt_init_task_load_pct=15`, `sched_walt_ravg_window=20000000`, `sched_walt_window_stats_policy=2`, `sched_walt_io_is_busy`, and `sched_walt_account_wait_time`. Read actual runtime values rather than hardcoding snapshots.

## 8. Governors, cgroups and runtime controls

- Conservative and Ondemand were requested as available governors; Schedutil remains available.
- Conservative sampling-rate and tunable limits need type-aware validation. Do not apply generic unbounded limits to Boolean/enum/percentage controls.
- Android 13 cgroup v2 was observed with controllers `cpuset cpu io memory pids rdma`; subtree control included `cpuset cpu io memory` in the reported snapshot. `/dev/cpuset` and groups such as background also existed.
- If cpuset controls appear absent, inspect cgroup mount and `cgroup.subtree_control` activation before concluding the kernel lacks CPUSET support.
- Do not infer that all cgroup features are active from `CONFIG_CPUSETS=y` alone.

## 9. Modem / DPMAIF

- Build 38's DPMAIF syscore PM resume safety guard is not a full modem 4.14 driver port.
- The user previously reported a no-service/signal-drop event after roughly 7–8 hours of screen-off idle on HyperOS, rather than a weak-signal-only issue. Suspected areas included CCCI, DPMAIF, and CLDMA; this remains a hypothesis, not a confirmed root cause.
- Full modem 4.14.186 port (ECCCI/MD6295/MD1/C2K and dependencies) is not confirmed complete.
- Recent user feedback indicated no repeat in a later base, but that is not proof of full modem fix. Test SIM registration, calls, SMS, mobile data, airplane-mode cycling, long screen-off suspend/resume, and reboot.
- Do not mix modem work with EEVDF or filesystem changes. Preserve existing DPMAIF guard and collect radio/kernel logs when a regression occurs.

## 10. Filesystem, F2FS, FUSE and Android app data

- Preserve user data at all times. Never format, wipe, or delete user data as a troubleshooting shortcut.
- User's stock reference kernel was `4.19.191`; mount behavior differed between stock and later kernels. One reported comparison was stock `/data` F2FS using `checkpoint_merge` versus a later kernel using `nocheckpoint_merge`.
- Earlier reports included Telegram Downloads producing zero-byte files and ScreenRecorder/MediaStore write failures. A later user update said deleting the Telegram folder resolved saving behavior. Treat that as a userspace/workaround observation, not proof of a kernel filesystem fix.
- F2FS Project ID, FUSE passthrough/cache coherence, Xiaomi mount/remount compatibility, encryption/ACL, FBE/fscrypt, inline crypto, and deletion behavior are sensitive. Preserve the existing known-good filesystem patch layer.
- User explicitly prefers not to change filesystem code during unrelated scheduler work.
- Build 48/49 did not establish a complete storage fix. Full FUSE 4.14 replacement is not confirmed and could discard 4.19 features.
- Diagnose private app data, emulated storage/FUSE, MediaProvider/MediaStore, SELinux/AppOps, F2FS and project quota separately. Reinstalling Telegram is not a kernel fix.

## 11. GPU, touch and gaming performance

- User's primary performance workload is Call of Duty Mobile; priorities include low input latency, stable frame pacing and touch responsiveness.
- Device GPU is Mali-G57 MC2. Earlier user testing reported about 1003 MHz booting; 1050/1100 MHz did not improve smoothness; 1400 MHz at 1.1 V did not boot. Treat these as historical observations, not current guaranteed limits.
- A 96 Hz display mode was reported working in an earlier build.
- Do not change OPP/voltage/thermal/GED/DTB tables without a separate audit and device test.
- Evaluate frame-time distribution, 1% lows, touch latency, CPU/GPU residency and thermal behavior, not average FPS alone.
- User prefers lower latency over battery optimization, but do not remove thermal or hardware safety controls blindly.

## 12. RAM overclock research

- User-reported current DRAM data rate was 4266.
- A 4300 experiment was discussed on a separate RAM OC branch. It is not part of the active baseline and should not be assumed safe or merged without a dedicated build and device validation.
- Keep RAM OC experiments isolated from scheduler and modem fixes.

## 13. Build, commit and release workflow rules

1. Read `knowledge/preflight.md`, the current-state file, and the domain-specific report before any change.
2. Start from the latest explicitly user-confirmed baseline, currently run 46319173094 / source commit 463c8c356f47c9becb8cefaaffadae906b078a1f.
3. Preserve the cumulative patch stack. Do not drop a working layer when switching branches or workflows.
4. Commit every change. Provide an experimental build after every patch/change; do not leave uncommitted kernel changes or an unbuilt patch.
5. Record source branch/ref/SHA, workflow/run URL, patcher/audit, compile, image validation, AnyKernel package, ZIP integrity, artifact, boot, and device test as separate statuses.
6. Only the user's explicit device confirmation promotes a build to the active baseline.
7. User generally wants the flashable AnyKernel3 ZIP, not only a raw kernel image.
8. Keep the kernel name exactly `MEYS V7`; short branch/build labels are preferred.
9. Preserve Fleux attribution in release materials: “Based on Fleux” and https://github.com/daliboss/Fleux.
10. Keep old branches' meaningful changes documented on `main` before any cleanup. The `branch-dump` inventory is metadata only; it is not a complete archive of every branch's patch contents.

## 14. Known CI and patcher failures to avoid repeating

- Capacity-margin sysctl patch insertion initially failed because it inserted the new table entry before the trailing comma of the existing `sched_cpu_mode` entry. The patcher was corrected to find and validate the comma, then insert after it. The corrected source patch is commit `935d5f19aee10741e868fe5a530e32b7e929a5df`; final run 46319173094 passed.
- Scheduler proc-handler runtime failure: do not use `void __user *buffer` or `memdup_user_nul()` inside the 4.19 proc_handler callback; use kernel `void *buffer` and `kmalloc+memcpy`.
- EEVDF migration guard: Fleux 4.19 `struct lb_env` did not have `migration_type` and `migrate_load` was unavailable; don't transplant newer API guards directly. Keep patcher and audit expectations synchronized.
- A static audit passing does not prove compile, packaging, boot, or runtime.
- AnyKernel's historical `Unsupported device Aborting` error requires checking real device props and whitelist; do not assume `fleur`, `miel`, and `missi` are interchangeable.
- Android 13 `thrashing_limit=300` was reported to cause a bootloop; do not repeat without isolated rollback/testing.
- MT Manager modem log collection returned `Bad system call`; cause unknown, not evidence of modem failure.

## 15. Open validation items

- Confirm runtime read/write/readback for `/proc/sys/kernel/sched_capacity_margin` on the newly booted baseline and compare carefully chosen values such as 1280 and 1024.
- Continue long screen-off modem/suspend observation.
- Keep app-data/storage regression tests on Telegram, Recorder, Camera/Media and Downloads; do not alter FS unless a reproducible regression and root cause justify it.
- Recheck scheduler controls with safe values first; never leave `UINT_MAX` on a tunable whose downstream arithmetic has not been validated.
- Run controlled COD Mobile frame-time/touch tests before claiming a performance improvement.
- Keep RAM 4300 experimentation separate and unmerged until validated.


## 16. MEYS V7.7 Virtual Core — experimental track (2026-12-06)

- The user requested 16 virtual IDs for the MT6781 8-CPU topology, with two aliases per physical CPU: virtual 0/1 → physical 0, 2/3 → 1, ... 14/15 → 7. IDs 0–11 represent the six LITTLE cores; IDs 12–15 represent the two BIG cores.
- The current patcher snapshot is archived at [virtual-core/patches/apply_virtual_cores.py](../virtual-core/patches/apply_virtual_cores.py). Full design, interface coverage, build history and validation plan are in [virtual-core/README.md](../virtual-core/README.md).
- Implemented in the experimental patcher: `CONFIG_NR_CPUS=16` compile-time ceiling; two records per online CPU in `/proc/cpuinfo`; duplicated per-CPU `/proc/stat` rows; virtual busy accounting intended as `min(total, 2 × physical_busy)`, leaving the aggregate CPU row unchanged; configurable scheduler lane count `sched_nr_cpu` (default 16); opt-in placement switch `meys_vcore_enable` (default 0).
- These are aliases/accounting lanes, not 16 actual CPUs. Physical execution, Linux online/possible/present/active masks, sysfs cpu devices, cpufreq policies, topology and cpuset/affinity remain based on 8 physical CPUs. Do not set CPU8–CPU15 bits in real kernel CPU masks as a shortcut.
- Build #335, [run 47677300372](https://github.com/mmm13921/fleur-overclock/actions/runs/47677300372), completed successfully and the user reported successful boot for that revision.
- Latest checked source commit: `f0c9229f13928a1877fd18a039e48df2594af15d`. Build #339, [run 47679645654](https://github.com/mmm13921/fleur-overclock/actions/runs/47679645654), was still `in_progress` at kernel compilation when checked; AnyKernel packaging and artifact upload were pending. Do not report the latest patch set as built successfully until the run completes and the artifact is verified.
- This virtual-core track is experimental and does not supersede the user's explicitly confirmed stable kernel baseline until the latest build is booted and runtime-tested.


## VSMT documentation status — 2026-12-07

- Added the standalone [VSMT design archive](../VSMT/README.md) on main.
- VSMT is a proposed software scheduler abstraction using logical placement lanes over the existing eight physical MT6781 CPUs; it is not hardware SMT and does not create additional execution capacity.
- Proposed controls: `sched_vsmt_enable` and `sched_vsmt_nr`. They are documentation/specification only and are not confirmed as present in the current kernel.
- No VSMT scheduler code, patcher, audit, build workflow, experimental build, device boot or runtime result is claimed by this documentation update.
- The separate [Virtual Core experiment](../virtual-core/README.md) remains a procfs/display-accounting project and must not be conflated with VSMT.
- Existing HMP/EAS, WALT, EEVDF, physical capacity, affinity/cpuset, RT/DL, hotplug, modem, storage and GPU layers must remain unchanged while VSMT is designed and integrated.
