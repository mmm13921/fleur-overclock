# Core Pair Scheduler — MEYS / MT6781

> Build 132 compiled successfully. Device boot and runtime validation are pending; do not treat CI success as proof of hardware correctness.

## Project and build provenance

- Repository: `mmm13921/fleur-overclock`
- Target: Redmi Note 11S 4G (fleur), MediaTek MT6781 / Helio G96
- CPU topology: LITTLE CPUs 0–5; big CPUs 6–7
- Kernel source base: Fleux V12, Linux 4.19.325
- OS target: HyperOS 1 / Android 13
- Build: MEYS V7 LITTLE PAIR, Actions run [#132](https://github.com/mmm13921/fleur-overclock/actions/runs/46352247078)
- Feature branch: `little-pair-load`
- Exact source commit: [`92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`](https://github.com/mmm13921/fleur-overclock/commit/92eaeb7c26f7015d21bbfcdc6dad46175a9df1da)
- Artifact: `MEYS-V7-LITTLE-PAIR`, ID `15346743129`
- Artifact SHA-256: `4850d924a977c7203bcbf72ab1f0f6856240d55dc94f6fd7d55149f5cd89f53f`
- Build status: successful; hardware test: pending.

## Purpose

Two independent opt-in scheduler modes stage ordinary CFS/HMP placement inside each CPU cluster. They must not impose a global migration barrier or prevent tasks from moving between LITTLE and big clusters through eligible CPUs.

## Big cluster: CPU6 before CPU7

| Sysctl | Values | Default |
|---|---:|---:|
| `/proc/sys/kernel/sched_big_single_core` | 0=off, 1=on | 0 |
| `/proc/sys/kernel/sched_big_single_core_threshold` | integer 0..100 (%) | 100 |

When enabled, CPU7 is held out of ordinary CFS wake/fork placement and fair load-balance destinations until CPU6 reaches the selected PELT utilization threshold relative to its capacity. CPU7 then becomes eligible and remains eligible until the mode is disabled. Disabling resets the stage. This is a staged placement policy, not CPU hotplug or hard isolation.

## LITTLE cluster: pairs in sequence

| Sysctl | Values | Default |
|---|---:|---:|
| `/proc/sys/kernel/sched_little_pair` | 0=off, 1=on | 0 |
| `/proc/sys/kernel/sched_little_pair_threshold` | integer 0..100 (%) | 100 |

Stages:
1. CPU0–1 are initially eligible.
2. CPU2–3 become eligible only after **both** CPU0 and CPU1 reach the threshold.
3. CPU4–5 become eligible only after **both** CPU2 and CPU3 reach the threshold.

The comparison is PELT utilization relative to each core's capacity. There is no frequency requirement. Each stage unlock is latched until the mode is disabled. Disabling resets the stage so the next enable starts at CPU0–1.

## Cross-cluster migration

- Big mode gates only big CPU7; CPU6 remains eligible.
- LITTLE mode gates only LITTLE CPUs 2–5 according to the active stage; CPUs 0–1 remain eligible.
- There is no global CPU mask or blanket migration prohibition.
- Cross-cluster migration remains available through eligible first-stage destinations (LITTLE CPU0/1 and big CPU6). A destination gated by its own cluster's active stage is temporarily ineligible; this is a local destination restriction, not a ban on crossing clusters.
- The two modes and their thresholds are independent. Disabling one resets only that mode and restores its normal destination eligibility.

## Runtime commands

Enable Big mode at 100%:

```sh
echo 100 > /proc/sys/kernel/sched_big_single_core_threshold
echo 1 > /proc/sys/kernel/sched_big_single_core
```

Enable LITTLE pair mode at 100%:

```sh
echo 100 > /proc/sys/kernel/sched_little_pair_threshold
echo 1 > /proc/sys/kernel/sched_little_pair
```

Disable/reset each mode:

```sh
echo 0 > /proc/sys/kernel/sched_big_single_core
echo 0 > /proc/sys/kernel/sched_little_pair
```

Both thresholds accept integer percentages 0–100. The feature modes default to disabled. A stage already unlocked remains unlocked until its own mode is disabled; changing the threshold does not re-lock it.

## Build 132 source/audit record

Build 131 had failed in the tunable audit because the custom boolean sysctl handlers were not recognized as protected mode switches. Commit `92eaeb7c` adds `sched_big_single_core` and `sched_little_pair` to the protected set in `scripts/apply_tunable_limits.py`, preserving their intended 0/1 bounds and custom reset handlers. Build 132 then completed successfully.

The CI artifact includes these structural audit records:
- `big-single-core-audit.txt`
- `little-pair-scheduler-audit.txt`
- `scheduler-modes-audit.txt`

A passing structural audit does not establish that the phone boots or that the runtime policy behaves correctly.

## Device test checklist

1. Confirm the kernel boots on Redmi Note 11S 4G / MT6781.
2. Confirm all four sysctls exist; verify mode controls accept only 0/1 and thresholds accept 0–100.
3. With both modes disabled, verify normal scheduler migration.
4. Enable Big mode: verify CPU7 is gated below threshold and becomes eligible after CPU6 reaches it.
5. Enable LITTLE mode: verify pair 2–3 waits for both 0 and 1; pair 4–5 waits for both 2 and 3.
6. While either mode is active, test task movement between LITTLE and big clusters through eligible CPUs in both directions.
7. Disable each mode separately; verify its stage resets and normal migration returns. Re-enable and confirm it starts from the first stage.
8. Enable both simultaneously and verify their state/thresholds remain independent.

## Limitations

This policy covers ordinary CFS/HMP placement and migration; it is not hard CPU isolation. IRQs, RT/deadline tasks, affinity-pinned tasks, per-CPU kernel threads, and vendor-specific work may still execute on a gated CPU. Affinity-constrained tasks may use a gated CPU if no eligible CPU is in their allowed mask. Big mode fails open if CPU6 or CPU7 is inactive; LITTLE handling treats an offline predecessor as unavailable.

Do not promote this feature to a stable baseline until the user confirms boot and the device tests above pass.
