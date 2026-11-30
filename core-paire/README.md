# Core Paire — MT6781 staged core scheduling

Status: Build 132 compiled successfully; device boot/runtime validation is pending.

## Target and source

- Device: Redmi Note 11S 4G / fleur
- SoC: MediaTek MT6781 (Helio G96)
- CPU topology: LITTLE CPUs 0–5; big CPUs 6–7
- Kernel: Fleux V12, Linux 4.19.325
- Kernel release string: `4.19.325-MEYS-V7-LITTLE-PAIR`
- Build: MEYS V7, GitHub Actions run [#132](https://github.com/mmm13921/fleur-overclock/actions/runs/46352247078)
- Feature branch: `little-pair-load`
- Feature commit: [`92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`](https://github.com/mmm13921/fleur-overclock/commit/92eaeb7c26f7015d21bbfcdc6dad46175a9df1da)
- Build result: success
- Artifact: `MEYS-V7-LITTLE-PAIR`
- Artifact ID: `15346743129`
- Artifact SHA-256: `4850d924a977c7203bcbf72ab1f0f6856240d55dc94f6fd7d55149f5cd89f53f`
- Build manifest and structural audits are included in the Actions artifact.

## Feature design

This implementation provides two independent, opt-in scheduler modes. They gate ordinary CFS/HMP placement and migration destinations only; they do not offline CPUs or impose a global affinity mask.

### Big cluster: CPU6 first, CPU7 second

Controls:

- `/proc/sys/kernel/sched_big_single_core`: `0` disabled, `1` enabled; default `0`.
- `/proc/sys/kernel/sched_big_single_core_threshold`: integer percentage `0..100`; default `100`.

When enabled, CPU7 is excluded from ordinary CFS wake/fork placement and fair load-balance destinations while CPU6 is below the selected utilization threshold. The comparison is CPU6's `cpu_util(6)` relative to `capacity_of(6)`. When the threshold is reached, CPU7 becomes eligible and stays eligible until the mode is disabled. Disabling resets the stage.

### LITTLE cluster: pair-by-pair

Controls:

- `/proc/sys/kernel/sched_little_pair`: `0` disabled, `1` enabled; default `0`.
- `/proc/sys/kernel/sched_little_pair_threshold`: integer percentage `0..100`; default `100`.

Stages:

1. CPUs 0–1 are the first pair.
2. CPUs 2–3 are gated until **both** CPUs 0 and 1 independently reach the configured PELT load threshold.
3. CPUs 4–5 are gated until **both** CPUs 2 and 3 independently reach the threshold.

The LITTLE threshold is PELT load relative to each core's capacity; no frequency condition is used. Each unlocked stage remains eligible until the mode is disabled. Disabling resets the stage to CPUs 0–1.

## Cross-cluster migration guarantee

The staged gates are scoped to destinations inside their own cluster:

- Big mode gates only big CPU7. It does not gate CPU6.
- LITTLE mode gates only LITTLE CPUs 2–5 according to the pair stage. It does not gate CPUs 0–1.
- Neither mode installs a global CPU mask, globally rejects migrations, or blocks the scheduler's cross-cluster migration path.
- Cross-cluster placement remains possible through eligible first-stage CPUs (LITTLE 0–1 and big CPU6). A destination that is currently gated by its own cluster's mode remains ineligible until that cluster's stage unlocks; this is an intra-cluster destination gate, not a cross-cluster prohibition.
- HMP destination selection and idle-pull paths also honor the stage gates so alternate HMP paths do not bypass the staged policy.

Both modes can be enabled independently or together. Disabling one mode resets only its own stage and removes only its own destination restrictions. With both modes disabled, these custom gates return without restricting ordinary scheduler migration.

## Runtime examples

Enable big single-first mode at 100%:

```sh
echo 100 > /proc/sys/kernel/sched_big_single_core_threshold
echo 1 > /proc/sys/kernel/sched_big_single_core
```

Enable LITTLE pair mode at 100%:

```sh
echo 100 > /proc/sys/kernel/sched_little_pair_threshold
echo 1 > /proc/sys/kernel/sched_little_pair
```

Disable/reset either mode:

```sh
echo 0 > /proc/sys/kernel/sched_big_single_core
echo 0 > /proc/sys/kernel/sched_little_pair
```

Thresholds can be changed at runtime while a mode is enabled. A stage already unlocked remains unlocked until that mode is disabled; raising the threshold does not re-lock an unlocked stage.

## Structural audit and limitations

Build 132 contains passing structural audit records:

- `big-single-core-audit.txt`: PASS
- `little-pair-scheduler-audit.txt`: PASS
- `scheduler-modes-audit.txt`: PASS

These are source/build audits, not on-device proof. The build pipeline does not validate real scheduler placement, cross-cluster movement, sustained load, or boot stability on hardware.

This is not hard CPU isolation. IRQs, RT/deadline tasks, affinity-pinned tasks, per-CPU kernel threads, and vendor-specific kernel work may still execute on a gated CPU. The Big mode fails open if CPU6 or CPU7 is inactive; LITTLE treats an offline predecessor as unavailable to avoid deadlock. Affinity-constrained tasks may still use a gated CPU when no eligible predecessor core is allowed.

## Device validation checklist

After flashing, first confirm boot and verify the four sysctls exist and accept their documented ranges. Then test:

1. Both modes disabled: confirm normal cross-cluster and intra-cluster migration.
2. Big mode enabled: keep CPU6 below threshold and verify ordinary fair work prefers CPU6 over CPU7; raise CPU6 to threshold and verify CPU7 becomes eligible.
3. LITTLE mode enabled: verify CPU2–3 remain gated until both CPU0 and CPU1 reach threshold; verify CPU4–5 remain gated until both CPU2 and CPU3 reach threshold.
4. While each gate is active, verify tasks can still migrate between LITTLE and big clusters through eligible first-stage CPUs.
5. Disable each mode independently and verify normal migration returns immediately; re-enable and confirm the stage restarts from the first stage.
6. Test both modes enabled simultaneously and verify their thresholds/stages remain independent.

Do not mark this feature as device-validated or stable until these checks pass on the target phone.
