# Core Pair — Build 132 detailed record (historical)

> Build 132 was confirmed booted by the user. It is the last device-confirmed checkpoint for this scheduler feature, but its fixed-order LITTLE policy and separate controls were superseded by Build 150. Build 150 CI success does not imply Build 150 boot confirmation.

## Provenance
- Build: MEYS V7 LITTLE PAIR, Actions run #132
- Run URL: https://github.com/mmm13921/fleur-overclock/actions/runs/46352247078
- Branch: little-pair-load
- Source commit: 92eaeb7c26f7015d21bbfcdc6dad46175a9df1da
- Artifact name: MEYS-V7-LITTLE-PAIR
- Artifact ID: 15346743129
- Artifact SHA-256: 4850d924a977c7203bcbf72ab1f0f6856240d55dc94f6fd7d55149f5cd89f53f
- Result: CI build succeeded; user subsequently confirmed that Build 132 booted. The later Build 150 implementation supersedes this policy.

## Build 131 failure and correction
Build 131 stopped in the tunable audit. The audit did not recognize the custom handlers for the two boolean scheduler mode switches and complained about missing upper-bound treatment. The fix adds both mode sysctls to the protected set in scripts/apply_tunable_limits.py:
- sched_big_single_core
- sched_little_pair

Their intended boolean bounds (0..1) and custom stage-reset handlers are retained. The fix was committed as 92eaeb7c26f7015d21bbfcdc6dad46175a9df1da and triggered Build 132.

## Historical runtime interface (superseded by Build 150 shared controls)
- sched_big_single_core: boolean 0/1, default 0.
- sched_big_single_core_threshold: integer 0..100, default 100.
- sched_little_pair: boolean 0/1, default 0.
- sched_little_pair_threshold: integer 0..100, default 100.

## Scheduling behavior
Big cluster: CPU6 is the first-stage core. CPU7 is gated as a CFS/HMP destination while CPU6 is below the selected PELT utilization percentage. Unlock is latched until Big mode is disabled.

LITTLE cluster: CPU0–1 are first pair. CPU2–3 unlock only after both CPUs 0 and 1 reach threshold. CPU4–5 unlock only after both CPUs 2 and 3 reach threshold. Unlock is latched until LITTLE mode is disabled.

Each mode has its own enable switch, threshold, and reset state. Disabling one mode should not reset or interfere with the other.

## Cross-cluster migration intent
No global mask or global migration ban is introduced. The Big gate applies to CPU7 only; the LITTLE gate applies to gated LITTLE destinations 2–5 only. CPU0/1 and CPU6 remain first-stage eligible destinations. Cross-cluster migration is therefore expected to remain possible through these eligible CPUs. A CPU that is currently gated by its own cluster's stage remains unavailable as a destination until unlocked. Verify both directions on the device.

## Evidence boundary and known limitations
CI structural audits are not runtime evidence. Device boot, sysctl behavior, load thresholds, latched unlock, disable/reset, independent modes, and cross-cluster migration must be tested on hardware. IRQs, RT/deadline tasks, pinned tasks, per-CPU kernel threads and vendor-specific activity are outside ordinary CFS placement gating. This is not hard isolation.
