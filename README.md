# MEYS V7 — Redmi Note 11S 4G (fleur)

Custom kernel project for MediaTek MT6781 / Helio G96, based on Fleux.

**Last device-confirmed scheduler baseline:** MEYS V7 LITTLE PAIR, Build 132 (user-confirmed boot).

**Latest experimental candidate:** Build 150 — CI compile and AnyKernel3 packaging succeeded; device boot is not yet confirmed.

- [Core-pair scheduler documentation](core-pair/README.md)
- [Build 150 detailed record](core-pair/build-150-record.md)
- [Current project state and full troubleshooting knowledge](knowledge/current-state.md)
- [Kernel project knowledge index](knowledge/README.md)
- [Build history and baselines](knowledge/build-baselines.md)
- [Mandatory preflight before every build](knowledge/preflight.md)
- [Runtime CPU capacity margin sysctl](docs/cpu-capacity-margin-sysctl.md)

Latest scheduler feature candidate:
- [GitHub Actions Build 150](https://github.com/mmm13921/fleur-overclock/actions/runs/46358853561)
- Source commit: `a1848b6846bb50beff3fa692be9a68bbf52d0514`
- Shared controls: `/proc/sys/kernel/sched_single_mode` and `/proc/sys/kernel/sched_single_threshold`.
- Follow-up manifest correction: commit `21740f3a6d85cc29dcba8d237c85aeff9b93defb`; [Build 151](https://github.com/mmm13921/fleur-overclock/actions/runs/46360115940) is running.

Every kernel change must be committed and followed by an experimental build. CI, packaging, boot, and runtime validation are recorded as separate results.

**Based on Fleux** — https://github.com/daliboss/Fleux
