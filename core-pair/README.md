> **Track separation — 2026-12-02:** این پوشه تاریخچه مستقل Core-pair/LITTLE-BIG است. نامزد V7.3 روی شاخه `fs-4.14-port` و run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472) مربوط به مسیر FS/modem/stability است و نتیجه تست Core-pair محسوب نمی‌شود. آخرین baseline بوت‌تأییدشده مستند در این مسیر Build 132 است؛ candidateهای بعدی تا تأیید بوت/رفتار توسط کاربر آزمایشی می‌مانند. [وضعیت جامع](../knowledge/current-state.md).

---

# Core Pair Scheduler — MEYS / MT6781

> Latest corrective candidate: Build 156, Actions run [46362084329](https://github.com/mmm13921/fleur-overclock/actions/runs/46362084329). Workflow was pending at last check; artifact and device boot are not yet confirmed. Build 132 remains the last explicitly user-confirmed boot checkpoint. Build 150 compiled but failed the user's scheduler behavior expectations and is superseded.

## Project and build provenance

- Repository: `mmm13921/fleur-overclock`
- Target: Redmi Note 11S 4G (`fleur`), MediaTek MT6781 / Helio G96
- CPU topology: LITTLE CPUs 0–5; big CPUs 6–7
- Kernel source base: Fleux V12, Linux 4.19.325
- OS target: HyperOS 1 / Android 13
- Active feature branch: `little-pair-load`
- Latest corrective candidate: Build 156, Actions run [46362084329](https://github.com/mmm13921/fleur-overclock/actions/runs/46362084329)
- Build 156 source commit: [`f6b2362b006345fce5559fab00df05ba1ad761a7`](https://github.com/mmm13921/fleur-overclock/commit/f6b2362b006345fce5559fab00df05ba1ad761a7)
- Build status: workflow pending at last check; no artifact has been verified.
- Previous device-boot-confirmed checkpoint: Build 132, run [46352247078](https://github.com/mmm13921/fleur-overclock/actions/runs/46352247078), source commit `92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`.

## Shared runtime controls

The BIG and LITTLE gates use one master switch and one common threshold:

| Sysctl | Values | Default |
|---|---:|---:|
| `/proc/sys/kernel/sched_single_mode` | 0=both gates off, 1=both gates on | 0 |
| `/proc/sys/kernel/sched_single_threshold` | integer 0..100 (%) | 100 |

Example:

```sh
echo 99 > /proc/sys/kernel/sched_single_threshold
echo 1 > /proc/sys/kernel/sched_single_mode
```

Writing `0` to `sched_single_mode` disables both policies and resets both stage states. Re-enabling starts from their initial stages.

## LITTLE cluster: progressive, unordered admission

The six LITTLE CPUs remain hardware-online. The policy controls ordinary CFS/HMP placement and migration destinations; it does not hotplug CPUs or impose a fixed CPU-number order.

1. Initially, any two active LITTLE CPUs are admitted. The initial pair is selected dynamically from CPUs 0–5 by highest normalized current PELT utilization, so the first workload stays on the already-busy cores rather than being spread to idle cores.
2. Progression is evaluated against the common threshold. **Every currently admitted LITTLE CPU must individually reach the configured PELT utilization threshold** before the policy admits another core.
3. Exactly one additional active LITTLE CPU is admitted per progression step.
4. The next CPU is selected from the remaining active LITTLE CPUs by lowest normalized current PELT utilization, but it is only admitted after every already-admitted LITTLE CPU reaches the threshold. CPU number does not define priority.
5. Admission is sticky: once admitted, a CPU remains eligible until `sched_single_mode` is disabled.
6. The process repeats until all six LITTLE CPUs are admitted.

A threshold of 0 makes the load condition immediately satisfiable; a threshold of 100 requires each admitted CPU to reach full PELT capacity. The policy uses load/capacity, not a LITTLE frequency threshold.

## BIG cluster: CPU6 before CPU7

CPU6 is the first BIG core. CPU7 remains excluded from ordinary CFS/HMP destinations and HMP idle-pull until both conditions are met:

1. CPU6 PELT utilization reaches the shared threshold.
2. CPU6 current frequency is at least 2050 MHz (the level-0 BIG OPP ceiling in Fleux V12).

CPU7 then becomes eligible and remains eligible until `sched_single_mode` is disabled. A threshold of 0 does not bypass the 2050 MHz frequency condition. The earlier 2055 MHz condition was unreachable because Fleux V12's MT6781 level-0 BIG OPP table tops out at 2050000 kHz. The current gate samples CPU6 frequency live with `cpufreq_quick_get(6)` rather than relying on a notifier cache.

## Cross-cluster migration and scope

- No global CPU mask or blanket migration prohibition is intended.
- The gates reject locked CPUs as ordinary CFS/HMP destinations only within their respective cluster. HMP idle-pull is also blocked on locked LITTLE CPUs and on CPU7 while the BIG gate is closed.
- Cross-cluster migration remains possible through currently eligible CPUs in the other cluster.
- CPUs are not physically offlined and cpufreq policies are not changed.
- Affinity remains authoritative; a task cannot be moved outside its allowed mask.
- IRQs, RT/deadline tasks, per-CPU kernel threads and some vendor-specific work are outside this ordinary CFS/HMP placement gate. This is not hard CPU isolation.

## Build 150 evidence and validation boundary

Build 150 completed the CI compile and AnyKernel3 packaging path. Subsequent scheduler fixes are being built in Build 156; this record must not be used as evidence that those fixes are already in a tested ZIP. The ZIP integrity and artifact SHA-256 were checked. This establishes a build artifact, not device correctness.

Device acceptance still requires:
1. Boot the Build 156 ZIP and confirm clean boot.
2. Confirm both shared sysctls exist and accept their documented ranges.
3. With mode disabled, verify normal scheduler placement/migration.
4. Enable mode at a known threshold; confirm the initial two LITTLE CPUs are not fixed by CPU number.
5. Confirm one additional LITTLE CPU is admitted only after every currently admitted LITTLE CPU reaches threshold; repeat until all six are admitted.
6. Confirm unlocked LITTLE CPUs remain eligible until mode disable.
7. Confirm CPU7 remains gated until both CPU6 load threshold and 2050 MHz are met; verify 2050000 kHz is reachable on the device.
8. Test migration between LITTLE and BIG clusters in both directions.
9. Disable the shared mode and confirm both gates reset; re-enable and confirm both restart from initial stages.

## Historical Build 132 record

Build 132 implemented the earlier fixed-pair progression (CPU0–1, then CPU2–3, then CPU4–5) with separate BIG/LITTLE controls. It booted according to the user's confirmation, but its fixed-order policy was superseded by the shared-control progressive implementation in Build 150. See [build-132-record.md](build-132-record.md).

Do not treat Build 156 as a new stable baseline until the user confirms that it boots and the runtime behavior is acceptable. Build 132 remains the rollback point.
