# Core Paire — build 132 audit notes

## Exact source revision

- Repository: `mmm13921/fleur-overclock`
- Branch: `little-pair-load`
- Commit: `92eaeb7c26f7015d21bbfcdc6dad46175a9df1da`
- Commit message: `Fix tunable audit for staged core mode switches`
- Workflow: [MEYS V7 Build #132](https://github.com/mmm13921/fleur-overclock/actions/runs/46352247078)
- Result: success (kernel compile and artifact packaging completed)

## Why build 131 failed

Build 131 failed in the tunable audit, not in kernel compilation. The audit treated the custom boolean sysctl handlers for `sched_big_single_core` and `sched_little_pair` as unsupported/unrecognized and incorrectly expected generic numeric upper-bound handling. Commit `92eaeb7c` adds both boolean mode switches to the protected sysctl set, retaining their intended 0..1 bounds and custom reset handlers.

## Controls

| Sysctl | Type/range | Default | Scope |
|---|---:|---:|---|
| `sched_big_single_core` | Boolean 0..1 | 0 | Big CPU7 gate |
| `sched_big_single_core_threshold` | Percentage 0..100 | 100 | Big CPU6 unlock threshold |
| `sched_little_pair` | Boolean 0..1 | 0 | LITTLE pair gate |
| `sched_little_pair_threshold` | Percentage 0..100 | 100 | LITTLE pair unlock threshold |

## Source-level behavior

- Big gate: ordinary CFS wake/fork placement and fair migration destination checks gate CPU7 only. CPU6 remains eligible.
- LITTLE gate: ordinary CFS wake/fork placement and fair migration destination checks gate CPUs 2–5 only while their stage is locked. CPUs 0–1 remain eligible.
- HMP custom destination selection and idle-pull paths also filter locked destinations.
- Stage unlock is latched until the corresponding mode is disabled.
- Each enable sysctl has a custom handler that resets only its own stage on disable.
- The two mode controls and thresholds are independent.

## Cross-cluster interpretation

There is no global migration ban or global affinity mask. Cross-cluster movement can still target eligible first-stage CPUs (CPU0/1 or CPU6). A currently gated destination remains unavailable because of its own cluster's local stage policy, regardless of the source cluster. Therefore the intended guarantee is that cluster-to-cluster migration remains available through eligible destinations, not that every CPU in a destination cluster is always eligible.

## Evidence and validation boundary

The build artifact includes `big-single-core-audit.txt`, `little-pair-scheduler-audit.txt`, and `scheduler-modes-audit.txt`, all reporting PASS. These are structural/source checks. Device boot, runtime migration, load thresholds, disable/reset behavior, and cross-cluster behavior still require manual validation on the Redmi Note 11S 4G / MT6781.

## Known limitations

- The policy covers ordinary CFS/HMP placement and migration; it is not CPU isolation.
- IRQ, RT/deadline, pinned-task, per-CPU kernel-thread, and vendor-specific work may still run on gated CPUs.
- Big gate fails open if CPU6 or CPU7 is inactive; affinity-constrained tasks that cannot use CPU6 are not blocked from CPU7.
- LITTLE treats an offline predecessor as unavailable; affinity-constrained tasks may use gated LITTLE CPUs.
- A successful CI build is not proof of bootability or runtime correctness.
