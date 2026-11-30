# Build note: MT6781 Big-core single-first mode

Baseline before this experiment: MEYS V7.1, commit 463c8c356f47c9becb8cefaaffadae906b078a1f, Actions run 46319173094.

Experiment branch: sched-minus-one.

The feature gates CPU7 (the second MT6781 big core) for ordinary CFS tasks until CPU6 (the first big core) reaches the selected scheduler utilization threshold. Default threshold is 100; allowed runtime values are 95..100. The feature is opt-in and defaults disabled.

Runtime controls:
- /proc/sys/kernel/sched_big_single_core: 0=off, 1=on.
- /proc/sys/kernel/sched_big_single_core_threshold: 95..100, default 100.

Implementation layers:
- Fair wake/fork placement redirects CPU7 selections to CPU6 while the gate is active, if CPU6 is allowed by the task affinity.
- Fair load balancing rejects CPU7 as a destination for eligible CFS tasks while gated.
- Fleur HMP forced up-migration redirects a CPU7 destination to CPU6 while allowed.
- Fleur HMP idle-pull does not pull ordinary work onto CPU7 while gated.

Important limits:
- CPU7 is not offlined. IRQs, per-CPU kernel threads, RT/deadline work, affinity-pinned tasks and vendor-specific kernel activity may still execute there.
- Existing tasks on CPU7 are not synchronously force-migrated at sysctl write time; fair balancing is expected to drain eligible CFS tasks.
- Gate fails open if CPU6 or CPU7 is inactive.
- CI success is not device validation. The feature must not become the stable baseline until the user confirms boot and tests utilization/placement on the Redmi Note 11S 4G MT6781.

Documentation: docs/big-single-core-mode.md.
