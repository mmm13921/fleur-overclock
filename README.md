# MEYS V7 — Redmi Note 11S 4G (fleur)

Custom kernel project for MediaTek MT6781 / Helio G96, based on Fleux.

**Current stable baseline:** MEYS V7, Linux 4.19.325-MEYS-V7. User-confirmed boot on 2026-11-30.

- [Current project state and full troubleshooting knowledge](knowledge/current-state.md)
- [Kernel project knowledge index](knowledge/README.md)
- [Build history and baselines](knowledge/build-baselines.md)
- [Mandatory preflight before every build](knowledge/preflight.md)
- [Runtime CPU capacity margin sysctl](docs/cpu-capacity-margin-sysctl.md)

Latest accepted build:
- [GitHub Actions run 46319173094](https://github.com/mmm13921/fleur-overclock/actions/runs/46319173094)
- Source commit: `463c8c356f47c9becb8cefaaffadae906b078a1f`
- New runtime control: `/proc/sys/kernel/sched_capacity_margin` (0..4096, default 1280).

Every kernel change must be committed and followed by an experimental build. CI, packaging, boot, and runtime validation are recorded as separate results.

**Based on Fleux** — https://github.com/daliboss/Fleux
