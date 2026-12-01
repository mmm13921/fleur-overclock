> **وضعیت پروژه 2026-12-02:** نامزد جاری MEYS V7.3 روی شاخه `fs-4.14-port`، run [46765745472](https://github.com/mmm13921/fleur-overclock/actions/runs/46765745472)، commit `f6e4a834` است؛ آخرین بررسی در مرحله کامپایل بود و هنوز artifact یا تأیید بوت ثبت نشده. این README فهرست حوزه‌ای/تاریخی است و به‌تنهایی فعال بودن تمام فایل‌های پوشه را اثبات نمی‌کند. مرجع جامع: [knowledge/current-state.md](../knowledge/current-state.md).

---

# Branch dump

Archive created: 2026-11-30
Repository: https://github.com/mmm13921/fleur-overclock

This is a metadata inventory of branch tips inspected before cleanup. Each SHA identifies the exact tip commit; the commit link preserves a direct reference to the source commit. Branches are not deleted by this archive operation.

## Protected working references

| Branch | Tip SHA |
|---|---|
| main | 9f532b9116467d921fdf8ef359569e65ceeb3e52 |
| E6.18 | 44f51b17092df24ab7f2a8314a0ea3a1575db563 |
| GOV-CPU | df976ddcea0df863f5542f1b00dc4d618b4e95bf |

## Archived branch tip inventory

| Branch | Last commit (UTC) | Tip SHA | Commit subject |
|---|---|---|---|
| CAPACITY-FREQ-BUILD48 | 2026-11-26 22:27:57 | c3bceefb68df55ad7334112e1434a493ccdf9f14 | Trigger CAPACITY-FREQ-BUILD48 with verified V12 patcher |
| CAPACITY-FREQ-CONSERVATIVE-BUILD51 | 2026-11-26 22:46:36 | 4194f523946f76cbec3a7739b4e6f942ec5a4bba | Trigger validated combined kernel build |
| CAPACITY-FREQ-CONSERVATIVE-UNLIMITED-SAMPLING-BUILD52 | 2026-11-26 23:00:37 | 021089f0652cdad3ea25c28ffb6cb50fdc0a64d9 | Retire incomplete Build52 and cancel its in-flight workflow |
| CAPACITY-FREQ-CONSERVATIVE-UNLIMITED-SAMPLING-BUILD53 | 2026-11-26 23:02:27 | 8f80100b0aacc459ad3026300f97561a018722ba | Correct DBS audit object filename to Kbuild .o target |
| CAPACITY-FREQ-CONSERVATIVE-UNLIMITED-SAMPLING-BUILD54 | 2026-11-27 09:16:47 | 5a60888420ed6c3ad2f397663c5aab52ce63f6fe | Start Build54 from stable Build53 without SUGOV_EXT |
| CAPACITY-MARGIN-TEST-BUILD62 | 2026-11-27 21:53:09 | e56463d7a88f180eb97a5ca04fb96b43c481d843 | Retire one-off capacity-margin-zero workflow in favor of permanent patch stack |
| CONSERVATIVE-BUILD50 | 2026-11-26 21:55:45 | 41bd9ce30d7201208c93110047e95c5583f6d501 | CONSERVATIVE-BUILD50: trigger validated governor build |
| E6.18-old-base | 2026-11-29 17:45:37 | 8ed20fb6e99f7a739f927dd6f34a427d1bca14f5 | Run strict EEVDF build gate on E6.18 branch |
| GOV | 2026-11-28 14:13:01 | 4c7450c265ad7085b2386a884f3e51768cdb1a99 | Fix MEYS V6 AnyKernel packaging paths |
| GPU | 2026-11-29 12:12:59 | 62e0252248cbe2a2528bffa331909a303053c458 | Allow Meys V7 build label |
| HMP-BUILD49 | 2026-11-26 21:41:02 | fa222cb1a1c423fa2376fddd392a75272e7ba26c | HMP-BUILD49: pin release and artifact labels to build 49 |
| LIMIT-54 | 2026-11-27 09:21:08 | a2b9fd5c9909037c868ee9011876a229819210c2 | Accept short LIMIT build labels |
| LIMIT-55 | 2026-11-27 09:52:52 | 76684cb73de4c7cacadfad50b18352255506dfeb | Fix SYSCTL-UNLIMIT table scope mapping |
| LIMIT-56 | 2026-11-27 11:35:12 | 9d119e63020b7a5923e2ddee1a87a5902e4fbb33 | Document targeted scheduler and VM tunable limits |
| LIMIT-57 | 2026-11-27 16:23:02 | 14149a70c64adb46af729877457bb17ef09099a6 | Fix LIMIT-58 workflow trigger and margin audit |
| LIMIT-58 | 2026-11-27 12:23:59 | 09f66f7e1b13bb5055a8239561c55b6ed8dad4ae | Drop obsolete scheduler maximum declarations |
| LIMIT-59 | 2026-11-27 16:54:29 | 23bafde89f07c253578f6d195e45d6ee7732cee3 | Fix cpuset controls and isolate schedutil capacity mapping |
| LIMIT-60 | 2026-11-27 17:04:44 | 76eb8b0da61d5d771c9ba6339b1d9fafc8bbf700 | Validate all LIMIT-60 cgroup shell scripts |
| LIMIT-61 | 2026-11-27 17:22:31 | fc442e306523e1c6827b86db6b71782263f882c6 | Use dedicated LIMIT-61 workflow concurrency group |
| LIMIT-62 | 2026-11-27 17:50:03 | 40f776403ff241c895b326bbdd9289b22aae65cf | Fix stock capacity margin restore for build 62 |
| MDM | 2026-11-29 09:36:29 | c198b3befd37c74b97c1c1b22754c8fe0a11bbbd | MDM: remove redundant preflight step; rely on runtime build audits |
| RAM-OC-63 | 2026-11-27 19:22:25 | b2e5e0242321b4a7349a44500c054dc3069807c9 | Expand RAM OC audit with device specs and DRAM speed-bin evidence |
| SUGOV-EXT-BUILD54 | 2026-11-27 09:14:19 | 053f73bd1b45c6b3c3def3637686a41364de8660 | Queue unbounded proc VM and kernel tunables patch |
| android13-cgroup-v2-preflight | 2026-11-14 05:53:22 | 4f0ae2114da6e776f068cd704300711a2b54deab | Fix Android root invocation in cgroup preflight script |
| cpu-assembly-test | 2026-11-27 20:58:24 | 034aebfdcf3c880e1a0a98bc6afa0ee66ba404db | Add optional root hardware diagnostics |
| hmp-build48 | 2026-11-26 21:41:15 | ffbf22c24a21b16be188adf5d723f2cf7b193a0e | Cancel superseded HMP build 48 without starting another kernel build |
| hmp-filesystem-integration | 2026-11-21 14:54:07 | 8e3034696661466392493b87117da6fe2e2490e7 | Publish boot-tested kernel as HMP v2 |
| mdm | 2026-11-29 18:54:21 | a85e97680870642a0a855c4f73b6477ba1051cb0 | Fix MDM suspend audit regex and function boundary |
| meys-63 | 2026-11-27 19:45:42 | afaa38a6a7bb69e0f0688c2f2241aa1d27cb493e | Fix optional capacity margin audit in MEYS-63 manifest |
| meys-build30-modem-eevdf-no-filesystem | 2026-11-22 16:11:17 | 824f637c83f71156f3b65021ec4ed3d3bc51ed01 | Build30: trigger clean modem and EEVDF build without filesystem changes |
| meys-build38-boot-patches | 2026-11-22 18:25:14 | 33023c4ba07f3655c40456d6b7ccea6426ec7fe3 | build: include Fleux credit in every release |
| meys-build50-fleux12-check | 2026-11-23 20:33:20 | aca4918d3e55a389cb1127af3d52e5950bf95f0c | Log DPMAIF resume failures for modem signal-drop diagnosis |
| meys-eevdf-618-full | 2026-11-22 19:31:43 | 6d73db2160b572f936dff38394302a4667900e82 | sched: complete fair custom slice ABI |
| meys-eevdf-618-porting | 2026-11-22 22:02:28 | 2192589ed0345eae459402d19e2b7ac7b827f7bc | fix: align EEVDF audit with 4.19 migration guard |
| meys-eevdf-618 | 2026-11-22 16:39:29 | d556d9676c5343ce0567a8860892789f2e6899dc | Cancel stale baseline builds and trigger only the complete EEVDF modem build |
| meys-eevdf-bootsafe-diag | 2026-11-22 22:36:07 | 7fbc8d3b18f05df80530c9b3303551a24ef896b5 | ci: trigger full EEVDF compatibility build |
| meys-projectid-30-eevdf-modem | 2026-11-22 18:25:26 | ea1d0d22f5f0caf5e39294b7ff6a6e858a67724b | build: include Fleux credit in every release |
| meys-v2-capacity-margin-0 | 2026-11-26 14:25:19 | dbf2d60cdeb1780a839136267961328642bac1bb | Package debug archive with experimental kernel builds |
| meys-v2-signal-fix | 2026-11-25 19:13:59 | e814f7064a4fe3518dd26e18cfe165e503e17b1a | Fix stale MediaProvider checksum and stability artifact names |
| meys-v7-eas | 2026-11-29 16:43:59 | 0867a5254b9735cfa23aa7212a6aca36a1dc06fa | Document EAS mode 1 as the Meys V7 boot default |
| meys-v12-build62-walt-full | 2026-11-28 11:34:07 | 98464af477eb8c814e6756a2674cd1c07ed0f16e | Document EEVDF legacy timing cleanup |
| meys-v12-hmp-hybrid-full-port | 2026-11-26 21:12:45 | d64fbd05e9b45b29d5a27df2d11a118985d82e8a | HMP: queue build 47 with native default capacity margin |
| meys-v12-hmp-walt-governors | 2026-11-26 20:31:44 | 2ba4a45c802584876819daa88e98bba178b3cfff | Drop unused WALT CPUFreq declaration |
| meys-v12-modem-resume-guard | 2026-11-26 14:00:33 | 39b2c2759acb121822cd1d944d87fc43b7ae0e3e | Remove one-time Meys V2 release helper workflow |
| meys-v12-sdcardfs-android-data-fix | 2026-11-25 18:26:13 | e3841e781d833e20f8e06c0431a69351aec960b4 | Add Fleux V12 Android data sdcardfs build workflow |
| meys-v12-sdcardfs-enabled-test | 2026-11-25 21:49:47 | 8dd4db29848074b68b6caa06852a5be32c87a853 | Verify sdcardfs source is present for enabled test |
| meys-v12-stability-no-sdcardfs | 2026-11-25 19:13:59 | e814f7064a4fe3518dd26e18cfe165e503e17b1a | Fix stale MediaProvider checksum and stability artifact names |
| meys-v12-stock-mount-no-sdcardfs | 2026-11-26 09:13:39 | c04e2f883f3e89310bf6d0dc6034ca753f4e68aa | ci: retrigger stock mount no-sdcardfs build |
| meys-v12-walt-full-port | 2026-11-26 19:03:53 | 7a557281298856bd715342542acd39148dc3813e | Fix WALT fork-demand anchor newline escaping |
| meys-v116-eevdf-cleanup | 2026-11-28 11:58:05 | e493c36acbe1aad8b4eae9fb915909cc539db6ab | Remove release publisher blocked by GitHub App release permissions |
| meys-v123-walt-default | 2026-11-28 12:22:10 | 7ce2ed4e6200be8715d9f9a66e7f395e0ed36ba4 | Fix dynamic WALT-default package and release names |
| meys-vx-build30-storagefix-eevdf618-modem | 2026-11-22 15:57:49 | 51cae2cba733144d72b955092d1749585f59972f | Run Build30 storage fix with modem and EEVDF patches |
| meys-vx-v15-modem414-eevdf618 | 2026-11-22 07:34:42 | b8a7c9aa045f4d142c9401a9df89216b1b1d4464 | Run V15 build with guarded modem PM compatibility audit |
| meys-vx-v17-build30-eevdf618-modemaudit | 2026-11-22 15:36:31 | a16c613c66160c3ee9f46fc0d4466e647b46a811 | Rename storage profile to native filesystem baseline |
| meys-vx-v18-build30-eevdf-fs419191-test | 2026-11-23 21:52:11 | ce33f886e64c2a2a7c17cc5cb28c7b2809f9f13d | Add isolated V18 filesystem candidate build workflow |
| modem-fix | 2026-11-29 09:36:29 | 08ceff771b2e7bedf194f379777ab4cd3d4acf2e | tip from branch inventory |
| modem-fix-v2 | 2026-11-29 09:36:29 | adf2f4e4ab7ac64ef668c0f831412c7b2018e348 | tip from branch inventory |
| ram-overclock | 2026-11-27 17:50:03 | 40f776403ff241c895b326bbdd9289b22aae65cf | same tip as LIMIT-62 |


## Current baseline reference — 2026-11-30

The table above is a historical branch-tip inventory captured before cleanup; it is not the active baseline pointer and does not contain complete patch histories. No branch deletion is implied by this archive.

The user-confirmed active kernel baseline is now:
- Build: MEYS V7
- Workflow: https://github.com/mmm13921/fleur-overclock/actions/runs/46319173094
- Source branch at build time: `sched-minus-one`
- Source commit: `463c8c356f47c9becb8cefaaffadae906b078a1f`
- User device status: boot confirmed
- Main knowledge record: [knowledge/current-state.md](../knowledge/current-state.md)

The protected `main` SHA in the historical inventory above is the snapshot captured at archive time, not a live pointer. For the current state, use the repository's live `main` branch and the active baseline listed above.
