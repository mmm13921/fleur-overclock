# Complete Repository Change History — First Build to Latest

**Repository:** https://github.com/mmm13921/fleur-overclock  
**Coverage:** all commits reachable from `main`, beginning with the first kernel-builder/baseline-build commit and ending at the latest `main` commit observed during this audit.  
**First build commit:** `624aa5665b49b327f0b936492597dc759512dd90` — Add Fleux Kernel Builder MCP and baseline CI (2026-11-02).  
**Latest main commit at audit time:** `9002ca2933449b7c46f6e02e6fdf0a6ab9bab1b1` — docs: add complete post-Build 6 kernel change inventory (2026-12-25).  
**Commit index:** 509 commits, including the first build commit; 508 subsequent commits after that baseline.  
**Branch inventory:** `main`, `MEYS-6.18`, `MEYS-V9.0`, `MEYS-V9.1`, `MEYS-V9.2`, `test/meys-v9.2-arm64-backports`, `test/meys-v9.2-cpu-effective`, `test/meys-v9.2-cpu-software`.

## Important scope note

This document is no longer limited to V9.2 or Build #6. It is the chronological commit index for the repository's entire `main` history from the first build commit to the latest main commit. It includes kernel-source edits, patches, scripts, build systems, GitHub Actions, packaging, releases, tests, documentation, archives, and repository housekeeping whenever those changes were committed to `main`.

A commit title is only a short label. Each linked commit opens GitHub's exact changed-file list and patch. The index deliberately links every commit rather than guessing at code behavior from titles alone. Some commits are merges, archival copies, metadata updates, or workflow-only changes; these are still part of the repository history and are retained.

## Main work areas represented in the history

The following groups are derived from the committed change history. They are categories, not a claim that every experiment was merged into the current V9.2 kernel.

### Build system, toolchain, and hosting
- Initial Fleux kernel builder/MCP service, pinned source submodules, baseline CI, and reproducible build infrastructure.
- Clang/LLVM toolchain pinning and checksum/Gitiles verification, including compiler-version-specific build workflows.
- Build-script fixes, kernel/DTB packaging, image validation, manifest/source-patch hashing, and AnyKernel3 packaging.
- Render deployment, secure MCP bearer-token handling, ChatGPT OAuth setup guidance, and hosting documentation.
- Workflow trigger controls, duplicate-build prevention, run cleanup, successful-run retention, and manual-only legacy workflows.

### Kernel build profiles, releases, and device compatibility
- Baseline Fleux builds and multiple MEYS release tracks, from early builds through V3/V4/V5/V7/V8/V9 and V9.1/V9.2.
- Experimental Beta 1/Beta 2 and OC1/OC2/OC3 CPU-frequency/OPP profiles, including 2.1GHz and 2.2GHz experiments.
- GPU-only Mali 1100MHz experiment and build queue.
- Release notes, changelogs, verified release publication, stable/prerelease workflows, release checksums, and device-ID installer fixes.
- HyperOS compatibility profile and installer, filesystem/Kconfig alignment, KernelSU hook compatibility, and source audits.

### CPU, scheduler, and topology work
- CFS scheduler experiments, including `sched_nr_latency=1`, associated patchers, audit scripts, build scripts, and AnyKernel installers.
- HMP/EAS/hybrid scheduler experiments and mode/affinity integration work.
- Core-pair/topology experiments, VSMT design and implementation documentation, and virtual CPU/sysfs topology work.
- Scheduler control/sysctl validation, type-aware sentinel handling, range/limit preservation, and scheduler failure analysis.
- Linux 6.18 EEVDF research and backport work, including patch series, audit scripts, stage validation, and archived source artifacts.
- MEYS V9.1 EEVDF staged implementation and validation history where represented in main.

### Memory, storage, filesystem, and BPF
- Fleux V12 Android BPF/eBPF integration kit, source patch, config fragment, apply/check scripts, and documentation.
- Cgroup v2 kernel configuration and validation, including dependent build workflows.
- F2FS, VFS, mount, Project ID, filesystem compatibility, and official SEA donor/backport audits.
- ZRAM compression backend changes, including DEFLATE-related source/configuration changes where committed.
- Storage/project-ID compatibility research and scripts.

### Modem, power, and thermal diagnostics
- MT6781 modem power-management compatibility patcher and DPMAIF resume-path investigation/guard work.
- SEA modem noirq hook testing and restoration/reversion commits.
- SSPM/LVTS diagnostic workflows, logging, audit scripts, and installer metadata.
- CPU OPP, SSPM PVT, active DTB DOE table checks for overclock experiments.
- Thermal-safety documentation and diagnostics; the history includes experiments and reversions, so do not assume a diagnostic branch disables protections in the current release.

### Documentation, audit records, and repository maintenance
- README and repository map/index updates.
- Compiler, VSMT, BPF, CPU topology, scheduler, EEVDF, filesystem, modem, and release documentation.
- Historical build/test reports, boot-confirmation records, regression/failure analyses, and project knowledge-base snapshots.
- Branch-history preservation, archived branch-specific patches/scripts, and branch cleanup tooling.
- `ali changes/` documentation directory and this complete history index.

## First-build baseline and exact chronological commit ledger

The first three repository commits precede the first kernel-builder build. They are not included in the post-first-build ledger:
- Initial commit: `2ea675ab9cebf053d8cdb9b39230bef55d5878c4`
- Repository write-access verification: `4942c98f5e6d60403c032a5ef9693412da27aed0`
- Removal of temporary permission check: `a322006de5dbba5db547b8c3a4b5293b5a8c9421`

The first build baseline is item 1 below. Every subsequent main-branch commit found in the repository's paginated history is listed, newest audit endpoint included.

1. [Add Fleux Kernel Builder MCP and baseline CI](https://github.com/mmm13921/fleur-overclock/commit/624aa5665b49b327f0b936492597dc759512dd90) — `624aa5665b49b327f0b936492597dc759512dd90`
2. [ci: pin clang r563880c archive to verified Gitiles commit](https://github.com/mmm13921/fleur-overclock/commit/89ff8317da28bf25c5b99f8be342af9d1916a1c3) — `89ff8317da28bf25c5b99f8be342af9d1916a1c3`
3. [deploy: add secure Render Blueprint for MCP service](https://github.com/mmm13921/fleur-overclock/commit/d9855f6a8d6f32813c0bd0d73bf13a61d19d4639) — `d9855f6a8d6f32813c0bd0d73bf13a61d19d4639`
4. [deploy: collect MCP bearer token securely during Render setup](https://github.com/mmm13921/fleur-overclock/commit/4fb76543425289718f6f671f46f01fa965de49c7) — `4fb76543425289718f6f671f46f01fa965de49c7`
5. [docs: add secure Render MCP deployment instructions](https://github.com/mmm13921/fleur-overclock/commit/ff940e8830fb78027dd561bab1bd3bc8584ba433) — `ff940e8830fb78027dd561bab1bd3bc8584ba433`
6. [ci: fetch pinned clang toolchain from checksum-verified release asset](https://github.com/mmm13921/fleur-overclock/commit/8dfbf4f0d909e9ba1c0799d1b93ecadf5e1bae9a) — `8dfbf4f0d909e9ba1c0799d1b93ecadf5e1bae9a`
7. [docs: clarify ChatGPT OAuth and plan compatibility](https://github.com/mmm13921/fleur-overclock/commit/822578801bf7de2b61d27186da87569ec4701de0) — `822578801bf7de2b61d27186da87569ec4701de0`
8. [docs: distinguish generic MCP hosting from ChatGPT OAuth setup](https://github.com/mmm13921/fleur-overclock/commit/9314828f5d0b06e845233386636635faa488137b) — `9314828f5d0b06e845233386636635faa488137b`
9. [deploy: let Render supply the web service port](https://github.com/mmm13921/fleur-overclock/commit/b197697a4c54dca1ae339caa61ecd453f52aadf8) — `b197697a4c54dca1ae339caa61ecd453f52aadf8`
10. [build: initialize pinned Fleux kernel submodules](https://github.com/mmm13921/fleur-overclock/commit/243c16e45dbc23cb5323bba2c3a26fa3bd1ee48a) — `243c16e45dbc23cb5323bba2c3a26fa3bd1ee48a`
11. [Add guarded Beta 1 2.1GHz stock-voltage patch](https://github.com/mmm13921/fleur-overclock/commit/b153d116056bece6530addc00734b38e3f9250f9) — `b153d116056bece6530addc00734b38e3f9250f9`
12. [Add experimental Beta 1 build profile support](https://github.com/mmm13921/fleur-overclock/commit/23113e3bdb467384976fc330d960479e41bc7bb0) — `23113e3bdb467384976fc330d960479e41bc7bb0`
13. [Document Beta 1 experimental release limits](https://github.com/mmm13921/fleur-overclock/commit/632734c8d01d2a9dd0e45003023aa25396925807) — `632734c8d01d2a9dd0e45003023aa25396925807`
14. [Add experimental 2.1GHz Beta 1 build and release workflow](https://github.com/mmm13921/fleur-overclock/commit/78740c4860088e0f745f42e3e838f7a0f2221c9f) — `78740c4860088e0f745f42e3e838f7a0f2221c9f`
15. [Revise README with deployment and safety updates](https://github.com/mmm13921/fleur-overclock/commit/ff77ec923e6ccab8fc0908ac399cd9974055dec0) — `ff77ec923e6ccab8fc0908ac399cd9974055dec0`
16. [kernel: add coordinated MT6781 2.2GHz Beta 2 OPP patch](https://github.com/mmm13921/fleur-overclock/commit/f9c32ddab845272637f1a4db33c9af70a7cf5b48) — `f9c32ddab845272637f1a4db33c9af70a7cf5b48`
17. [package: add fleur Beta 2 AnyKernel3 installer](https://github.com/mmm13921/fleur-overclock/commit/604408bcb2d5ff6c61324c73df5820707e237678) — `604408bcb2d5ff6c61324c73df5820707e237678`
18. [docs: add Fleux Beta 2 release notes](https://github.com/mmm13921/fleur-overclock/commit/0db3f0b500950673ae13c2d6b60785798d3098e2) — `0db3f0b500950673ae13c2d6b60785798d3098e2`
19. [docs: document Beta 2 OPP and SSPM audit](https://github.com/mmm13921/fleur-overclock/commit/d1a6c8315800a6bfb152efa0378585dc09adbb68) — `d1a6c8315800a6bfb152efa0378585dc09adbb68`
20. [build: add coordinated Beta 2 kernel profile](https://github.com/mmm13921/fleur-overclock/commit/82578f6086bae00ef7b614cd14b15d31d53e832d) — `82578f6086bae00ef7b614cd14b15d31d53e832d`
21. [ci: add Beta 2 2.2GHz AnyKernel3 build and release workflow](https://github.com/mmm13921/fleur-overclock/commit/4a800d9870e2d5d23ad952dcf48011e79276a1e5) — `4a800d9870e2d5d23ad952dcf48011e79276a1e5`
22. [kernel: fix shell variable expansion in Beta 2 patcher](https://github.com/mmm13921/fleur-overclock/commit/962b2e458fba8d5e86c917f2bc30e1986b7e9535) — `962b2e458fba8d5e86c917f2bc30e1986b7e9535`
23. [build: fix shell parameter expansion in build script](https://github.com/mmm13921/fleur-overclock/commit/d9c6d3fc86aa6b90e7a9074990015fb69da99f2a) — `d9c6d3fc86aa6b90e7a9074990015fb69da99f2a`
24. [ci: fix GitHub expressions and asset array expansion](https://github.com/mmm13921/fleur-overclock/commit/c3d4d5dbc47fe7809f2ed69e58445a494e27b197) — `c3d4d5dbc47fe7809f2ed69e58445a494e27b197`
25. [fix: resolve VPROC conversion from cpufreq headers](https://github.com/mmm13921/fleur-overclock/commit/5525fe3652cf5c5d2975e63640068d715c4cb2be) — `5525fe3652cf5c5d2975e63640068d715c4cb2be`
26. [Fix AnyKernel3 device check for fleur aliases](https://github.com/mmm13921/fleur-overclock/commit/5a9a87442ffcf1f6be78a8265fb585b67d03f0e8) — `5a9a87442ffcf1f6be78a8265fb585b67d03f0e8`
27. [build: add OC1 2.2GHz fleur kernel profile and release workflow](https://github.com/mmm13921/fleur-overclock/commit/2162b222dc3f5a8a85806d8fe533a076c46e612d) — `2162b222dc3f5a8a85806d8fe533a076c46e612d`
28. [fix: hash OC1 source patch in build manifest](https://github.com/mmm13921/fleur-overclock/commit/6d04166e26b0a49689ea806f0d7ec64880367d1d) — `6d04166e26b0a49689ea806f0d7ec64880367d1d`
29. [Add OC1 AnyKernel device-ID hotfix installer](https://github.com/mmm13921/fleur-overclock/commit/574115db940420027461f32202235320e5a2af92) — `574115db940420027461f32202235320e5a2af92`
30. [Add separate OC1 2.2GHz AnyKernel hotfix build workflow](https://github.com/mmm13921/fleur-overclock/commit/a7fa86e6483ddad96b10717d9cb535c2af99873b) — `a7fa86e6483ddad96b10717d9cb535c2af99873b`
31. [fix: enable MT6781 DOE B-table ingestion for OC1](https://github.com/mmm13921/fleur-overclock/commit/34f5006d07762b55843b2395aff04ce807e256d2) — `34f5006d07762b55843b2395aff04ce807e256d2`
32. [fix: correct OC1 patch script shell parameter expansion](https://github.com/mmm13921/fleur-overclock/commit/9e560a518e23d61e9c4ba67985c0dc6b9ae81db6) — `9e560a518e23d61e9c4ba67985c0dc6b9ae81db6`
33. [build: verify OC1 CPU OPP, SSPM PVT and active DTB DOE tables](https://github.com/mmm13921/fleur-overclock/commit/676666be510230e7b2025c930109240a0b5e96a1) — `676666be510230e7b2025c930109240a0b5e96a1`
34. [docs: explain OC1 DOE activation and image-level OPP audit](https://github.com/mmm13921/fleur-overclock/commit/28082622f950321fb4266e2c2b43611bc90465ba) — `28082622f950321fb4266e2c2b43611bc90465ba`
35. [ci: prevent duplicate builds on shared builder changes](https://github.com/mmm13921/fleur-overclock/commit/5b428b52ac04efea9039794ce714c4d900509840) — `5b428b52ac04efea9039794ce714c4d900509840`
36. [ci: prevent duplicate builds on shared builder changes](https://github.com/mmm13921/fleur-overclock/commit/6f7ca7bb428e4af5980e6915abcdd423e4838806) — `6f7ca7bb428e4af5980e6915abcdd423e4838806`
37. [ci: prevent duplicate builds on shared builder changes](https://github.com/mmm13921/fleur-overclock/commit/710984b36fe44946654e5c4f86121808202a034c) — `710984b36fe44946654e5c4f86121808202a034c`
38. [ci: remove duplicate OC1 workflow; keep hotfix pipeline](https://github.com/mmm13921/fleur-overclock/commit/1e20dc3c84d6b9cd21e5f15847e514ce1ad65f00) — `1e20dc3c84d6b9cd21e5f15847e514ce1ad65f00`
39. [ci: make legacy and baseline builds manual-only](https://github.com/mmm13921/fleur-overclock/commit/05de6550c25403d2be5de760a3befbf49194b3fd) — `05de6550c25403d2be5de760a3befbf49194b3fd`
40. [ci: make legacy and baseline builds manual-only](https://github.com/mmm13921/fleur-overclock/commit/36a4b65013c6184848b59a7394ced461ada0c018) — `36a4b65013c6184848b59a7394ced461ada0c018`
41. [ci: make legacy and baseline builds manual-only](https://github.com/mmm13921/fleur-overclock/commit/bbbdcf6e6388e7a27753f4fc232c28c9b1c43b6b) — `bbbdcf6e6388e7a27753f4fc232c28c9b1c43b6b`
42. [Remove obsolete Beta 1 files](https://github.com/mmm13921/fleur-overclock/commit/01fe943470f8361edae653f129d57c62338da714) — `01fe943470f8361edae653f129d57c62338da714`
43. [Remove obsolete Beta 2 files](https://github.com/mmm13921/fleur-overclock/commit/7a587003a6da3c57561918bb8a2e0b7379c87184) — `7a587003a6da3c57561918bb8a2e0b7379c87184`
44. [Remove obsolete Beta 1 files](https://github.com/mmm13921/fleur-overclock/commit/f4e9836f22475b9c747d3a8dda19daca8a04285f) — `f4e9836f22475b9c747d3a8dda19daca8a04285f`
45. [Remove obsolete Beta 2 files](https://github.com/mmm13921/fleur-overclock/commit/6dc6f6913227535e4ab27ab9667eafd3a682ebe1) — `6dc6f6913227535e4ab27ab9667eafd3a682ebe1`
46. [Remove obsolete Beta 2 files](https://github.com/mmm13921/fleur-overclock/commit/6381744f27fe6e29b3517e717c897dc51af678e9) — `6381744f27fe6e29b3517e717c897dc51af678e9`
47. [Remove obsolete Beta 1 files](https://github.com/mmm13921/fleur-overclock/commit/6ff248236e979bde2f2eae9e282ac2ad1fee740f) — `6ff248236e979bde2f2eae9e282ac2ad1fee740f`
48. [Remove obsolete Beta 2 files](https://github.com/mmm13921/fleur-overclock/commit/b459e1635fc0fb9a59fdf1573ad4fb8d52e5a4e0) — `b459e1635fc0fb9a59fdf1573ad4fb8d52e5a4e0`
49. [Add prominent homepage link to OC1 Hotfix release](https://github.com/mmm13921/fleur-overclock/commit/2c82129c8e3b5911069f20e220accb3f1b94605d) — `2c82129c8e3b5911069f20e220accb3f1b94605d`
50. [Build Fleux OC2 with coordinated 2.2GHz big-cluster OPP](https://github.com/mmm13921/fleur-overclock/commit/714593b02b957442b2c52a14e4cf6e4b6088dc16) — `714593b02b957442b2c52a14e4cf6e4b6088dc16`
51. [Set OC2 as latest release in README](https://github.com/mmm13921/fleur-overclock/commit/d633500b23009c0a38192e61223f63b4436bfcd8) — `d633500b23009c0a38192e61223f63b4436bfcd8`
52. [docs: document full MT6781 2.2GHz CPU DVFS audit](https://github.com/mmm13921/fleur-overclock/commit/363ab59f39f527f8e73f8da7fc2879eb2da86f6d) — `363ab59f39f527f8e73f8da7fc2879eb2da86f6d`
53. [Rebuild OC2 with coordinated CPU6/CPU7 2.2GHz port-mode data](https://github.com/mmm13921/fleur-overclock/commit/48bc3b09ca78745c25d032ea41a3846e4fde9db2) — `48bc3b09ca78745c25d032ea41a3846e4fde9db2`
54. [Add Fleux OC3 2.2GHz build and release pipeline](https://github.com/mmm13921/fleur-overclock/commit/290f49a44a04862112b3c53d15800ba896d2d12e) — `290f49a44a04862112b3c53d15800ba896d2d12e`
55. [Add Fleux OC3 2.2GHz build and release pipeline](https://github.com/mmm13921/fleur-overclock/commit/8a40f83353ac0a05ffd479d2c96eb0f49b3de116) — `8a40f83353ac0a05ffd479d2c96eb0f49b3de116`
56. [Add Mali GPU 1100MHz build](https://github.com/mmm13921/fleur-overclock/commit/250ae1ed1a837db534e9243ef613a9b5cf1661a3) — `250ae1ed1a837db534e9243ef613a9b5cf1661a3`
57. [Add pending GPU OC build queue](https://github.com/mmm13921/fleur-overclock/commit/97652ea21eab331613e92193ee9421359091ea5b) — `97652ea21eab331613e92193ee9421359091ea5b`
58. [Add fixed sched_nr_latency=1 source patch](https://github.com/mmm13921/fleur-overclock/commit/efb99bca4e496c5d89399f15c18c8c6b685d4942) — `efb99bca4e496c5d89399f15c18c8c6b685d4942`
59. [Add stock Fleux sched_nr_latency=1 build script](https://github.com/mmm13921/fleur-overclock/commit/600ad647b44f77c7187f6433aaaaf48a34415a49) — `600ad647b44f77c7187f6433aaaaf48a34415a49`
60. [Add AnyKernel3 installer for sched_nr_latency=1 build](https://github.com/mmm13921/fleur-overclock/commit/c6510afecb7111c329ca43e2ee9537a4eeda6c9d) — `c6510afecb7111c329ca43e2ee9537a4eeda6c9d`
61. [Document Fleux sched_nr_latency=1 test build](https://github.com/mmm13921/fleur-overclock/commit/ce52ed2e86ef2cb3cff6a1bde7d770523ef326a0) — `ce52ed2e86ef2cb3cff6a1bde7d770523ef326a0`
62. [Add manual Fleux scheduler NR1 kernel build workflow](https://github.com/mmm13921/fleur-overclock/commit/06491edaf2d9894c54e440ff54fca6062bca42f9) — `06491edaf2d9894c54e440ff54fca6062bca42f9`
63. [Build explicit Fleux v5 Image.gz-dtb target](https://github.com/mmm13921/fleur-overclock/commit/a921288812fcf3cfde72e8d3d22414ae1d0f78fb) — `a921288812fcf3cfde72e8d3d22414ae1d0f78fb`
64. [Harden CFS sched_nr_latency v5 patch audit](https://github.com/mmm13921/fleur-overclock/commit/6e97a9c3fef39b02c3216b9425c4ddc828742f38) — `6e97a9c3fef39b02c3216b9425c4ddc828742f38`
65. [Document Fleux v5 CFS NR1 build source](https://github.com/mmm13921/fleur-overclock/commit/ccc5b332cbf5fb72e9e7b58365a955397a2f51dd) — `ccc5b332cbf5fb72e9e7b58365a955397a2f51dd`
66. [Build Fleux v5 CFS sched_nr_latency=1 on push](https://github.com/mmm13921/fleur-overclock/commit/b37fdc22b2bfe6eca8adf281d5f9f72dfc02f675) — `b37fdc22b2bfe6eca8adf281d5f9f72dfc02f675`
67. [Fix Fleux v5 unregistered submodule checkout](https://github.com/mmm13921/fleur-overclock/commit/2bd5fb0babc7c5e15c238b2efd9e5d7b65e966b1) — `2bd5fb0babc7c5e15c238b2efd9e5d7b65e966b1`
68. [Fix Fleux v5 Baseband Guard dependency setup](https://github.com/mmm13921/fleur-overclock/commit/a5c63473051aae6406e26cd41a445832663ac02a) — `a5c63473051aae6406e26cd41a445832663ac02a`
69. [Handle empty uninitialized Baseband Guard gitlink directory](https://github.com/mmm13921/fleur-overclock/commit/c18177f5ec3de9e585e9409ac0fac3e04aa3e492) — `c18177f5ec3de9e585e9409ac0fac3e04aa3e492`
70. [Run Baseband Guard setup from kernel source root](https://github.com/mmm13921/fleur-overclock/commit/e41457bdd6aa0e9fee20a7c5301abeb7b6cef7d9) — `e41457bdd6aa0e9fee20a7c5301abeb7b6cef7d9`
71. [Fix fleur Boot v2 kernel and DTB packaging](https://github.com/mmm13921/fleur-overclock/commit/bb91f790b0f35ed7ac91e7fb922b8fd820d34053) — `bb91f790b0f35ed7ac91e7fb922b8fd820d34053`
72. [Trim Baseband guard trailing blank lines](https://github.com/mmm13921/fleur-overclock/commit/de69b65dab70c7ec5e5720c3d6c2c934d40f873d) — `de69b65dab70c7ec5e5720c3d6c2c934d40f873d`
73. [Rebuild NR1 with separated kernel and DTB packaging](https://github.com/mmm13921/fleur-overclock/commit/e6c6048aa3bf0d83db96a1d69b4f43e98fdedb93) — `e6c6048aa3bf0d83db96a1d69b4f43e98fdedb93`
74. [Add SSPM thermal-throttle-off diagnostic build script](https://github.com/mmm13921/fleur-overclock/commit/bd73d5bd2c901401003a81784f27466996b9c567) — `bd73d5bd2c901401003a81784f27466996b9c567`
75. [Add AnyKernel installer for SSPM throttle diagnostic build](https://github.com/mmm13921/fleur-overclock/commit/98b2d84aa8ae513d6d56dd111757993016375038) — `98b2d84aa8ae513d6d56dd111757993016375038`
76. [Document SSPM thermal throttle diagnostic test and safeguards](https://github.com/mmm13921/fleur-overclock/commit/809745111c15ddac6d0826554f55aa52289ad935) — `809745111c15ddac6d0826554f55aa52289ad935`
77. [Add isolated SSPM thermal-throttle-off diagnostic workflow](https://github.com/mmm13921/fleur-overclock/commit/b6192ac335f0720476e17d206aa7c4a37de3ce67) — `b6192ac335f0720476e17d206aa7c4a37de3ce67`
78. [Add LVTS diagnostic logging to SSPM throttle-off test](https://github.com/mmm13921/fleur-overclock/commit/ce8904caa7bf1f8c00f22398753636c2f2d3b169) — `ce8904caa7bf1f8c00f22398753636c2f2d3b169`
79. [Document LVTS diagnostic and preserved hardware protection](https://github.com/mmm13921/fleur-overclock/commit/48150bbf6b9bb51ea975ca821ae50582389bebeb) — `48150bbf6b9bb51ea975ca821ae50582389bebeb`
80. [Label installer as LVTS diagnostic SSPM throttle test](https://github.com/mmm13921/fleur-overclock/commit/44ff685c7d1826225e780276f57a2ce3bcafa75f) — `44ff685c7d1826225e780276f57a2ce3bcafa75f`
81. [Keep LVTS diagnostic C declarations GNU89-compatible](https://github.com/mmm13921/fleur-overclock/commit/211d828daaaeeda4d2173c9cf5c23ecaad0bbfef) — `211d828daaaeeda4d2173c9cf5c23ecaad0bbfef`
82. [Run LVTS diagnostic and SSPM throttle test workflow](https://github.com/mmm13921/fleur-overclock/commit/5022bf8895cb229f67d63fbaac3ebd7cba465982) — `5022bf8895cb229f67d63fbaac3ebd7cba465982`
83. [Correct LVTS diagnostic source anchors](https://github.com/mmm13921/fleur-overclock/commit/8d8f86f05eadd9979b875a0cfe1329219edd5e7e) — `8d8f86f05eadd9979b875a0cfe1329219edd5e7e`
84. [Add cgroup v2 kernel config and validation](https://github.com/mmm13921/fleur-overclock/commit/d8ff38d104b4e23c02cfb428ca6bcfdd5e218205) — `d8ff38d104b4e23c02cfb428ca6bcfdd5e218205`
85. [Enable and audit Fleux cgroup v2 configuration](https://github.com/mmm13921/fleur-overclock/commit/a5be5befa9a6f0712661700257a806cc8d1b1c69) — `a5be5befa9a6f0712661700257a806cc8d1b1c69`
86. [Update Fleux workflow for latest source and cgroup v2](https://github.com/mmm13921/fleur-overclock/commit/9bc7fabba451d0af71fe9b3a814275d57baf5b6a) — `9bc7fabba451d0af71fe9b3a814275d57baf5b6a`
87. [Fix RDMA cgroup source validation](https://github.com/mmm13921/fleur-overclock/commit/ee38e53e0642dc4f2304f9dcac2205299acfac7a) — `ee38e53e0642dc4f2304f9dcac2205299acfac7a`
88. [Apply cgroup v2 config to build_gpu1100.sh](https://github.com/mmm13921/fleur-overclock/commit/4020655563079481991123d683308bcfad0e581d) — `4020655563079481991123d683308bcfad0e581d`
89. [Apply cgroup v2 config to build_sched_nr_latency_1.sh](https://github.com/mmm13921/fleur-overclock/commit/797106d515ba810e0e424d20f9c16382a5480ca6) — `797106d515ba810e0e424d20f9c16382a5480ca6`
90. [Apply cgroup v2 config to build_sspm_thermal_throttle_off.sh](https://github.com/mmm13921/fleur-overclock/commit/072e9be71c9082294c7b8c74f0fe9891e52fe3e5) — `072e9be71c9082294c7b8c74f0fe9891e52fe3e5`
91. [Require swap accounting dependency for cgroup v2](https://github.com/mmm13921/fleur-overclock/commit/69b2b6de26f94b8d7b900212e13f00123ffad9b2) — `69b2b6de26f94b8d7b900212e13f00123ffad9b2`
92. [Clarify cgroup v2 build artifact upload](https://github.com/mmm13921/fleur-overclock/commit/e5feb20b613a7268df8bd73e533417dcc4d3c1f4) — `e5feb20b613a7268df8bd73e533417dcc4d3c1f4`
93. [Allow the current Fleux infinity release ref](https://github.com/mmm13921/fleur-overclock/commit/e1266a187dd91441f1a30f806b85ca03c148a391) — `e1266a187dd91441f1a30f806b85ca03c148a391`
94. [Allow the current Fleux infinity release ref](https://github.com/mmm13921/fleur-overclock/commit/a8749cf4d152ff0a4e35ee682830a7337cd1e185) — `a8749cf4d152ff0a4e35ee682830a7337cd1e185`
95. [Allow the current Fleux infinity release ref](https://github.com/mmm13921/fleur-overclock/commit/1dca376c621af601ebaa0fecbcab2a9ffad94733) — `1dca376c621af601ebaa0fecbcab2a9ffad94733`
96. [Trigger Fleux cgroup v2 build](https://github.com/mmm13921/fleur-overclock/commit/7051e0c77b2047d34ccf59b7ea54125564c21f63) — `7051e0c77b2047d34ccf59b7ea54125564c21f63`
97. [Restore manual-only Fleux build trigger](https://github.com/mmm13921/fleur-overclock/commit/21b28529cbcd0d843387c6e6344f129eb774f2bf) — `21b28529cbcd0d843387c6e6344f129eb774f2bf`
98. [Add HyperOS filesystem compatibility configuration](https://github.com/mmm13921/fleur-overclock/commit/8c64948b9db9eee6cd409510a250a8df251fcd0b) — `8c64948b9db9eee6cd409510a250a8df251fcd0b`
99. [Apply HyperOS-safe filesystem config during Fleux builds](https://github.com/mmm13921/fleur-overclock/commit/c5caedd4ee076e09cf61ee42012cecab3bf3c03b) — `c5caedd4ee076e09cf61ee42012cecab3bf3c03b`
100. [Use HyperOS-safe filesystem build workflow](https://github.com/mmm13921/fleur-overclock/commit/8eebb6abf481b3e15952b291a772b16b92897ef2) — `8eebb6abf481b3e15952b291a772b16b92897ef2`
101. [Add MT6781 modem PM compatibility patcher](https://github.com/mmm13921/fleur-overclock/commit/61d835b4e222fa4d7dd5024d725e9041444c4778) — `61d835b4e222fa4d7dd5024d725e9041444c4778`
102. [Add HyperOS compatibility build audit](https://github.com/mmm13921/fleur-overclock/commit/50a902dabaa607c6c9113870996f93a182ea513e) — `50a902dabaa607c6c9113870996f93a182ea513e`
103. [Add HyperOS compatibility build profile](https://github.com/mmm13921/fleur-overclock/commit/8885379e3eebf7e42a5dcaba3a80dbf24c678cb1) — `8885379e3eebf7e42a5dcaba3a80dbf24c678cb1`
104. [Fix generated C log string escapes](https://github.com/mmm13921/fleur-overclock/commit/c1bdac0fa6d52a768087ee102d1aa3741f9badcc) — `c1bdac0fa6d52a768087ee102d1aa3741f9badcc`
105. [Keep HyperOS profile at stock CPU frequencies](https://github.com/mmm13921/fleur-overclock/commit/b3ba1df6a4796200d0c565f42c0dd68e47e326f3) — `b3ba1df6a4796200d0c565f42c0dd68e47e326f3`
106. [Correct C newline escapes in modem PM patch](https://github.com/mmm13921/fleur-overclock/commit/cfb98f1e9b7641584fe4073b48bb4b456f8d9cce) — `cfb98f1e9b7641584fe4073b48bb4b456f8d9cce`
107. [Add HyperOS compatibility AnyKernel3 installer](https://github.com/mmm13921/fleur-overclock/commit/3dff264ce11971ea53b7a44a1adbf37e0897c886) — `3dff264ce11971ea53b7a44a1adbf37e0897c886`
108. [Document HyperOS compatibility candidate](https://github.com/mmm13921/fleur-overclock/commit/4c5a5d06647ae32eba6cc7f92ba8a8f8285be2ef) — `4c5a5d06647ae32eba6cc7f92ba8a8f8285be2ef`
109. [Add HyperOS compatibility build workflow](https://github.com/mmm13921/fleur-overclock/commit/fc428ea46be2e1cea094cab406c324625e41b6e1) — `fc428ea46be2e1cea094cab406c324625e41b6e1`
110. [Align HyperOS filesystem profile with Fleux Kconfig](https://github.com/mmm13921/fleur-overclock/commit/fda024a3fe841cc0045e2f778ee41f29b67d0a8c) — `fda024a3fe841cc0045e2f778ee41f29b67d0a8c`
111. [Keep KernelSU inline hook while disabling SUSFS features](https://github.com/mmm13921/fleur-overclock/commit/aae67d46b901a2860c1d9e83b794c886c7dce2cd) — `aae67d46b901a2860c1d9e83b794c886c7dce2cd`
112. [Audit disabled SUSFS features and retained inline KSU hook](https://github.com/mmm13921/fleur-overclock/commit/a7a96703d31a02a1141742c5cce5a2dc18471ed4) — `a7a96703d31a02a1141742c5cce5a2dc18471ed4`
113. [Clarify HyperOS filesystem hook profile in manifest](https://github.com/mmm13921/fleur-overclock/commit/94f193446c237318aee4a127f7d768660ff6e03e) — `94f193446c237318aee4a127f7d768660ff6e03e`
114. [Clarify KSU hook mode in AnyKernel installer](https://github.com/mmm13921/fleur-overclock/commit/d10f81532cc90cc890a7fff8f401f3882432071e) — `d10f81532cc90cc890a7fff8f401f3882432071e`
115. [Document KernelSU hook mode compatibility](https://github.com/mmm13921/fleur-overclock/commit/351b91e4eab7b72047fe8fa25b1ba3e1c1ac154e) — `351b91e4eab7b72047fe8fa25b1ba3e1c1ac154e`
116. [Fix HyperOS filesystem audit report output](https://github.com/mmm13921/fleur-overclock/commit/e870adb97d6e59a8de1e887085c5c5c9bcadfdd9) — `e870adb97d6e59a8de1e887085c5c5c9bcadfdd9`
117. [Cancel superseded compatibility builds](https://github.com/mmm13921/fleur-overclock/commit/ebbec85d5504f0eac6a1417954640116288b7aa5) — `ebbec85d5504f0eac6a1417954640116288b7aa5`
118. [Select Non-GKI-compatible KernelSU inline hook](https://github.com/mmm13921/fleur-overclock/commit/1c40335da207f0eaf195b629c282270432c421e9) — `1c40335da207f0eaf195b629c282270432c421e9`
119. [Guard MT6781 DPMAIF syscore resume by modem state](https://github.com/mmm13921/fleur-overclock/commit/85e00964f63854fed73b9fd7f19ca9c6d8a79274) — `85e00964f63854fed73b9fd7f19ca9c6d8a79274`
120. [Audit actual guarded DPMAIF syscore path](https://github.com/mmm13921/fleur-overclock/commit/9d38eb255c25f4d8f619af8f8d7d244ed2217c48) — `9d38eb255c25f4d8f619af8f8d7d244ed2217c48`
121. [Document safe HyperOS compatibility strategy](https://github.com/mmm13921/fleur-overclock/commit/b14e9ae77343a4dc946a1e0b9536b5c847296548) — `b14e9ae77343a4dc946a1e0b9536b5c847296548`
122. [Correct modem PM compatibility build manifest](https://github.com/mmm13921/fleur-overclock/commit/463c55da78609dc46abb2c1457b51988e7a48ab7) — `463c55da78609dc46abb2c1457b51988e7a48ab7`
123. [Publish HyperOS compatibility build as GitHub prerelease](https://github.com/mmm13921/fleur-overclock/commit/6a307fe7aab5ecc2caca2a003c92991108e70740) — `6a307fe7aab5ecc2caca2a003c92991108e70740`
124. [Add pinned SEA 4.19.325 filesystem and mount backports](https://github.com/mmm13921/fleur-overclock/commit/c890d4d204ab98fda44308e00fde2c5b8f7382b7) — `c890d4d204ab98fda44308e00fde2c5b8f7382b7`
125. [Apply SEA 4.19.325 filesystem and VFS backports in HyperOS profile](https://github.com/mmm13921/fleur-overclock/commit/a83a7073fae8f1ddbbcb6175c08a7e1e6646ab87) — `a83a7073fae8f1ddbbcb6175c08a7e1e6646ab87`
126. [Include SEA 4.19.325 filesystem audit in build and release](https://github.com/mmm13921/fleur-overclock/commit/c28decb37ea4f43aafd7da5ac08841e222eed51d) — `c28decb37ea4f43aafd7da5ac08841e222eed51d`
127. [Audit SEA 4.19.325 VFS and F2FS compatibility backports](https://github.com/mmm13921/fleur-overclock/commit/6b8ddc0ddb10a987c3cfc4de23c1f584f42a4f16) — `6b8ddc0ddb10a987c3cfc4de23c1f584f42a4f16`
128. [Strengthen SEA mount ownership audit](https://github.com/mmm13921/fleur-overclock/commit/e8cf239f96335f828881a08638419adb222de65d) — `e8cf239f96335f828881a08638419adb222de65d`
129. [Fix VFS mount guard audit function boundary](https://github.com/mmm13921/fleur-overclock/commit/7b977f199e5143d1b1f81a7a0cbabea5f3486e01) — `7b977f199e5143d1b1f81a7a0cbabea5f3486e01`
130. [Document SEA 4.19.325 filesystem and mount backports](https://github.com/mmm13921/fleur-overclock/commit/ed191b60a19f2a2c13b310deb6f75884103d0f69) — `ed191b60a19f2a2c13b310deb6f75884103d0f69`
131. [Identify SEA 4.19.325 filesystem and mount fixes in installer](https://github.com/mmm13921/fleur-overclock/commit/183ed1b02770a1d0ea63099851e9a4057196790c) — `183ed1b02770a1d0ea63099851e9a4057196790c`
132. [Merge SEA umount fixes around Fleux namespace hooks](https://github.com/mmm13921/fleur-overclock/commit/b9014188437eb752c3f630822d3e77958555462c) — `b9014188437eb752c3f630822d3e77958555462c`
133. [Manually adapt SEA atomic F2FS counter fix to Fleux 325](https://github.com/mmm13921/fleur-overclock/commit/443988ecead68e3ab16b74ece9a98a176c981146) — `443988ecead68e3ab16b74ece9a98a176c981146`
134. [Correct F2FS atomic counter merge against current Fleux source](https://github.com/mmm13921/fleur-overclock/commit/75e6841105fff9f580b6e4d7e628d1cfea75eb5b) — `75e6841105fff9f580b6e4d7e628d1cfea75eb5b`
135. [Fix mount audit patterns and preflight SEA filesystem patches](https://github.com/mmm13921/fleur-overclock/commit/bb1797d7a0dcba4aa93ce8a24c49c3a60974c4e0) — `bb1797d7a0dcba4aa93ce8a24c49c3a60974c4e0`
136. [Normalize escaped delimiters in filesystem audit helper](https://github.com/mmm13921/fleur-overclock/commit/a5f6079c455d94ddd58743a45a81866fb1bc1c17) — `a5f6079c455d94ddd58743a45a81866fb1bc1c17`
137. [Manually merge SEA F2FS released-compression state into Fleux](https://github.com/mmm13921/fleur-overclock/commit/77cda1744414ff40966920f33acea1ddfca49cee) — `77cda1744414ff40966920f33acea1ddfca49cee`
138. [Correct Fleux F2FS released-compression source anchors](https://github.com/mmm13921/fleur-overclock/commit/d5372c34a474de059f8eb0bde3419b4245e7f4ff) — `d5372c34a474de059f8eb0bde3419b4245e7f4ff`
139. [Fix duplicate F2FS compressed-block warning anchors](https://github.com/mmm13921/fleur-overclock/commit/c29a7b25646beee224d620d50b735da770f6a703) — `c29a7b25646beee224d620d50b735da770f6a703`
140. [Normalize VFS source audit regexes](https://github.com/mmm13921/fleur-overclock/commit/9ecb07275e5a25a25df4263ded057c39c019a4d4) — `9ecb07275e5a25a25df4263ded057c39c019a4d4`
141. [Use official MT6781 4.19.191 F2FS and legacy mount behavior](https://github.com/mmm13921/fleur-overclock/commit/36e9f0824cb83d2e8160e2e8605fc618de103ec0) — `36e9f0824cb83d2e8160e2e8605fc618de103ec0`
142. [Use official 4.19.191 filesystem and mount donor](https://github.com/mmm13921/fleur-overclock/commit/efb9a0201faf42fa4704832a6ac68f0fc29c5c58) — `efb9a0201faf42fa4704832a6ac68f0fc29c5c58`
143. [Audit official 4.19.191 F2FS and legacy mount backport](https://github.com/mmm13921/fleur-overclock/commit/38c1e9b7cee6d00c5650b53aa53065acae0734af) — `38c1e9b7cee6d00c5650b53aa53065acae0734af`
144. [Build with official 4.19.191 filesystem donor and report](https://github.com/mmm13921/fleur-overclock/commit/b9335417b0c4b1b91def5cfc9b60a5367eb10fc9) — `b9335417b0c4b1b91def5cfc9b60a5367eb10fc9`
145. [Fix source audit function matching](https://github.com/mmm13921/fleur-overclock/commit/b7aea477327b7aa579380e99ab27c6b32566192b) — `b7aea477327b7aa579380e99ab27c6b32566192b`
146. [Document official 4.19.191 filesystem and mount baseline](https://github.com/mmm13921/fleur-overclock/commit/05612206c28757a1c5ec237949e12b5342349fd6) — `05612206c28757a1c5ec237949e12b5342349fd6`
147. [Remove conflicting SEA 4.19.325 filesystem backport](https://github.com/mmm13921/fleur-overclock/commit/a27f3d5d55cc0fff9b5e5e88c3a1b4aa91593a49) — `a27f3d5d55cc0fff9b5e5e88c3a1b4aa91593a49`
148. [Adapt legacy remount path to current VFS helpers](https://github.com/mmm13921/fleur-overclock/commit/9a12a7341f86f10404d6545ffaeb81692e3d4185) — `9a12a7341f86f10404d6545ffaeb81692e3d4185`
149. [Fix prototype newline insertion in internal header](https://github.com/mmm13921/fleur-overclock/commit/7f330a45fc47dd8bb750a82fae8e0fe1c206714d) — `7f330a45fc47dd8bb750a82fae8e0fe1c206714d`
150. [Audit current VFS bind remount helper](https://github.com/mmm13921/fleur-overclock/commit/638526e4f057c56c3a62665cb3310a5febf457eb) — `638526e4f057c56c3a62665cb3310a5febf457eb`
151. [Preserve boot-tested MEYS VX V15 snapshot under میس](https://github.com/mmm13921/fleur-overclock/commit/75867d54a20e8b1225f9f4cc26556c6a17c3835a) — `75867d54a20e8b1225f9f4cc26556c6a17c3835a`
152. [Update README.md](https://github.com/mmm13921/fleur-overclock/commit/8044d88e2b6fa1cef9aafe2534141b7b853fee17) — `8044d88e2b6fa1cef9aafe2534141b7b853fee17`
153. [Remove Fleux OC3 release details from README](https://github.com/mmm13921/fleur-overclock/commit/4f029adf4e372cd9db369bb05b4c246a35f31f51) — `4f029adf4e372cd9db369bb05b4c246a35f31f51`
154. [Write MEYS VX project overview and development notes](https://github.com/mmm13921/fleur-overclock/commit/8b19e81ad731e2df26236b6a9cc966350be8c619) — `8b19e81ad731e2df26236b6a9cc966350be8c619`
155. [Simplify README](https://github.com/mmm13921/fleur-overclock/commit/b542246917f3a18a5b46709e386bc2f40022ec93) — `b542246917f3a18a5b46709e386bc2f40022ec93`
156. [Add safe manual workflow for old branch cleanup](https://github.com/mmm13921/fleur-overclock/commit/ed08a12b70658175986b3598a064230258bc2bb5) — `ed08a12b70658175986b3598a064230258bc2bb5`
157. [Fix branch cleanup dry-run output](https://github.com/mmm13921/fleur-overclock/commit/1dd9b1abf500b817c4196a769079901ebe8a3a2d) — `1dd9b1abf500b817c4196a769079901ebe8a3a2d`
158. [Fix branch cleanup dry-run output](https://github.com/mmm13921/fleur-overclock/commit/4ba532eb1176e6cd74ceb3ba7f322b99512b0791) — `4ba532eb1176e6cd74ceb3ba7f322b99512b0791`
159. [Fix cleanup confirmation and add workflow run cleanup](https://github.com/mmm13921/fleur-overclock/commit/3466433f7ed526e2cb169014adb7e8e54272bb1e) — `3466433f7ed526e2cb169014adb7e8e54272bb1e`
160. [Include cancelled workflow runs in cleanup](https://github.com/mmm13921/fleur-overclock/commit/8f53efe83e6eda19baae8e2c026a18cb697a6192) — `8f53efe83e6eda19baae8e2c026a18cb697a6192`
161. [Fix workflow cleanup and include skipped or stale runs](https://github.com/mmm13921/fleur-overclock/commit/55905b0886fcbbac44423fcc32c2930f4bd23a57) — `55905b0886fcbbac44423fcc32c2930f4bd23a57`
162. [Remove obsolete workflow: cleanup-old-branches.yml](https://github.com/mmm13921/fleur-overclock/commit/f33cc6a17d2459898661684b38f37c59be190a3e) — `f33cc6a17d2459898661684b38f37c59be190a3e`
163. [Remove obsolete workflow: release-oc1-hotfix.yml](https://github.com/mmm13921/fleur-overclock/commit/f3f7d5204ef311958610c9def711598545ae0873) — `f3f7d5204ef311958610c9def711598545ae0873`
164. [Remove obsolete workflow: release-oc2.yml](https://github.com/mmm13921/fleur-overclock/commit/b203cdbc7195a667d30ae0faaf931a806ff04253) — `b203cdbc7195a667d30ae0faaf931a806ff04253`
165. [Add workflow to retain only successful Actions runs](https://github.com/mmm13921/fleur-overclock/commit/b1132ba539be3683f631b9a528e3fdf06593d58d) — `b1132ba539be3683f631b9a528e3fdf06593d58d`
166. [Create patches directory](https://github.com/mmm13921/fleur-overclock/commit/02da1a2511df94d2c1cbb11c37ef83c721619537) — `02da1a2511df94d2c1cbb11c37ef83c721619537`
167. [Add automatic cleanup for unsuccessful workflow runs](https://github.com/mmm13921/fleur-overclock/commit/40bb2bfe181c07de9a5bc372da5ffb6717630351) — `40bb2bfe181c07de9a5bc372da5ffb6717630351`
168. [Add files via upload](https://github.com/mmm13921/fleur-overclock/commit/ebf7043bb448ec3411db2ed3bd0fb09dacc13fec) — `ebf7043bb448ec3411db2ed3bd0fb09dacc13fec`
169. [Move kernel patch script into patches directory](https://github.com/mmm13921/fleur-overclock/commit/584b8fbdf096634e7ad5de02da736ede73b00b69) — `584b8fbdf096634e7ad5de02da736ede73b00b69`
170. [Remove root copy after moving patch script](https://github.com/mmm13921/fleur-overclock/commit/615c8977daf1efd11bd59595c9aef13beb87a8b7) — `615c8977daf1efd11bd59595c9aef13beb87a8b7`
171. [Harden sysctl patch bounds and validate table pointers](https://github.com/mmm13921/fleur-overclock/commit/82334db7a7d621bf6934a771b64c19658f1c2254) — `82334db7a7d621bf6934a771b64c19658f1c2254`
172. [Preserve kernel-defined sysctl upper bounds](https://github.com/mmm13921/fleur-overclock/commit/107ba1fd1dee76cab38f47621d25cfba4eac9fc4) — `107ba1fd1dee76cab38f47621d25cfba4eac9fc4`
173. [Apply validated kernel mods during Fleux build](https://github.com/mmm13921/fleur-overclock/commit/6ab324f8077d14cd18b658992bf9ee8723869c3f) — `6ab324f8077d14cd18b658992bf9ee8723869c3f`
174. [Trigger Fleux build when kernel patch pipeline changes](https://github.com/mmm13921/fleur-overclock/commit/488517ea9d8eee4c111c0b19c81deb0cd0459da7) — `488517ea9d8eee4c111c0b19c81deb0cd0459da7`
175. [Fix image validation and scope mods to baseline profile](https://github.com/mmm13921/fleur-overclock/commit/b6c76ac3f17d017faefcbdd442e00a1736b973e2) — `b6c76ac3f17d017faefcbdd442e00a1736b973e2`
176. [Add isolated patched baseline kernel build workflow](https://github.com/mmm13921/fleur-overclock/commit/d45055023156079af6885ec8c43af676657350a3) — `d45055023156079af6885ec8c43af676657350a3`
177. [Delete workflow runs older than 24 hours](https://github.com/mmm13921/fleur-overclock/commit/58e0d0470bd60b47830ac19a4b736ac1222c6d32) — `58e0d0470bd60b47830ac19a4b736ac1222c6d32`
178. [Cancel unwanted OC3 workflow run](https://github.com/mmm13921/fleur-overclock/commit/c2f8f98a3accc5c939d31049351e9acb6a0ddd22) — `c2f8f98a3accc5c939d31049351e9acb6a0ddd22`
179. [Make OC3 build manual-only](https://github.com/mmm13921/fleur-overclock/commit/94e890fcd38ae38953fb979d9ebbb1ab8f42e198) — `94e890fcd38ae38953fb979d9ebbb1ab8f42e198`
180. [Remove one-time OC3 cancellation hook](https://github.com/mmm13921/fleur-overclock/commit/b187b0fe7adcd4b3fa39df6f1cefe98702f68243) — `b187b0fe7adcd4b3fa39df6f1cefe98702f68243`
181. [Fix validation for gzip kernel with appended DTB](https://github.com/mmm13921/fleur-overclock/commit/0327fc966699a8306bf92439421f2ca6ad04b40b) — `0327fc966699a8306bf92439421f2ca6ad04b40b`
182. [Validate gzip kernel and appended DTB independently](https://github.com/mmm13921/fleur-overclock/commit/7e044933ccf61b7b5fce7623abd41bfa7e092606) — `7e044933ccf61b7b5fce7623abd41bfa7e092606`
183. [Limit kernel patch build to changes listed in changes.txt](https://github.com/mmm13921/fleur-overclock/commit/7734db9d4325576e6189b7c5dab38abfe933f90e) — `7734db9d4325576e6189b7c5dab38abfe933f90e`
184. [docs: publish build 38 release notes in English](https://github.com/mmm13921/fleur-overclock/commit/e3004e651854b24b60c5a2a3baef95f6e82cc284) — `e3004e651854b24b60c5a2a3baef95f6e82cc284`
185. [Add boot image patch reference](https://github.com/mmm13921/fleur-overclock/commit/6ec41a58c36a67368932334ce2b92cc19c2953a3) — `6ec41a58c36a67368932334ce2b92cc19c2953a3`
186. [docs: credit Fleux kernel source](https://github.com/mmm13921/fleur-overclock/commit/aec3b0c2ccaae97e75778feb3ca3e211b91e11f5) — `aec3b0c2ccaae97e75778feb3ca3e211b91e11f5`
187. [docs: add persistent kernel knowledge base](https://github.com/mmm13921/fleur-overclock/commit/a9187a0bdf6dd0f22363aca7c644739c0c835451) — `a9187a0bdf6dd0f22363aca7c644739c0c835451`
188. [docs: record EEVDF backport build failures and fixes](https://github.com/mmm13921/fleur-overclock/commit/1f4e6cf253813def8b87077c30f007342e977bc0) — `1f4e6cf253813def8b87077c30f007342e977bc0`
189. [docs: expand kernel project knowledge archive](https://github.com/mmm13921/fleur-overclock/commit/79003166743f858633395e5cedd7e32e6500bb22) — `79003166743f858633395e5cedd7e32e6500bb22`
190. [docs: expand kernel project knowledge archive](https://github.com/mmm13921/fleur-overclock/commit/964945637764146e737150dc2f848e1fec2f0321) — `964945637764146e737150dc2f848e1fec2f0321`
191. [docs: expand kernel project knowledge archive](https://github.com/mmm13921/fleur-overclock/commit/4f4ed9d998b58410e7cdb1d66cd4f98a951a944f) — `4f4ed9d998b58410e7cdb1d66cd4f98a951a944f`
192. [docs: expand kernel project knowledge archive](https://github.com/mmm13921/fleur-overclock/commit/4e11d1f278629ae908642ed223cd8e1b98013237) — `4e11d1f278629ae908642ed223cd8e1b98013237`
193. [docs: expand kernel project knowledge archive](https://github.com/mmm13921/fleur-overclock/commit/61abdcb93b409abfe8c2d062d110e84f6ddb242e) — `61abdcb93b409abfe8c2d062d110e84f6ddb242e`
194. [docs: expand kernel project knowledge archive](https://github.com/mmm13921/fleur-overclock/commit/62af93d045fbaf3e024fc5326f57a242d8b5d3fd) — `62af93d045fbaf3e024fc5326f57a242d8b5d3fd`
195. [docs: expand kernel project knowledge archive](https://github.com/mmm13921/fleur-overclock/commit/add455ee80afacb5f0f430415d6d7123fa16c508) — `add455ee80afacb5f0f430415d6d7123fa16c508`
196. [docs: make knowledge index comprehensive](https://github.com/mmm13921/fleur-overclock/commit/206bc4a159015527e8f4cd8f696befd97070c174) — `206bc4a159015527e8f4cd8f696befd97070c174`
197. [docs: record latest EEVDF migration guard failure](https://github.com/mmm13921/fleur-overclock/commit/949a907fc227785a866528c8a981b29d65d391c1) — `949a907fc227785a866528c8a981b29d65d391c1`
198. [docs: archive boot and performance kernel learnings](https://github.com/mmm13921/fleur-overclock/commit/c842d79d90c4854762a6ca4f5f1c9a87d7ff5751) — `c842d79d90c4854762a6ca4f5f1c9a87d7ff5751`
199. [docs: archive boot and performance kernel learnings](https://github.com/mmm13921/fleur-overclock/commit/122c3f77adc86653de56af138d8427b2a3d3c629) — `122c3f77adc86653de56af138d8427b2a3d3c629`
200. [docs: archive boot and performance kernel learnings](https://github.com/mmm13921/fleur-overclock/commit/2b4d0b74770a77bc1cd0f275c11ad7ca14a61db0) — `2b4d0b74770a77bc1cd0f275c11ad7ca14a61db0`
201. [docs: link full kernel knowledge archive](https://github.com/mmm13921/fleur-overclock/commit/f61cb96f69d019b9e3ddcbfd963773a5104d49fe) — `f61cb96f69d019b9e3ddcbfd963773a5104d49fe`
202. [docs: record EEVDF audit assertion mismatch](https://github.com/mmm13921/fleur-overclock/commit/4de7b2a839da4686b9fdce1b19b6becf150d28de) — `4de7b2a839da4686b9fdce1b19b6becf150d28de`
203. [docs: make kernel knowledge base project-wide and authoritative](https://github.com/mmm13921/fleur-overclock/commit/641fc362b833c41715a2fece27ad6be1e5e00292) — `641fc362b833c41715a2fece27ad6be1e5e00292`
204. [docs: add mandatory pre-build knowledge and regression checklist](https://github.com/mmm13921/fleur-overclock/commit/a5ce28b8ccd89361cf0bc35d57d76ae01e49e622) — `a5ce28b8ccd89361cf0bc35d57d76ae01e49e622`
205. [docs: expand project history and regression knowledge](https://github.com/mmm13921/fleur-overclock/commit/b9d45671f3033dc9cf8a2fefc13ea4c8cc499074) — `b9d45671f3033dc9cf8a2fefc13ea4c8cc499074`
206. [docs: expand project history and regression knowledge](https://github.com/mmm13921/fleur-overclock/commit/ee18520d207fae78fa1013c31ee1383ff22cdb8d) — `ee18520d207fae78fa1013c31ee1383ff22cdb8d`
207. [docs: expand project history and regression knowledge](https://github.com/mmm13921/fleur-overclock/commit/839d1670585b8f3c38a3e17f98aaff1426f4b0ad) — `839d1670585b8f3c38a3e17f98aaff1426f4b0ad`
208. [docs: expand project history and regression knowledge](https://github.com/mmm13921/fleur-overclock/commit/83970c3d3df81bfecc07246169f81a848e83f382) — `83970c3d3df81bfecc07246169f81a848e83f382`
209. [docs: expand project history and regression knowledge](https://github.com/mmm13921/fleur-overclock/commit/9a558ad24222218ed917fbea4fd4da0135b4e206) — `9a558ad24222218ed917fbea4fd4da0135b4e206`
210. [docs: expand project history and regression knowledge](https://github.com/mmm13921/fleur-overclock/commit/cd60decfec0cbfafa1cf0ef21023c4c875dc1f63) — `cd60decfec0cbfafa1cf0ef21023c4c875dc1f63`
211. [docs: index historical kernel build and regression failures](https://github.com/mmm13921/fleur-overclock/commit/93d9b058bdde5a87189dd876f2c5c6e8ff34a492) — `93d9b058bdde5a87189dd876f2c5c6e8ff34a492`
212. [docs: expand CI and regression prevention records](https://github.com/mmm13921/fleur-overclock/commit/dd8ee9618539856e0456908c5ce8bb255e78726e) — `dd8ee9618539856e0456908c5ce8bb255e78726e`
213. [docs: link project knowledge base from repository readme](https://github.com/mmm13921/fleur-overclock/commit/0103d7f1fa3a3ebb6d0dc7d2e5ba8b274621d879) — `0103d7f1fa3a3ebb6d0dc7d2e5ba8b274621d879`
214. [docs: restore complete knowledge notes and preserve project history](https://github.com/mmm13921/fleur-overclock/commit/8601e16fb7dbfd20ab337ea4c693ed0bd486f7b3) — `8601e16fb7dbfd20ab337ea4c693ed0bd486f7b3`
215. [docs: restore complete knowledge notes and preserve project history](https://github.com/mmm13921/fleur-overclock/commit/7f08cefdf56200eecebdcd928b07add019e9ca7e) — `7f08cefdf56200eecebdcd928b07add019e9ca7e`
216. [docs: restore complete knowledge notes and preserve project history](https://github.com/mmm13921/fleur-overclock/commit/1f88b7d2a0a5060d86c03a0fa67603f1844ed978) — `1f88b7d2a0a5060d86c03a0fa67603f1844ed978`
217. [docs: restore complete knowledge notes and preserve project history](https://github.com/mmm13921/fleur-overclock/commit/99ccfd5e26f6f5f97c1d73dc7839793e91e11dd8) — `99ccfd5e26f6f5f97c1d73dc7839793e91e11dd8`
218. [docs: restore complete knowledge notes and preserve project history](https://github.com/mmm13921/fleur-overclock/commit/12c59088b376acbc6bfc5e9a0b86a22efe3e1570) — `12c59088b376acbc6bfc5e9a0b86a22efe3e1570`
219. [docs: restore complete knowledge notes and preserve project history](https://github.com/mmm13921/fleur-overclock/commit/853fb11a194f8a47cadd8212210399580ab2a414) — `853fb11a194f8a47cadd8212210399580ab2a414`
220. [eevdf](https://github.com/mmm13921/fleur-overclock/commit/a3e1075b834393d28d737912ca9bec37de0e685b) — `a3e1075b834393d28d737912ca9bec37de0e685b`
221. [debug: move EEVDF failure logs into debug/](https://github.com/mmm13921/fleur-overclock/commit/d39c3f095616a7a49ce1a33785b1e41e234a12c0) — `d39c3f095616a7a49ce1a33785b1e41e234a12c0`
222. [debug](https://github.com/mmm13921/fleur-overclock/commit/1a926331cd3569cb934b55704a81eb033114384e) — `1a926331cd3569cb934b55704a81eb033114384e`
223. [databug](https://github.com/mmm13921/fleur-overclock/commit/c1cde7f3c4a88aab1a9e56f25619b7b5faa5bf0a) — `c1cde7f3c4a88aab1a9e56f25619b7b5faa5bf0a`
224. [Document cross-version F2FS Project ID comparison and baseline](https://github.com/mmm13921/fleur-overclock/commit/4b16be75780a55f82cb49d82d72c17a69134aedf) — `4b16be75780a55f82cb49d82d72c17a69134aedf`
225. [Remove cross-version note from default branch; keep it on test baseline only](https://github.com/mmm13921/fleur-overclock/commit/e5c9ae7eabc894830f35c5175877333b22e02bc8) — `e5c9ae7eabc894830f35c5175877333b22e02bc8`
226. [telegram data bug](https://github.com/mmm13921/fleur-overclock/commit/01948306e4f99dd22c9457df4f6dd9813cf2bf33) — `01948306e4f99dd22c9457df4f6dd9813cf2bf33`
227. [Document Screen Recorder MediaStore EACCES root-cause evidence](https://github.com/mmm13921/fleur-overclock/commit/a66da5d1f379f8755ce70647ab850f0bd366a32d) — `a66da5d1f379f8755ce70647ab850f0bd366a32d`
228. [Index Screen Recorder EACCES investigation](https://github.com/mmm13921/fleur-overclock/commit/4c27fc6584fb2830e6f3eef5c772501409865e94) — `4c27fc6584fb2830e6f3eef5c772501409865e94`
229. [Record Screen Recorder MediaStore EACCES evidence](https://github.com/mmm13921/fleur-overclock/commit/697efbdfb16e337d217ea75a3e89b2b31a70279a) — `697efbdfb16e337d217ea75a3e89b2b31a70279a`
230. [Record verified upstream Fleux ref availability](https://github.com/mmm13921/fleur-overclock/commit/40fc31891e644100044c22a366ad4db8997c476b) — `40fc31891e644100044c22a366ad4db8997c476b`
231. [Add device mount and ScreenRecorder directory permission findings](https://github.com/mmm13921/fleur-overclock/commit/8c3f6f222978a1464b8feef54083d27fd3c54c28) — `8c3f6f222978a1464b8feef54083d27fd3c54c28`
232. [Add MEYS V3 Build47 release workflow](https://github.com/mmm13921/fleur-overclock/commit/9210e4f1d4bf3ac59d1b70109d0806a606f7abbe) — `9210e4f1d4bf3ac59d1b70109d0806a606f7abbe`
233. [Fix MEYS V3 release workflow command](https://github.com/mmm13921/fleur-overclock/commit/62417b0633a4a6ee591f8ca26092ff440b61e5d5) — `62417b0633a4a6ee591f8ca26092ff440b61e5d5`
234. [Add Fleux and Dali Boss credits to MEYS V3 release](https://github.com/mmm13921/fleur-overclock/commit/45e43ed55609b1a225c35bf45cb85d2443ba9fc4) — `45e43ed55609b1a225c35bf45cb85d2443ba9fc4`
235. [Publish Build53 package as MEYS V3 latest](https://github.com/mmm13921/fleur-overclock/commit/a636130d53d276948f9d36649b9fb69e74fbe444) — `a636130d53d276948f9d36649b9fb69e74fbe444`
236. [Add MEYS V3 Build 62 release workflow](https://github.com/mmm13921/fleur-overclock/commit/d48a11b66a957ca763aecabbcc297386ecf28987) — `d48a11b66a957ca763aecabbcc297386ecf28987`
237. [Trigger MEYS V3 publication for Build 62](https://github.com/mmm13921/fleur-overclock/commit/0107a37a06a58d6ca80ce6035c81b727da21e460) — `0107a37a06a58d6ca80ce6035c81b727da21e460`
238. [Fix MEYS V3 release trigger condition](https://github.com/mmm13921/fleur-overclock/commit/14a6fb8bfafd2eba38f9fb697a959140d8aacd54) — `14a6fb8bfafd2eba38f9fb697a959140d8aacd54`
239. [Fix checksum verification in MEYS V3 publisher](https://github.com/mmm13921/fleur-overclock/commit/57c8d2af2cfea9763244a603b4af42e2dd8cbadc) — `57c8d2af2cfea9763244a603b4af42e2dd8cbadc`
240. [Set repository context for MEYS V3 release upload](https://github.com/mmm13921/fleur-overclock/commit/6c66cf489da77bcf85613925bbad4879a4ef87ad) — `6c66cf489da77bcf85613925bbad4879a4ef87ad`
241. [Add MEYS V4 Build 62 release workflow](https://github.com/mmm13921/fleur-overclock/commit/b9552ec0c9f48c42b306bf4745b35a24a9b77b95) — `b9552ec0c9f48c42b306bf4745b35a24a9b77b95`
242. [Document MT6781 LPDDR4X overclock research and methodology](https://github.com/mmm13921/fleur-overclock/commit/3b4c70793bdbc8a56640267d656da76fc95df3b6) — `3b4c70793bdbc8a56640267d656da76fc95df3b6`
243. [cpu test](https://github.com/mmm13921/fleur-overclock/commit/1002afb993fa69ed8e45f1f0458e9d62d12f4325) — `1002afb993fa69ed8e45f1f0458e9d62d12f4325`
244. [Add MEYS V5 Build 116 release publisher](https://github.com/mmm13921/fleur-overclock/commit/3ae224360837a2d5f6a5e98b4c67961cb818748f) — `3ae224360837a2d5f6a5e98b4c67961cb818748f`
245. [docs: add consolidated EEVDF 6.18 archive](https://github.com/mmm13921/fleur-overclock/commit/3050febd8b4147979fd5632b110ba95e599033cc) — `3050febd8b4147979fd5632b110ba95e599033cc`
246. [docs: add EEVDF 6.18 porting matrix](https://github.com/mmm13921/fleur-overclock/commit/5e0384f2a1042fac6825adee071329d09c7f3c1b) — `5e0384f2a1042fac6825adee071329d09c7f3c1b`
247. [docs: document EEVDF 6.18 implementation layers](https://github.com/mmm13921/fleur-overclock/commit/8860f366bf05cf0f1d45dd9709aba41e26b46403) — `8860f366bf05cf0f1d45dd9709aba41e26b46403`
248. [docs: archive complete EEVDF branch commit history](https://github.com/mmm13921/fleur-overclock/commit/64924106dc18f36b048bffe3bd11f89ec4ffc4ac) — `64924106dc18f36b048bffe3bd11f89ec4ffc4ac`
249. [docs: record EEVDF validation status and failures](https://github.com/mmm13921/fleur-overclock/commit/c721f95f9abd173201b1c397bcc9b14a5b9b426a) — `c721f95f9abd173201b1c397bcc9b14a5b9b426a`
250. [docs: preserve detailed EEVDF build log](https://github.com/mmm13921/fleur-overclock/commit/352710124a339dae5dd293a23d03f18f8471e2f7) — `352710124a339dae5dd293a23d03f18f8471e2f7`
251. [docs: add EEVDF source provenance manifest](https://github.com/mmm13921/fleur-overclock/commit/4aba8c358e216808eafd9b0e0be2d5c3dc848de0) — `4aba8c358e216808eafd9b0e0be2d5c3dc848de0`
252. [build: add ordered EEVDF patch series](https://github.com/mmm13921/fleur-overclock/commit/2ab487bd598bf19eea2d4f98b08fec2467af7408) — `2ab487bd598bf19eea2d4f98b08fec2467af7408`
253. [build: archive EEVDF 6.18 source audit](https://github.com/mmm13921/fleur-overclock/commit/ec759566704db5ff4f698e4e2d0eb77bd76e8741) — `ec759566704db5ff4f698e4e2d0eb77bd76e8741`
254. [build: archive EEVDF core patcher](https://github.com/mmm13921/fleur-overclock/commit/72f6664fd721d130b293b463ddea0174b6fe44f4) — `72f6664fd721d130b293b463ddea0174b6fe44f4`
255. [build: archive EEVDF dequeue bool patcher](https://github.com/mmm13921/fleur-overclock/commit/135e44bf049760be668d90429bcfb518d23a25c8) — `135e44bf049760be668d90429bcfb518d23a25c8`
256. [build: archive EEVDF delayed dequeue patcher](https://github.com/mmm13921/fleur-overclock/commit/3821c2f9bb21f0d16f5b905c4e4c984e56b828dd) — `3821c2f9bb21f0d16f5b905c4e4c984e56b828dd`
257. [ci: archive EEVDF source audit workflow](https://github.com/mmm13921/fleur-overclock/commit/3aeef690875b9e172272818248cf265db5856c95) — `3aeef690875b9e172272818248cf265db5856c95`
258. [ci: archive EEVDF branch build script snapshot](https://github.com/mmm13921/fleur-overclock/commit/b8db2cf635d7df89231c90483ea8d8be7d2795ef) — `b8db2cf635d7df89231c90483ea8d8be7d2795ef`
259. [Add subsystem patch archives from GOV](https://github.com/mmm13921/fleur-overclock/commit/a4b9fb65f0c07b45a26fef7de5fa2bf5cd4691e6) — `a4b9fb65f0c07b45a26fef7de5fa2bf5cd4691e6`
260. [Sync GOV-168 kernel work and organize main repository](https://github.com/mmm13921/fleur-overclock/commit/680074a4dd0e7f78c08966e5d15405de393710d0) — `680074a4dd0e7f78c08966e5d15405de393710d0`
261. [Archive duplicate nested project snapshot](https://github.com/mmm13921/fleur-overclock/commit/34503a9f1c8140c11ca2514f8c845cd29aeee743) — `34503a9f1c8140c11ca2514f8c845cd29aeee743`
262. [Delete MEYS VX Kernel details from README](https://github.com/mmm13921/fleur-overclock/commit/8caad87e581d13ea95fd4ccfe5a3be90dac874fe) — `8caad87e581d13ea95fd4ccfe5a3be90dac874fe`
263. [Map Linux 6.18 delayed dequeue onto Fleux 4.19 scheduler](https://github.com/mmm13921/fleur-overclock/commit/4bd0b5400411440534751f40cfdaf2ba64e8645f) — `4bd0b5400411440534751f40cfdaf2ba64e8645f`
264. [Remove misplaced EEVDF port map from default branch](https://github.com/mmm13921/fleur-overclock/commit/9f532b9116467d921fdf8ef359569e65ceeb3e52) — `9f532b9116467d921fdf8ef359569e65ceeb3e52`
265. [Archive old branch tip metadata in branch-dump](https://github.com/mmm13921/fleur-overclock/commit/12b5bb9d24e2c3acc28e98271693fde85a5df450) — `12b5bb9d24e2c3acc28e98271693fde85a5df450`
266. [Add manual branch rename workflow](https://github.com/mmm13921/fleur-overclock/commit/9a541767432eb3ca2a06b461feaecaaa712bdd03) — `9a541767432eb3ca2a06b461feaecaaa712bdd03`
267. [Fix workflow dispatch input handling](https://github.com/mmm13921/fleur-overclock/commit/232ec967ed2a63b074343e45f1b16e0374e800f3) — `232ec967ed2a63b074343e45f1b16e0374e800f3`
268. [Fix unsigned EEVDF base-slice sysctl limits](https://github.com/mmm13921/fleur-overclock/commit/984733e79798be5594320051841020356edafdc8) — `984733e79798be5594320051841020356edafdc8`
269. [Fix unsigned EEVDF base-slice sysctl limits](https://github.com/mmm13921/fleur-overclock/commit/5fb417d2d0387e929e9fcc1799b9120b80ae70b4) — `5fb417d2d0387e929e9fcc1799b9120b80ae70b4`
270. [Fix unsigned EEVDF base-slice sysctl limits](https://github.com/mmm13921/fleur-overclock/commit/c94dc319165eab2d28c1ab8a06aa5aceeb92a079) — `c94dc319165eab2d28c1ab8a06aa5aceeb92a079`
271. [Fix unsigned EEVDF base-slice sysctl limits](https://github.com/mmm13921/fleur-overclock/commit/870e7eead33198caea0ecdd06349e0fb4bb75ad7) — `870e7eead33198caea0ecdd06349e0fb4bb75ad7`
272. [Correct EEVDF base-slice unsigned sysctl definition](https://github.com/mmm13921/fleur-overclock/commit/e18aa187cde86fc5d0cd57dfdd216bb37d786931) — `e18aa187cde86fc5d0cd57dfdd216bb37d786931`
273. [Document type-safe scheduler tunable policy](https://github.com/mmm13921/fleur-overclock/commit/aa1760e4ea5741c19cfa763465c1cad3389c2ee7) — `aa1760e4ea5741c19cfa763465c1cad3389c2ee7`
274. [Document type-safe scheduler tunable policy](https://github.com/mmm13921/fleur-overclock/commit/47286a5bc0ea5b2ec4dab8c6fc6563b113989019) — `47286a5bc0ea5b2ec4dab8c6fc6563b113989019`
275. [Document synchronized scheduler limits patch](https://github.com/mmm13921/fleur-overclock/commit/271a320d2a6575bf23ba3336123806af2b50b6bf) — `271a320d2a6575bf23ba3336123806af2b50b6bf`
276. [Remove signed EEVDF base-slice bounds](https://github.com/mmm13921/fleur-overclock/commit/6a008c07806d4d0a1f3ff61d5cb7f2c226ff686a) — `6a008c07806d4d0a1f3ff61d5cb7f2c226ff686a`
277. [Fix unsigned scheduler controls and preserve semantic bounds](https://github.com/mmm13921/fleur-overclock/commit/391abdf81410c0fd9fe9db4e77a58d0f52916608) — `391abdf81410c0fd9fe9db4e77a58d0f52916608`
278. [Sync scheduler tunable patch archive](https://github.com/mmm13921/fleur-overclock/commit/14984a490c8f80a86988463a4c872ab26b90dfe9) — `14984a490c8f80a86988463a4c872ab26b90dfe9`
279. [Document unsigned scheduler controls and preserved bounds](https://github.com/mmm13921/fleur-overclock/commit/d301ea4b7e3ceb1ce4bea89bba8f8d94da31ee0e) — `d301ea4b7e3ceb1ce4bea89bba8f8d94da31ee0e`
280. [Document unsigned scheduler controls and preserved bounds](https://github.com/mmm13921/fleur-overclock/commit/28c4c7cd78b981a8710ca4767914d442d2981913) — `28c4c7cd78b981a8710ca4767914d442d2981913`
281. [Add type-aware -1 handling for numeric scheduler sysctls](https://github.com/mmm13921/fleur-overclock/commit/3be83fc5e74f7ed6e5fbb01846ef3df725d7d113) — `3be83fc5e74f7ed6e5fbb01846ef3df725d7d113`
282. [Sync type-aware scheduler limits patch](https://github.com/mmm13921/fleur-overclock/commit/faad1b9ed8d6763f7fd5feea007ef3682076e18d) — `faad1b9ed8d6763f7fd5feea007ef3682076e18d`
283. [Enable signed scheduler -1 maximum sentinel](https://github.com/mmm13921/fleur-overclock/commit/1ff781b2eff722445c2ec1d142e40be58f687c4a) — `1ff781b2eff722445c2ec1d142e40be58f687c4a`
284. [Sync signed scheduler sentinel handler](https://github.com/mmm13921/fleur-overclock/commit/fe39cb5ad41b19b59360f07f72bb8cdb83f13c51) — `fe39cb5ad41b19b59360f07f72bb8cdb83f13c51`
285. [Reject unsupported custom scheduler sentinel handlers](https://github.com/mmm13921/fleur-overclock/commit/e05f7ab1a7f63b4b77d19ac122f9685f36e68770) — `e05f7ab1a7f63b4b77d19ac122f9685f36e68770`
286. [Sync custom scheduler handler guard](https://github.com/mmm13921/fleur-overclock/commit/573dd64d91ca9a80e9030ce2145b7eda37a7c086) — `573dd64d91ca9a80e9030ce2145b7eda37a7c086`
287. [Document type-aware scheduler sentinel handling](https://github.com/mmm13921/fleur-overclock/commit/352f8924d0660296c133bf219d08d6830d37f70b) — `352f8924d0660296c133bf219d08d6830d37f70b`
288. [Document type-aware scheduler sentinel handling](https://github.com/mmm13921/fleur-overclock/commit/21a76ad9cb5ab47ddd06c9c2df1abd3211892c11) — `21a76ad9cb5ab47ddd06c9c2df1abd3211892c11`
289. [Update scheduler limits patch README](https://github.com/mmm13921/fleur-overclock/commit/3b14a51de26550ba302a73a17d3af7bb2de8f45c) — `3b14a51de26550ba302a73a17d3af7bb2de8f45c`
290. [Document scheduler sysctl repair and validation status](https://github.com/mmm13921/fleur-overclock/commit/8a863e9be26600a69f10e628dd48eb132472f72b) — `8a863e9be26600a69f10e628dd48eb132472f72b`
291. [Index scheduler sysctl repair report](https://github.com/mmm13921/fleur-overclock/commit/ed260265f16323ac47d269c3e602e165d024963b) — `ed260265f16323ac47d269c3e602e165d024963b`
292. [Fail closed on unsupported scheduler sysctl handlers](https://github.com/mmm13921/fleur-overclock/commit/b73b361cca09fbd26d63af12d2de687bbbff43db) — `b73b361cca09fbd26d63af12d2de687bbbff43db`
293. [Sync strict scheduler handler audit](https://github.com/mmm13921/fleur-overclock/commit/dbf45fe7c46feb37b6b2588d61b0bd584e997d72) — `dbf45fe7c46feb37b6b2588d61b0bd584e997d72`
294. [Preserve uclamp semantic scheduler ranges](https://github.com/mmm13921/fleur-overclock/commit/8482df3b2598cd6e4ba66ab4dd8f9f0a3c14b083) — `8482df3b2598cd6e4ba66ab4dd8f9f0a3c14b083`
295. [Sync uclamp semantic bounds](https://github.com/mmm13921/fleur-overclock/commit/3b63ec604d3ab372206d84748c8b9bd999ce76f6) — `3b63ec604d3ab372206d84748c8b9bd999ce76f6`
296. [Document preserved uclamp semantic bounds](https://github.com/mmm13921/fleur-overclock/commit/2e336b98ca5e35817a318b5ce40cf1034b752ccc) — `2e336b98ca5e35817a318b5ce40cf1034b752ccc`
297. [Document preserved uclamp semantic bounds](https://github.com/mmm13921/fleur-overclock/commit/a5c60939085c6e4dd8ea4e801b4a81561b75f29b) — `a5c60939085c6e4dd8ea4e801b4a81561b75f29b`
298. [Preserve all uclamp semantic sysctl ranges](https://github.com/mmm13921/fleur-overclock/commit/c03fe9210d7f193d64845b8347da3e0f4f963607) — `c03fe9210d7f193d64845b8347da3e0f4f963607`
299. [Sync uclamp RT default semantic bounds](https://github.com/mmm13921/fleur-overclock/commit/211ac613d8f3944a807f468c544e12d53129f11b) — `211ac613d8f3944a807f468c544e12d53129f11b`
300. [Preserve semantic uclamp scheduler handler](https://github.com/mmm13921/fleur-overclock/commit/b605f103e251589281ae383b95df6e80b3d77701) — `b605f103e251589281ae383b95df6e80b3d77701`
301. [Sync uclamp scheduler handler exception](https://github.com/mmm13921/fleur-overclock/commit/95cf76295804e60c92cdab5ecf276e5bde25409f) — `95cf76295804e60c92cdab5ecf276e5bde25409f`
302. [Keep archived scheduler patch identical to active layer](https://github.com/mmm13921/fleur-overclock/commit/47ae9b59c9d66a2edd006b6bd75a64767b85de15) — `47ae9b59c9d66a2edd006b6bd75a64767b85de15`
303. [Preserve vendor scheduler boolean and threshold semantics](https://github.com/mmm13921/fleur-overclock/commit/de6f5e2a6254c76b7afd62361ec2cda81f6e82a5) — `de6f5e2a6254c76b7afd62361ec2cda81f6e82a5`
304. [Sync vendor scheduler semantic protections](https://github.com/mmm13921/fleur-overclock/commit/c59f2f4d5534d283a08b79b367221ba30a031817) — `c59f2f4d5534d283a08b79b367221ba30a031817`
305. [Clarify scheduler-only tunable patch scope](https://github.com/mmm13921/fleur-overclock/commit/27422f87810d0162dc0bcefd362642bced1d8ffc) — `27422f87810d0162dc0bcefd362642bced1d8ffc`
306. [Clarify scheduler-only tunable patch scope](https://github.com/mmm13921/fleur-overclock/commit/e3580fb4e7359ab7e3d5883eaa397a6e1ef9eba3) — `e3580fb4e7359ab7e3d5883eaa397a6e1ef9eba3`
307. [Clarify scheduler-only limits patch](https://github.com/mmm13921/fleur-overclock/commit/1d33531a70a5ab524f64a385f3130f3cd232d317) — `1d33531a70a5ab524f64a385f3130f3cd232d317`
308. [Record successful scheduler-only repair build](https://github.com/mmm13921/fleur-overclock/commit/59f66b82b7aca49fcccdcb23ff498bdfb25a0d33) — `59f66b82b7aca49fcccdcb23ff498bdfb25a0d33`
309. [Document complete scheduler semantic protections](https://github.com/mmm13921/fleur-overclock/commit/95625d4f4e65a9bccc0856d615b90b83c7862c91) — `95625d4f4e65a9bccc0856d615b90b83c7862c91`
310. [Document complete scheduler semantic protections](https://github.com/mmm13921/fleur-overclock/commit/713e72c6b293d662d008e669149363399a4f23b8) — `713e72c6b293d662d008e669149363399a4f23b8`
311. [Record successful MEYS V7 scheduler sysctl repair build](https://github.com/mmm13921/fleur-overclock/commit/ab0f308030b32348efba15992b254be30c195ea2) — `ab0f308030b32348efba15992b254be30c195ea2`
312. [Sync sysctl kernel buffer ABI repair](https://github.com/mmm13921/fleur-overclock/commit/bfd8b0bcf586be4d26f0c3b6925e1641fc522f14) — `bfd8b0bcf586be4d26f0c3b6925e1641fc522f14`
313. [Document sysctl kernel buffer ABI repair](https://github.com/mmm13921/fleur-overclock/commit/7d6e67a55c2342c0729a50a13b2f4ab93a8be068) — `7d6e67a55c2342c0729a50a13b2f4ab93a8be068`
314. [Document sysctl kernel buffer ABI repair](https://github.com/mmm13921/fleur-overclock/commit/b802ff5deeec4200b611cae80e416442c95959bc) — `b802ff5deeec4200b611cae80e416442c95959bc`
315. [Fix sysctl -1 adapters kernel buffer ABI](https://github.com/mmm13921/fleur-overclock/commit/2cebdbed165b88c0a76dcddd9ca6809245fcbd88) — `2cebdbed165b88c0a76dcddd9ca6809245fcbd88`
316. [Document sysctl callback buffer ABI](https://github.com/mmm13921/fleur-overclock/commit/fd9a7d5b0b78292b1867b8c18da0d59c8e40168e) — `fd9a7d5b0b78292b1867b8c18da0d59c8e40168e`
317. [Record sysctl callback ABI root cause and corrected build](https://github.com/mmm13921/fleur-overclock/commit/1fb8ffeece0f04e05a5c5f861fd812aa86240262) — `1fb8ffeece0f04e05a5c5f861fd812aa86240262`
318. [Wire runtime CPU capacity margin into MEYS V7 build](https://github.com/mmm13921/fleur-overclock/commit/a2facf93ad4d133b234cda6584fbee4ee6938e37) — `a2facf93ad4d133b234cda6584fbee4ee6938e37`
319. [Document runtime CPU capacity margin](https://github.com/mmm13921/fleur-overclock/commit/fbfdb0fd91d153f32a2e9778a7b9153e018fc056) — `fbfdb0fd91d153f32a2e9778a7b9153e018fc056`
320. [Index runtime CPU capacity margin documentation](https://github.com/mmm13921/fleur-overclock/commit/19ca1ac5eb2195ce4ad445cce4f94728ffaf07bc) — `19ca1ac5eb2195ce4ad445cce4f94728ffaf07bc`
321. [Add runtime CPU capacity margin sysctl patcher](https://github.com/mmm13921/fleur-overclock/commit/8b4c7d1c800aa0c78814751a21cf9ced0aefac14) — `8b4c7d1c800aa0c78814751a21cf9ced0aefac14`
322. [Archive runtime CPU capacity margin patcher](https://github.com/mmm13921/fleur-overclock/commit/af022f04817b00eaef82638b71721167181d6b5c) — `af022f04817b00eaef82638b71721167181d6b5c`
323. [Add runtime CPU capacity margin documentation](https://github.com/mmm13921/fleur-overclock/commit/d2f4c2e6777945ee6b21593c32a44e6a8b869eac) — `d2f4c2e6777945ee6b21593c32a44e6a8b869eac`
324. [Record runtime CPU capacity margin implementation](https://github.com/mmm13921/fleur-overclock/commit/991beaba90ac02dbf05b8167ce84cec9f62e6f43) — `991beaba90ac02dbf05b8167ce84cec9f62e6f43`
325. [Fix runtime capacity margin sysctl table insertion](https://github.com/mmm13921/fleur-overclock/commit/935d5f19aee10741e868fe5a530e32b7e929a5df) — `935d5f19aee10741e868fe5a530e32b7e929a5df`
326. [docs: consolidate MEYS V7 baseline and project knowledge](https://github.com/mmm13921/fleur-overclock/commit/9234bef6ba222a44bde361c0aaa80af2b29e3eb8) — `9234bef6ba222a44bde361c0aaa80af2b29e3eb8`
327. [docs: add MEYS V7 repository overview](https://github.com/mmm13921/fleur-overclock/commit/95e69c8a29f7273f98c6cb7bef232e9999b2de32) — `95e69c8a29f7273f98c6cb7bef232e9999b2de32`
328. [docs: make current MEYS V7 state authoritative](https://github.com/mmm13921/fleur-overclock/commit/87fb62e0e9d8a370d66cda5182fadf05bdd2c8fc) — `87fb62e0e9d8a370d66cda5182fadf05bdd2c8fc`
329. [docs: promote boot-confirmed MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/6497b2f6db5f6048655591be6e692f653a3a3d41) — `6497b2f6db5f6048655591be6e692f653a3a3d41`
330. [docs: correct capacity margin frequency isolation and boot status](https://github.com/mmm13921/fleur-overclock/commit/70cf8478765e8cc177455d39ff4c2cbc6f42de51) — `70cf8478765e8cc177455d39ff4c2cbc6f42de51`
331. [docs: pin preflight to boot-confirmed MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/6477714dfcbd502e838d27db41bf78327db5cc6f) — `6477714dfcbd502e838d27db41bf78327db5cc6f`
332. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/041cc5f1ba9407c152bd6e116ddcecef31f7cb71) — `041cc5f1ba9407c152bd6e116ddcecef31f7cb71`
333. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/de7a9ee919286e69668c53bfc33eaa92dce7fe39) — `de7a9ee919286e69668c53bfc33eaa92dce7fe39`
334. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/f7ff2a5cd0c1c78bfde664ecbaec96bc7b09aee6) — `f7ff2a5cd0c1c78bfde664ecbaec96bc7b09aee6`
335. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/b8c99e767c2ba8b39cbe8b7c0558f7d36366dccc) — `b8c99e767c2ba8b39cbe8b7c0558f7d36366dccc`
336. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/8944adbf3f92d7250a92c8fc613449f0cae33566) — `8944adbf3f92d7250a92c8fc613449f0cae33566`
337. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/b10f614f39d6a217e8a73daf1ccb0517023e3e43) — `b10f614f39d6a217e8a73daf1ccb0517023e3e43`
338. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/dfa5ff37107d7d8a274f88ab56a87651d7180b23) — `dfa5ff37107d7d8a274f88ab56a87651d7180b23`
339. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/588f716375e075d1e1980408f5695563208c07a7) — `588f716375e075d1e1980408f5695563208c07a7`
340. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/a11ea8ca1d51442d3cc745af6a9b5714f4781ce2) — `a11ea8ca1d51442d3cc745af6a9b5714f4781ce2`
341. [docs: synchronize domain knowledge with MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/1914595277323fad36182db2460f64f061703e69) — `1914595277323fad36182db2460f64f061703e69`
342. [docs: record boot-confirmed MEYS V7 capacity margin build](https://github.com/mmm13921/fleur-overclock/commit/5972f1beb576538d6a545cd36f2fccb41f06fa3a) — `5972f1beb576538d6a545cd36f2fccb41f06fa3a`
343. [docs: index boot-confirmed MEYS V7 build report](https://github.com/mmm13921/fleur-overclock/commit/481a93a992b94f1c8214fe5e3f086905c7769367) — `481a93a992b94f1c8214fe5e3f086905c7769367`
344. [docs: align capacity margin guide with accepted build](https://github.com/mmm13921/fleur-overclock/commit/311a78ee6079be606befeae43a966d372f284d8c) — `311a78ee6079be606befeae43a966d372f284d8c`
345. [docs: link branch archive to active MEYS V7 baseline](https://github.com/mmm13921/fleur-overclock/commit/8293dd3b56976169b8aa323e3c759725ad1c1a59) — `8293dd3b56976169b8aa323e3c759725ad1c1a59`
346. [Add MEYS V7.1 release workflow](https://github.com/mmm13921/fleur-overclock/commit/da4010faec888a4fd3c8b5ec875703b75c43c0a8) — `da4010faec888a4fd3c8b5ec875703b75c43c0a8`
347. [Document staged core-pair scheduler mode](https://github.com/mmm13921/fleur-overclock/commit/abbdc0edd86c98f869838f93e33d3cd2940822e4) — `abbdc0edd86c98f869838f93e33d3cd2940822e4`
348. [Add build 132 core-paire audit record](https://github.com/mmm13921/fleur-overclock/commit/fdbbd5cf26d506e720758edf26f29f2143b3233e) — `fdbbd5cf26d506e720758edf26f29f2143b3233e`
349. [Add core-pair scheduler documentation](https://github.com/mmm13921/fleur-overclock/commit/e92b053cef20bb18b9dbfd01fbb540614cde2fdb) — `e92b053cef20bb18b9dbfd01fbb540614cde2fdb`
350. [Record core-pair build 132 audit](https://github.com/mmm13921/fleur-overclock/commit/fe69ccaae47deb114410a8d39656b6919f049887) — `fe69ccaae47deb114410a8d39656b6919f049887`
351. [Remove incorrectly named core-paire documentation](https://github.com/mmm13921/fleur-overclock/commit/aff54fbaf96c006574f729a3389c65ab43c8ad09) — `aff54fbaf96c006574f729a3389c65ab43c8ad09`
352. [Remove incorrectly named core-paire documentation](https://github.com/mmm13921/fleur-overclock/commit/f732a7dfd1c3a5c997b23fa11261a6fda4c385b6) — `f732a7dfd1c3a5c997b23fa11261a6fda4c385b6`
353. [Update core-pair docs for Build 150 progressive scheduler](https://github.com/mmm13921/fleur-overclock/commit/3c410de9a09eaaf6508a6e8cf90c6c7298b3a290) — `3c410de9a09eaaf6508a6e8cf90c6c7298b3a290`
354. [Add Build 150 progressive core-pair record](https://github.com/mmm13921/fleur-overclock/commit/d5c0eb1c46663d9936abb08c5f182f3f22b311bd) — `d5c0eb1c46663d9936abb08c5f182f3f22b311bd`
355. [Mark Build 132 as booted historical checkpoint](https://github.com/mmm13921/fleur-overclock/commit/6237fcbeb41aa106d404f120c0ff13691f3d292d) — `6237fcbeb41aa106d404f120c0ff13691f3d292d`
356. [Update project state with core-pair Build 150](https://github.com/mmm13921/fleur-overclock/commit/98dfbdccefeb3985307c04b989539926c2153a9e) — `98dfbdccefeb3985307c04b989539926c2153a9e`
357. [Record Build 132 baseline and Build 150 candidate](https://github.com/mmm13921/fleur-overclock/commit/07b118999ea9ff7b6b994f024e3d9e712ebc60d0) — `07b118999ea9ff7b6b994f024e3d9e712ebc60d0`
358. [Refresh knowledge index for core-pair Build 150](https://github.com/mmm13921/fleur-overclock/commit/d85fd98cc92ee1a3c57c279af6154e7352370fbb) — `d85fd98cc92ee1a3c57c279af6154e7352370fbb`
359. [Update repository README with core-pair Build 150](https://github.com/mmm13921/fleur-overclock/commit/472662b80bcef0a87f4a8b950dcb9cdb7513f623) — `472662b80bcef0a87f4a8b950dcb9cdb7513f623`
360. [Document MT6781 BIG OPP ceiling and scheduler corrections](https://github.com/mmm13921/fleur-overclock/commit/616247835a4accf683f6c90d79ff37407bc35696) — `616247835a4accf683f6c90d79ff37407bc35696`
361. [Document MT6781 BIG OPP ceiling and scheduler corrections](https://github.com/mmm13921/fleur-overclock/commit/7cb4fbc0af4b979fe15813b99b3f609efcb72564) — `7cb4fbc0af4b979fe15813b99b3f609efcb72564`
362. [Document MT6781 BIG OPP ceiling and scheduler corrections](https://github.com/mmm13921/fleur-overclock/commit/cd5df7bfe27e3941a0ad7e377d38f44c228e5741) — `cd5df7bfe27e3941a0ad7e377d38f44c228e5741`
363. [Correct core-pair docs for busy-first placement and OPP ceiling](https://github.com/mmm13921/fleur-overclock/commit/ca1a8d130a808fed57d04cfc550f92abb9c7e233) — `ca1a8d130a808fed57d04cfc550f92abb9c7e233`
364. [Record core-pair scheduler failure analysis and Build 156 candidate](https://github.com/mmm13921/fleur-overclock/commit/07735bc6b8503ac5e3b9fff9e23199c34dd88c8f) — `07735bc6b8503ac5e3b9fff9e23199c34dd88c8f`
365. [Promote Build 156 as corrective candidate in baseline ledger](https://github.com/mmm13921/fleur-overclock/commit/b2e60482bf4cb9bfb946860f00f7d490f5217038) — `b2e60482bf4cb9bfb946860f00f7d490f5217038`
366. [Update core-pair guide to Build 156 corrective candidate](https://github.com/mmm13921/fleur-overclock/commit/c31deb7731a9a25df9fa6caa85190a5b6e177e79) — `c31deb7731a9a25df9fa6caa85190a5b6e177e79`
367. [Correct knowledge index for scheduler baseline and Build 156](https://github.com/mmm13921/fleur-overclock/commit/cf37fd1f6f73c035e5cfa32c5af6dbb2d37ac65a) — `cf37fd1f6f73c035e5cfa32c5af6dbb2d37ac65a`
368. [docs: sync main with MEYS V7.3 project state](https://github.com/mmm13921/fleur-overclock/commit/bae9ca66090ffcdc245fda3e946c7ccf7ec8ae35) — `bae9ca66090ffcdc245fda3e946c7ccf7ec8ae35`
369. [docs: refresh subsystem indexes for V7.3](https://github.com/mmm13921/fleur-overclock/commit/587b703ac1852764872e4ce369d22a99a26cf61b) — `587b703ac1852764872e4ce369d22a99a26cf61b`
370. [docs: align core-pair and debug records with V7.3 track](https://github.com/mmm13921/fleur-overclock/commit/9b7baf3ac76878418534ab653f7f185aae4cc473) — `9b7baf3ac76878418534ab653f7f185aae4cc473`
371. [ci: add manual MEYS release publisher](https://github.com/mmm13921/fleur-overclock/commit/c22fb12ca9c4a79d0425bc937bd9723b8c659af7) — `c22fb12ca9c4a79d0425bc937bd9723b8c659af7`
372. [ci: auto-publish MEYS V7.6 latest release](https://github.com/mmm13921/fleur-overclock/commit/bf78da177674b9634745875c4e353f946fc2bbe8) — `bf78da177674b9634745875c4e353f946fc2bbe8`
373. [ci: fix release workflow verification output](https://github.com/mmm13921/fleur-overclock/commit/beeb65e19a953cc77760bf6fd1df8c10928e698f) — `beeb65e19a953cc77760bf6fd1df8c10928e698f`
374. [ci: add isolated full SEA filesystem test workflow](https://github.com/mmm13921/fleur-overclock/commit/c0bd7c9ce220a03190ab0a38ea80da9134864d1f) — `c0bd7c9ce220a03190ab0a38ea80da9134864d1f`
375. [ci: support head checkout for isolated FS PR builds](https://github.com/mmm13921/fleur-overclock/commit/e737b7f96b6874732133e1716a890812d2c34ca8) — `e737b7f96b6874732133e1716a890812d2c34ca8`
376. [ci: remove temporary filesystem test workflow](https://github.com/mmm13921/fleur-overclock/commit/9ff69e981af4fbe9e338ea0af79f3fda3d085a77) — `9ff69e981af4fbe9e338ea0af79f3fda3d085a77`
377. [docs: archive MEYS virtual core design and validation](https://github.com/mmm13921/fleur-overclock/commit/a408ae803125941bf0b6fe4ba3adb2ceda146cf6) — `a408ae803125941bf0b6fe4ba3adb2ceda146cf6`
378. [docs: archive MEYS virtual core design and validation](https://github.com/mmm13921/fleur-overclock/commit/eeb6d8ab70ec0e40614532fb51dbbe0f6d6024bc) — `eeb6d8ab70ec0e40614532fb51dbbe0f6d6024bc`
379. [docs: archive MEYS virtual core design and validation](https://github.com/mmm13921/fleur-overclock/commit/7716b3be2724036b9fbe28d2949e351addecc8b8) — `7716b3be2724036b9fbe28d2949e351addecc8b8`
380. [docs: archive MEYS virtual core design and validation](https://github.com/mmm13921/fleur-overclock/commit/b1a10d0de0c05d77387788040b00341d024a51df) — `b1a10d0de0c05d77387788040b00341d024a51df`
381. [docs: archive MEYS virtual core design and validation](https://github.com/mmm13921/fleur-overclock/commit/17ce721707d31cebd9cc94d41b94fac36e2143f4) — `17ce721707d31cebd9cc94d41b94fac36e2143f4`
382. [docs: archive virtual core patcher snapshot](https://github.com/mmm13921/fleur-overclock/commit/ba1b06e13fbedb8cf060c5101e32aae8f2a830a0) — `ba1b06e13fbedb8cf060c5101e32aae8f2a830a0`
383. [docs: refresh main project overview for virtual core work](https://github.com/mmm13921/fleur-overclock/commit/847d93e84da2100d6e995ee7fafc4270a8aed3c3) — `847d93e84da2100d6e995ee7fafc4270a8aed3c3`
384. [docs: update main knowledge for MEYS virtual core](https://github.com/mmm13921/fleur-overclock/commit/2608fd379903d53078af4d09202a850b244662fd) — `2608fd379903d53078af4d09202a850b244662fd`
385. [docs: update main knowledge for MEYS virtual core](https://github.com/mmm13921/fleur-overclock/commit/0b9129f2bb2be19822fc89b87fdf236f999b2a0f) — `0b9129f2bb2be19822fc89b87fdf236f999b2a0f`
386. [docs: update main knowledge for MEYS virtual core](https://github.com/mmm13921/fleur-overclock/commit/a180ca1ed7f7334286a2a95f36fb24a998727e05) — `a180ca1ed7f7334286a2a95f36fb24a998727e05`
387. [docs: update main knowledge for MEYS virtual core](https://github.com/mmm13921/fleur-overclock/commit/d0385eea3daef31d17bd0c77e6bc1ed2594d8483) — `d0385eea3daef31d17bd0c77e6bc1ed2594d8483`
388. [docs: update main knowledge for MEYS virtual core](https://github.com/mmm13921/fleur-overclock/commit/dd715f766d89b39e59377f563cbe5c2f1cff17e1) — `dd715f766d89b39e59377f563cbe5c2f1cff17e1`
389. [docs: update main knowledge for MEYS virtual core](https://github.com/mmm13921/fleur-overclock/commit/5973899a11136c5fd7c56956c540de288ad9ce04) — `5973899a11136c5fd7c56956c540de288ad9ce04`
390. [feat: add virtual core patcher to main](https://github.com/mmm13921/fleur-overclock/commit/53169fb1266a73bbd89a18f19f1f4124d7b78010) — `53169fb1266a73bbd89a18f19f1f4124d7b78010`
391. [build: integrate optional virtual core patch into main builder](https://github.com/mmm13921/fleur-overclock/commit/463869b604ccd5e910e0322eefc31a4c75aefa6a) — `463869b604ccd5e910e0322eefc31a4c75aefa6a`
392. [ci: add main virtual core build workflow](https://github.com/mmm13921/fleur-overclock/commit/7ce1f2dc3084cdf3c474d08ea05d63d7cca6324e) — `7ce1f2dc3084cdf3c474d08ea05d63d7cca6324e`
393. [ci: trigger main virtual core validation build](https://github.com/mmm13921/fleur-overclock/commit/46d25f9dd0e364ff84a755d308e607c30df60fe1) — `46d25f9dd0e364ff84a755d308e607c30df60fe1`
394. [docs: point virtual core docs to active main patcher](https://github.com/mmm13921/fleur-overclock/commit/8cabaff120bed8209999b9cff010fe757db07778) — `8cabaff120bed8209999b9cff010fe757db07778`
395. [chore: remove duplicate archived virtual core patcher](https://github.com/mmm13921/fleur-overclock/commit/97f1986874e0e22f84966f935ad8fa03a9a01bf1) — `97f1986874e0e22f84966f935ad8fa03a9a01bf1`
396. [docs: link virtual core docs to active patcher](https://github.com/mmm13921/fleur-overclock/commit/1f2ef1f79a29d523552de78c549443e282c83aa1) — `1f2ef1f79a29d523552de78c549443e282c83aa1`
397. [fix: allow virtual core build label](https://github.com/mmm13921/fleur-overclock/commit/b732991cf6f2f25281b0fcec9fb99404c3fc854d) — `b732991cf6f2f25281b0fcec9fb99404c3fc854d`
398. [feat: add virtual CPU sysfs aliases](https://github.com/mmm13921/fleur-overclock/commit/ab88a6614bbaa74d22cecdc1558ba1bb7f8a0dad) — `ab88a6614bbaa74d22cecdc1558ba1bb7f8a0dad`
399. [fix: correct virtual sysfs patch template](https://github.com/mmm13921/fleur-overclock/commit/1b6e14838cebc04ab051c98b502c06ceea0a2070) — `1b6e14838cebc04ab051c98b502c06ceea0a2070`
400. [fix: match CPU sysfs source anchors](https://github.com/mmm13921/fleur-overclock/commit/7f3d2e50fa3965cc2e6c299c6bbf1e79fe719537) — `7f3d2e50fa3965cc2e6c299c6bbf1e79fe719537`
401. [fix: include kobject API for sysfs aliases](https://github.com/mmm13921/fleur-overclock/commit/04198437d7ac38187ac41d7af3a786803bba7e06) — `04198437d7ac38187ac41d7af3a786803bba7e06`
402. [feat: mirror virtual CPU interrupt counters](https://github.com/mmm13921/fleur-overclock/commit/bde16dc5fc7398d424e11b76d48ffeb159b735c5) — `bde16dc5fc7398d424e11b76d48ffeb159b735c5`
403. [fix: use real newlines in CPU sysfs source edits](https://github.com/mmm13921/fleur-overclock/commit/7e032b669b144f39b972d779faf71078b9c6afb1) — `7e032b669b144f39b972d779faf71078b9c6afb1`
404. [feat: expose virtual CPU topology directory](https://github.com/mmm13921/fleur-overclock/commit/0716f22264b995ee352a5bd42b5a415ccc8692d3) — `0716f22264b995ee352a5bd42b5a415ccc8692d3`
405. [fix: correct virtual CPU sysfs init anchor](https://github.com/mmm13921/fleur-overclock/commit/afe32110b05edf250e43ff974048fbaa1364f755) — `afe32110b05edf250e43ff974048fbaa1364f755`
406. [docs: refresh virtual CPU design and build status](https://github.com/mmm13921/fleur-overclock/commit/e5891c86d078f5ca3ed3dd2ad870211f3bd4cc8c) — `e5891c86d078f5ca3ed3dd2ad870211f3bd4cc8c`
407. [docs: refresh virtual CPU design and build status](https://github.com/mmm13921/fleur-overclock/commit/0d344c83618ab4b4b56b7662190f7d7f366b5d97) — `0d344c83618ab4b4b56b7662190f7d7f366b5d97`
408. [docs: refresh virtual CPU design and build status](https://github.com/mmm13921/fleur-overclock/commit/c3824ae2194001297c9ac9ba8e8b15487010212f) — `c3824ae2194001297c9ac9ba8e8b15487010212f`
409. [docs: refresh virtual CPU design and build status](https://github.com/mmm13921/fleur-overclock/commit/3dc97304c29a5e01171b440e910f9f411b1884ce) — `3dc97304c29a5e01171b440e910f9f411b1884ce`
410. [docs: refresh virtual CPU design and build status](https://github.com/mmm13921/fleur-overclock/commit/a0302ed9ac6d3709d5817a9bddd297b82722301c) — `a0302ed9ac6d3709d5817a9bddd297b82722301c`
411. [Publish MEYS V7.9 release](https://github.com/mmm13921/fleur-overclock/commit/48ed8d612cdd3adc9719b1bfb1e39a64b63b75bb) — `48ed8d612cdd3adc9719b1bfb1e39a64b63b75bb`
412. [docs: add BPF implementation archive](https://github.com/mmm13921/fleur-overclock/commit/f4e6158d216e55ecf1be5fba308eacdb893bfdc6) — `f4e6158d216e55ecf1be5fba308eacdb893bfdc6`
413. [docs: add BPF implementation archive](https://github.com/mmm13921/fleur-overclock/commit/d67524bec54d9362135456ab03adccbabd355d9b) — `d67524bec54d9362135456ab03adccbabd355d9b`
414. [docs: add BPF implementation archive](https://github.com/mmm13921/fleur-overclock/commit/7ab73b078b445d909dc90e1e9ef3efb5ff9ef7bf) — `7ab73b078b445d909dc90e1e9ef3efb5ff9ef7bf`
415. [docs: update main README for MEYS V8.0 BPF](https://github.com/mmm13921/fleur-overclock/commit/8c4ae302de814bc57688e45fb27d48e4587b3c78) — `8c4ae302de814bc57688e45fb27d48e4587b3c78`
416. [docs: record MEYS V7.9 BPF and V8.0 status](https://github.com/mmm13921/fleur-overclock/commit/e22ab842fcd650585f496495f170c5edf349cea6) — `e22ab842fcd650585f496495f170c5edf349cea6`
417. [docs: record V7.9 BPF and V8.0 build baseline](https://github.com/mmm13921/fleur-overclock/commit/5175287ee89dc969f4b5e9d9ac318ac62ad18b6c) — `5175287ee89dc969f4b5e9d9ac318ac62ad18b6c`
418. [docs: append MEYS BPF milestone and V8.0 continuation](https://github.com/mmm13921/fleur-overclock/commit/cac2932b184f028ea991552e2276328de166f1d1) — `cac2932b184f028ea991552e2276328de166f1d1`
419. [docs: index BPF implementation and V8.0 candidate](https://github.com/mmm13921/fleur-overclock/commit/2273fdb64b09519518a530d362e2f67a7c899af4) — `2273fdb64b09519518a530d362e2f67a7c899af4`
420. [docs: index Android BPF implementation and V8.0 build](https://github.com/mmm13921/fleur-overclock/commit/9189a903331fa3b46bad96712fbb20d5ea70eb9f) — `9189a903331fa3b46bad96712fbb20d5ea70eb9f`
421. [docs: add Fleux V12 BPF integration kit](https://github.com/mmm13921/fleur-overclock/commit/31977db4488e18f3a5948d4f62d41ee0914f5f25) — `31977db4488e18f3a5948d4f62d41ee0914f5f25`
422. [docs: add Fleux V12 BPF source patch](https://github.com/mmm13921/fleur-overclock/commit/1c74a17fe31deafde29d2e5116bd12dc2176ba9a) — `1c74a17fe31deafde29d2e5116bd12dc2176ba9a`
423. [docs: add Fleux V12 Android BPF config fragment](https://github.com/mmm13921/fleur-overclock/commit/4936a47691b2003bc2feaceb81221430f9d35391) — `4936a47691b2003bc2feaceb81221430f9d35391`
424. [docs: fix Fleux V12 BPF patch formatting](https://github.com/mmm13921/fleur-overclock/commit/184bc04f39537fbd623d3a7b39433638f5fb11e6) — `184bc04f39537fbd623d3a7b39433638f5fb11e6`
425. [docs: add Fleux V12 BPF apply and config checker](https://github.com/mmm13921/fleur-overclock/commit/b050ff5432c33fb8d96b7a99cbbc30e5b66acc78) — `b050ff5432c33fb8d96b7a99cbbc30e5b66acc78`
426. [docs: clarify Fleux V12 BPF patch scope and validation](https://github.com/mmm13921/fleur-overclock/commit/d99aefe982e7b865a5a8b4deb9942a13dba6acb8) — `d99aefe982e7b865a5a8b4deb9942a13dba6acb8`
427. [fix: guard Fleux V12 BPF source patch variants](https://github.com/mmm13921/fleur-overclock/commit/17f196bcc1a032d67b5c51e0e232202b8917eb2b) — `17f196bcc1a032d67b5c51e0e232202b8917eb2b`
428. [ci: register MEYS V8.0 workflow for isolated SUGOV fix](https://github.com/mmm13921/fleur-overclock/commit/e2f149601bfdaa1c5eecaa10828447b054ad4f47) — `e2f149601bfdaa1c5eecaa10828447b054ad4f47`
429. [docs: add VSMT design and update project indexes](https://github.com/mmm13921/fleur-overclock/commit/cc88d4f67f0d7ca0cd27527591f0d58c985bb759) — `cc88d4f67f0d7ca0cd27527591f0d58c985bb759`
430. [docs: record VSMT status in project knowledge](https://github.com/mmm13921/fleur-overclock/commit/b5ed37e9da853aa55fa3105f48c9dfa97b2407df) — `b5ed37e9da853aa55fa3105f48c9dfa97b2407df`
431. [docs: index every repository folder and refresh debug archive](https://github.com/mmm13921/fleur-overclock/commit/3f43a43ea8f4601cb576b8361327602543704183) — `3f43a43ea8f4601cb576b8361327602543704183`
432. [Add default-branch MEYS V8.1 LLVM 23.1.7 workflow](https://github.com/mmm13921/fleur-overclock/commit/9bb711cff42803fc15b98d9d4e28745779b02f26) — `9bb711cff42803fc15b98d9d4e28745779b02f26`
433. [Publish MEYS V8.2 with verified changelog](https://github.com/mmm13921/fleur-overclock/commit/55debdb3137b07abe34f480ed821ef6fa5fc9430) — `55debdb3137b07abe34f480ed821ef6fa5fc9430`
434. [Fix MEYS V8.2 release build references](https://github.com/mmm13921/fleur-overclock/commit/c2bd6d90e00461aa78cbe6d852f139ec500fb49a) — `c2bd6d90e00461aa78cbe6d852f139ec500fb49a`
435. [Add isolated MLGO toolchain probe workflow](https://github.com/mmm13921/fleur-overclock/commit/f3d69862aec5a317358606f6cb33fa4ffa24d705) — `f3d69862aec5a317358606f6cb33fa4ffa24d705`
436. [Add compiler documentation: کامپایلر ها/README.md](https://github.com/mmm13921/fleur-overclock/commit/fb1080f6e93586b87755f1d30f8ace4a87923091) — `fb1080f6e93586b87755f1d30f8ace4a87923091`
437. [Add compiler documentation: کامپایلر ها/ThinLTO/README.md](https://github.com/mmm13921/fleur-overclock/commit/a93767672a809f511e1544f1dc548a3d88becd94) — `a93767672a809f511e1544f1dc548a3d88becd94`
438. [Add compiler documentation: کامپایلر ها/Machine-Outliner/README.md](https://github.com/mmm13921/fleur-overclock/commit/ff6908eb881420e68239ac6921382d25be71465b) — `ff6908eb881420e68239ac6921382d25be71465b`
439. [Add compiler documentation: کامپایلر ها/IPSCCP/README.md](https://github.com/mmm13921/fleur-overclock/commit/afda9495cba0277d2a176a6fe9a393af9ec198b3) — `afda9495cba0277d2a176a6fe9a393af9ec198b3`
440. [Add compiler documentation: کامپایلر ها/GlobalISel/README.md](https://github.com/mmm13921/fleur-overclock/commit/4ace809a604a870081135b8a7c8856b0b63f2a08) — `4ace809a604a870081135b8a7c8856b0b63f2a08`
441. [Add MEYS V8.3 Propeller experiment workflow](https://github.com/mmm13921/fleur-overclock/commit/c752dc3c0025947275cf1e16b0a5487fdf8fd9c6) — `c752dc3c0025947275cf1e16b0a5487fdf8fd9c6`
442. [Include Propeller audit in MEYS V8.3 package](https://github.com/mmm13921/fleur-overclock/commit/0a23b4e250c32e3b6de71a940931463e708ab0dd) — `0a23b4e250c32e3b6de71a940931463e708ab0dd`
443. [Add MEYS V8.4 release workflow](https://github.com/mmm13921/fleur-overclock/commit/f8cc1186b39784cc69f97fcfabea8b6e471104cf) — `f8cc1186b39784cc69f97fcfabea8b6e471104cf`
444. [Fix V8.4 release checksum validation](https://github.com/mmm13921/fleur-overclock/commit/0acd7651b64f66b835821e7987a3e12cc44c8213) — `0acd7651b64f66b835821e7987a3e12cc44c8213`
445. [Translate compiler documentation to English and rename folder](https://github.com/mmm13921/fleur-overclock/commit/9e9750e960511efe9a46072163b9de853f648930) — `9e9750e960511efe9a46072163b9de853f648930`
446. [Register MEYS V8.6 CPU core build workflow](https://github.com/mmm13921/fleur-overclock/commit/0139243b4363b969e2cf9877513969dfe8289745) — `0139243b4363b969e2cf9877513969dfe8289745`
447. [Add MEYS V8.5 memory optimization workflow](https://github.com/mmm13921/fleur-overclock/commit/07155e6ffd4cf62c6e13e1910bcf75fab7359d04) — `07155e6ffd4cf62c6e13e1910bcf75fab7359d04`
448. [Fix MEYS V8.5 workflow triggers and paths](https://github.com/mmm13921/fleur-overclock/commit/bcb22498d64031e1887345a62b5db7308d4f105a) — `bcb22498d64031e1887345a62b5db7308d4f105a`
449. [Set exact MEYS V8.5 build name](https://github.com/mmm13921/fleur-overclock/commit/3f46ac7d00eae977b39b800aa9acd339dfa6e889) — `3f46ac7d00eae977b39b800aa9acd339dfa6e889`
450. [Finalize MEYS V8.5 artifact naming](https://github.com/mmm13921/fleur-overclock/commit/c58be324f02d66fa51a397db76e2d31e98d141ff) — `c58be324f02d66fa51a397db76e2d31e98d141ff`
451. [Include memory optimization audit in AnyKernel ZIP](https://github.com/mmm13921/fleur-overclock/commit/008c653e468d4cab23de47f1553c3c2dc6a66d3d) — `008c653e468d4cab23de47f1553c3c2dc6a66d3d`
452. [Use descriptive memory optimization branch and exact build name](https://github.com/mmm13921/fleur-overclock/commit/942c348092c5ee5e5aa157a372c8ffc0f6d929b0) — `942c348092c5ee5e5aa157a372c8ffc0f6d929b0`
453. [Track AnyKernel installer changes for MEYS V8.5](https://github.com/mmm13921/fleur-overclock/commit/7b084f15ca2ae69213b5aa2fc0b05e73e5e24cb6) — `7b084f15ca2ae69213b5aa2fc0b05e73e5e24cb6`
454. [Add MEYS V8.5 release workflow](https://github.com/mmm13921/fleur-overclock/commit/b8a45f917e511e83bba83acce63e1de86b66af3e) — `b8a45f917e511e83bba83acce63e1de86b66af3e`
455. [Add MEYS V8.6 release workflow](https://github.com/mmm13921/fleur-overclock/commit/e1a8d7f92782167780e9f258602654d892c5e128) — `e1a8d7f92782167780e9f258602654d892c5e128`
456. [Add MEYS V8.7 release workflow](https://github.com/mmm13921/fleur-overclock/commit/9ddec9e0e8630809bfd0ae3cf32fa85b8832491f) — `9ddec9e0e8630809bfd0ae3cf32fa85b8832491f`
457. [Fix MEYS V8.7 release verification](https://github.com/mmm13921/fleur-overclock/commit/fb71f6f8dd2cb188ea67bff93f2e9fce0c2c1122) — `fb71f6f8dd2cb188ea67bff93f2e9fce0c2c1122`
458. [Add MEYS V8.8 pre-release workflow](https://github.com/mmm13921/fleur-overclock/commit/c08fdac14f9785c7da0869a8451619142c5cf550) — `c08fdac14f9785c7da0869a8451619142c5cf550`
459. [Publish boot-verified MEYS V8.8 SEA modem NoIRQ pre-release](https://github.com/mmm13921/fleur-overclock/commit/7908f37bfc76dc0ae669b571b9766ed516e998aa) — `7908f37bfc76dc0ae669b571b9766ed516e998aa`
460. [Add MEYS V8.8 Mode 1 pre-release workflow](https://github.com/mmm13921/fleur-overclock/commit/b42ab7b0fdd073c7a1b23a73eab4bfd8a7324215) — `b42ab7b0fdd073c7a1b23a73eab4bfd8a7324215`
461. [Add manual MEYS V8.8 stable release workflow](https://github.com/mmm13921/fleur-overclock/commit/ce7425d8925734cfe8d577c5aeaebad969cb907d) — `ce7425d8925734cfe8d577c5aeaebad969cb907d`
462. [Add MEYS V1.0 4.14 build workflow](https://github.com/mmm13921/fleur-overclock/commit/1d9f4683b9e915c31b262d7f0498141131418906) — `1d9f4683b9e915c31b262d7f0498141131418906`
463. [Add manual ChatGPT API workflow](https://github.com/mmm13921/fleur-overclock/commit/7ab5b6e121c89552abbae73da5a4e79711d248fc) — `7ab5b6e121c89552abbae73da5a4e79711d248fc`
464. [docs: archive branch inventory before cleanup](https://github.com/mmm13921/fleur-overclock/commit/c4836f9a71c2658f8e542ea5e713bdbbdc4dc126) — `c4836f9a71c2658f8e542ea5e713bdbbdc4dc126`
465. [archive: preserve Linux 6.18 EEVDF delayed-dequeue backport](https://github.com/mmm13921/fleur-overclock/commit/ed2197d0b0b830eeb6664af296161807cb1b0c46) — `ed2197d0b0b830eeb6664af296161807cb1b0c46`
466. [archive: preserve scripts/apply_full_sea_fs.py from test/fs-sea-419191-full](https://github.com/mmm13921/fleur-overclock/commit/b0ef74fb486d428b6cbddb4e81bcb72688b911c7) — `b0ef74fb486d428b6cbddb4e81bcb72688b911c7`
467. [archive: preserve scripts/apply_fs_414_port.py from fs-4.14-port](https://github.com/mmm13921/fleur-overclock/commit/5a3c1da58792bb62e8e10f22fe014cba115a406e) — `5a3c1da58792bb62e8e10f22fe014cba115a406e`
468. [archive: preserve scripts/apply_cpuidle_tuning.py from test/fs-sea-419191-full](https://github.com/mmm13921/fleur-overclock/commit/02ce54b5268e14018ac24c5059127b1c688d1e26) — `02ce54b5268e14018ac24c5059127b1c688d1e26`
469. [archive: preserve scripts/apply_governor_independent_eas.py from modem-4.14-full-port](https://github.com/mmm13921/fleur-overclock/commit/bfba3d20d203426287bb8009530822fdf39e1404) — `bfba3d20d203426287bb8009530822fdf39e1404`
470. [archive: preserve scripts/apply_hmp_governor_isolation.py from modem-4.14-full-port](https://github.com/mmm13921/fleur-overclock/commit/eaee6e4317ab8efbe9bd712e84ed8bf333d74e3d) — `eaee6e4317ab8efbe9bd712e84ed8bf333d74e3d`
471. [archive: preserve scripts/audit_modem_stack.py from meys-vx-v18-build30-eevdf-fs419191-test](https://github.com/mmm13921/fleur-overclock/commit/35591cdd7b26f5998dfbf0a6094eedd932637147) — `35591cdd7b26f5998dfbf0a6094eedd932637147`
472. [archive: preserve docs/modem-pm-port.md from meys-vx-v18-build30-eevdf-fs419191-test](https://github.com/mmm13921/fleur-overclock/commit/d4e38e38c707498fcbef3ca3332635543000e223) — `d4e38e38c707498fcbef3ca3332635543000e223`
473. [archive: preserve docs/cpuidle-runtime-controls.md from test/fs-sea-419191-full](https://github.com/mmm13921/fleur-overclock/commit/9b7ae4e45b08385a3b915bf69b6baba79f525f84) — `9b7ae4e45b08385a3b915bf69b6baba79f525f84`
474. [archive: preserve docs/cpu-capacity-margin-sysctl.md from test/fs-sea-419191-full](https://github.com/mmm13921/fleur-overclock/commit/e7789d8be1bb222ef50c62c311253c095523b855) — `e7789d8be1bb222ef50c62c311253c095523b855`
475. [archive: preserve eevdf/delayed-dequeue-port-map.md from E6.18](https://github.com/mmm13921/fleur-overclock/commit/c0dcdc970173409f4568b5cf7e93ff97e3f0c5d9) — `c0dcdc970173409f4568b5cf7e93ff97e3f0c5d9`
476. [docs: record preserved branch-specific artifacts](https://github.com/mmm13921/fleur-overclock/commit/209d1cf195c404698a675df8b3d8aa0620063333) — `209d1cf195c404698a675df8b3d8aa0620063333`
477. [archive: preserve eevdf/PORTING_MATRIX.md from meys-eevdf-618-porting](https://github.com/mmm13921/fleur-overclock/commit/565c213e30a06328ea540b3bbd920cb089bee22f) — `565c213e30a06328ea540b3bbd920cb089bee22f`
478. [archive: preserve eevdf/patches/0002-dequeue-bool.py from meys-eevdf-618-porting](https://github.com/mmm13921/fleur-overclock/commit/fb62fd4cf966727542e7814fa61c0d5c8439d5ef) — `fb62fd4cf966727542e7814fa61c0d5c8439d5ef`
479. [archive: preserve eevdf/patches/0003-delayed-dequeue-618.py from meys-eevdf-618-porting](https://github.com/mmm13921/fleur-overclock/commit/329573f585d086c5b937bd4c5ce2bd1fec422785) — `329573f585d086c5b937bd4c5ce2bd1fec422785`
480. [archive: preserve modem/PORT_STATUS.md from meys-vx-v15-modem414-eevdf618](https://github.com/mmm13921/fleur-overclock/commit/8c9da8245f68f9434e69b7e635a190f42c5cc4a2) — `8c9da8245f68f9434e69b7e635a190f42c5cc4a2`
481. [archive: preserve modem/ROOT_CAUSE_4.14.md from meys-vx-v15-modem414-eevdf618](https://github.com/mmm13921/fleur-overclock/commit/a6a71c11d322bc165e8a1a305f45b94027447f99) — `a6a71c11d322bc165e8a1a305f45b94027447f99`
482. [archive: preserve .github/workflows/build-v17-build30-eevdf.yml from meys-vx-v17-build30-eevdf618-modemaudit](https://github.com/mmm13921/fleur-overclock/commit/965231e5fb3ee9c80b3f6bb05b7763357c557072) — `965231e5fb3ee9c80b3f6bb05b7763357c557072`
483. [archive: preserve scripts/anykernel_build30_eevdf.sh from meys-vx-v18-build30-eevdf-fs419191-test](https://github.com/mmm13921/fleur-overclock/commit/aa9f0b862226652f3ea2ec6c977d5d7116408c8f) — `aa9f0b862226652f3ea2ec6c977d5d7116408c8f`
484. [archive: preserve docs/scheduler-modes-port.md from meys-vx-v18-build30-eevdf-fs419191-test](https://github.com/mmm13921/fleur-overclock/commit/fa92e08eefcf4e0ab9eae5d7e8fbb9f720c115f0) — `fa92e08eefcf4e0ab9eae5d7e8fbb9f720c115f0`
485. [archive: preserve scripts/apply_fleux_eas_native_migration.py from test/meys-v8.9-fleux13-stock](https://github.com/mmm13921/fleur-overclock/commit/1117f8adf6f0261360a4e48097b452c5e9b09377) — `1117f8adf6f0261360a4e48097b452c5e9b09377`
486. [archive: preserve scripts/audit_fleux_v13.py from test/meys-v8.9-fleux13-stock](https://github.com/mmm13921/fleur-overclock/commit/e08922909644a3affc5620ae4340eac1b20c0f3b) — `e08922909644a3affc5620ae4340eac1b20c0f3b`
487. [archive: preserve scripts/anykernel_fleux13_stock.sh from test/meys-v8.9-fleux13-stock](https://github.com/mmm13921/fleur-overclock/commit/8df21043047a1fd8326feedfffb32c5098d052a4) — `8df21043047a1fd8326feedfffb32c5098d052a4`
488. [archive: preserve docs/vsmt-domain2-load-balance.md from test/meys-v8.9-capacity-margin-refresh](https://github.com/mmm13921/fleur-overclock/commit/5a1e09d4d29d17ea3ff56de317e6bb0d7d9d0b1e) — `5a1e09d4d29d17ea3ff56de317e6bb0d7d9d0b1e`
489. [archive: preserve docs/vsmt-software-lanes.md from test/meys-v8.9-capacity-margin-refresh](https://github.com/mmm13921/fleur-overclock/commit/b73f239c9e430110864e7d2cff8bf995a3188492) — `b73f239c9e430110864e7d2cff8bf995a3188492`
490. [archive: preserve scripts/apply_vsmt_lanes.py from test/meys-v8.9-capacity-margin-refresh](https://github.com/mmm13921/fleur-overclock/commit/7aa18558764a39ae50791c7bfb7780f9def9cef4) — `7aa18558764a39ae50791c7bfb7780f9def9cef4`
491. [archive: preserve scripts/apply_xiaomi_touch.py from test/meys-v8.9-capacity-margin-refresh](https://github.com/mmm13921/fleur-overclock/commit/36e3997925c4797f92678a51ef58eed99266654f) — `36e3997925c4797f92678a51ef58eed99266654f`
492. [docs: record second branch preservation pass](https://github.com/mmm13921/fleur-overclock/commit/246c5f8ec7c88afb8a1d4285a75e1abe4c062da3) — `246c5f8ec7c88afb8a1d4285a75e1abe4c062da3`
493. [Add verified full-history archive and branch cleanup workflow](https://github.com/mmm13921/fleur-overclock/commit/6abfafe3a4be8a51c3aff10a216e72d54893df18) — `6abfafe3a4be8a51c3aff10a216e72d54893df18`
494. [Remove external action dependency from archive workflow](https://github.com/mmm13921/fleur-overclock/commit/a479bdca2b1424f7821de6848a42b4af58f1de98) — `a479bdca2b1424f7821de6848a42b4af58f1de98`
495. [Archive complete commit history for all branches](https://github.com/mmm13921/fleur-overclock/commit/6b68350e46ef000104da200d1a968b10521fda9b) — `6b68350e46ef000104da200d1a968b10521fda9b`
496. [ci: add automatic MEYS V9.0 stable release workflow](https://github.com/mmm13921/fleur-overclock/commit/b5a5a0e0cb237f0fc5baa1a95397142925be62d6) — `b5a5a0e0cb237f0fc5baa1a95397142925be62d6`
497. [ci: add MEYS V9.0 stable release workflow](https://github.com/mmm13921/fleur-overclock/commit/c7d52070e25e1bd53759d20fe8f355ad7134334d) — `c7d52070e25e1bd53759d20fe8f355ad7134334d`
498. [Make MEYS V9.0 release workflow auto-publish verified build](https://github.com/mmm13921/fleur-overclock/commit/6cc1dfe9d56d2e5aaa1c257eb21d9d10c805bcb4) — `6cc1dfe9d56d2e5aaa1c257eb21d9d10c805bcb4`
499. [release: publish verified MEYS V9.0 build 133](https://github.com/mmm13921/fleur-overclock/commit/1c804cc5351d97082bcbd840d8bb8697b96faa48) — `1c804cc5351d97082bcbd840d8bb8697b96faa48`
500. [release: update MEYS V9.0 changelog for build 133](https://github.com/mmm13921/fleur-overclock/commit/8a2718cffd66c300cc85bff88f7e092297f1f880) — `8a2718cffd66c300cc85bff88f7e092297f1f880`
501. [Add MEYS EEVDF backport patch for Fleux 16](https://github.com/mmm13921/fleur-overclock/commit/401654b2b4cf5a95d5ba78e103d76a7720319733) — `401654b2b4cf5a95d5ba78e103d76a7720319733`
502. [ci: publish existing MEYS V9.1 Stage 7 build](https://github.com/mmm13921/fleur-overclock/commit/189a8c5c403f85d97e30e9f4516535a57570e9b8) — `189a8c5c403f85d97e30e9f4516535a57570e9b8`
503. [ci: enable isolated MEYS V9.2 CPU experiment workflow](https://github.com/mmm13921/fleur-overclock/commit/098d6292df3b99c728f4f1f96968d9601f1401dd) — `098d6292df3b99c728f4f1f96968d9601f1401dd`
504. [ci: enable MEYS V9.2 ARM64 backport test builds](https://github.com/mmm13921/fleur-overclock/commit/d0124be5811e0814b9b61ef9063da20582128f89) — `d0124be5811e0814b9b61ef9063da20582128f89`
505. [ci: enable V9.2 CPU software test workflow](https://github.com/mmm13921/fleur-overclock/commit/985fe7645427ebbb987848c09077a9c6f6489846) — `985fe7645427ebbb987848c09077a9c6f6489846`
506. [ci: enable clean V9.2 CPU software test workflow](https://github.com/mmm13921/fleur-overclock/commit/d5f6a37f753dfd14482ee0e6319f8269022a9378) — `d5f6a37f753dfd14482ee0e6319f8269022a9378`
507. [ci: enable clean V9.2 CPU software test workflow](https://github.com/mmm13921/fleur-overclock/commit/ec84f35a23092cc94b23835a1da05fe8f564224d) — `ec84f35a23092cc94b23835a1da05fe8f564224d`
508. [docs: add ali changes directory](https://github.com/mmm13921/fleur-overclock/commit/fe01f24875e3fd79e5481ed8c6ecf24da9b8314e) — `fe01f24875e3fd79e5481ed8c6ecf24da9b8314e`
509. [docs: add complete post-Build 6 kernel change inventory](https://github.com/mmm13921/fleur-overclock/commit/9002ca2933449b7c46f6e02e6fdf0a6ab9bab1b1) — `9002ca2933449b7c46f6e02e6fdf0a6ab9bab1b1`

## Separate live branches and experiments

The following branches existed at the time of this audit. Their tips are not interchangeable; an experiment on a side branch is not automatically part of the main release.

- `main`: repository integration/default branch; latest observed head `9002ca2933449b7c46f6e02e6fdf0a6ab9bab1b1`.
- `MEYS-6.18`: separate Linux 6.18 source line; do not treat upstream/source-line divergence as a list of MEYS 4.19 kernel edits.
- `MEYS-V9.0`: V9.0 release line.
- `MEYS-V9.1`: V9.1 line, including staged EEVDF work.
- `MEYS-V9.2`: V9.2 line.
- `test/meys-v9.2-arm64-backports`: isolated ARM64 errata experiment; not boot-verified and not to be silently merged.
- `test/meys-v9.2-cpu-effective`: CPU-effective test line; includes the DC ZVA fallback change.
- `test/meys-v9.2-cpu-software`: isolated CPU software/configuration experiment.

Branch links:
- [main](https://github.com/mmm13921/fleur-overclock/tree/main)
- [MEYS-6.18](https://github.com/mmm13921/fleur-overclock/tree/MEYS-6.18)
- [MEYS-V9.0](https://github.com/mmm13921/fleur-overclock/tree/MEYS-V9.0)
- [MEYS-V9.1](https://github.com/mmm13921/fleur-overclock/tree/MEYS-V9.1)
- [MEYS-V9.2](https://github.com/mmm13921/fleur-overclock/tree/MEYS-V9.2)
- [test/meys-v9.2-arm64-backports](https://github.com/mmm13921/fleur-overclock/tree/test%2Fmeys-v9.2-arm64-backports)
- [test/meys-v9.2-cpu-effective](https://github.com/mmm13921/fleur-overclock/tree/test%2Fmeys-v9.2-cpu-effective)
- [test/meys-v9.2-cpu-software](https://github.com/mmm13921/fleur-overclock/tree/test%2Fmeys-v9.2-cpu-software)

## Reading the record correctly

- A commit in this ledger proves that a repository change was committed to main; it does not by itself prove a kernel build succeeded or booted.
- Experimental branches and archived artifacts are separate from the stable release state.
- Reverts are listed as changes too; the final source state is determined by the latest tree, not by reading only the original feature commit.
- To inspect the exact code delta, open the linked commit and inspect its changed files/patch.
- GitHub compare views can be used to compare any two exact commits or refs. See https://docs.github.com/en/pull-requests/how-tos/commit-changes/comparing-commits.

## Audit limits

The main-branch history index was retrieved from all 15 paginated commit-history pages and contains 509 unique commits from the first build commit onward. This is a complete commit-title/SHA index for that observed main history. It is not a line-by-line transcription of every patch. The GitHub compare API limits the changed-file list for very large comparisons, and the repository has multiple divergent branches; therefore this document does not falsely claim that a single first-build-to-main diff captures every file on every branch. The separate branch names and their experiment boundaries are explicitly preserved above.