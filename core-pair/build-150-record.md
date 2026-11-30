# Core Pair — Build 150 detailed record

## Provenance
- Build: MEYS V7 LITTLE PAIR, Actions run #150
- Run URL: https://github.com/mmm13921/fleur-overclock/actions/runs/46358853561
- Branch: `little-pair-load`
- Source commit: `a1848b6846bb50beff3fa692be9a68bbf52d0514`
- Artifact name: `MEYS-V7-LITTLE-PAIR`
- Artifact ID: `15348934080`
- Artifact SHA-256: `47e608c1901f4547cdd85dccd8b00a92b1a92e027d71f33fb906e7761ab23288`
- Result: CI compile and AnyKernel3 packaging succeeded; ZIP integrity was checked.
- Device status: **not yet confirmed by user**. Do not mark this build as booted or stable until explicit confirmation.

## Change objective
Replace the earlier fixed 3+3 LITTLE progression and independent BIG/LITTLE controls with a single shared mode and threshold, while removing fixed CPU-number order from LITTLE selection.

## Shared runtime interface
- `/proc/sys/kernel/sched_single_mode`: 0 disables both BIG and LITTLE gates; 1 enables both. Default 0.
- `/proc/sys/kernel/sched_single_threshold`: integer 0..100 percent, shared by both clusters. Default 100.
- Disabling the shared mode resets both BIG and LITTLE stage state.

Example:
```sh
echo 99 > /proc/sys/kernel/sched_single_threshold
echo 1 > /proc/sys/kernel/sched_single_mode
```

## LITTLE progression
- The six LITTLE CPUs (0–5) remain hardware-online.
- Initial eligible set: any two active LITTLE CPUs, dynamically selected by lowest current PELT utilization; no hardcoded CPU0/CPU1 pair.
- Each currently admitted LITTLE CPU is evaluated individually against the shared PELT threshold relative to its capacity.
- Only when every admitted LITTLE CPU reaches threshold is exactly one additional active LITTLE CPU admitted.
- The next CPU is selected from the remaining active LITTLE CPUs by lowest current PELT utilization, not by CPU index.
- Newly admitted CPUs remain eligible until the shared mode is disabled.
- The process continues one CPU at a time until all six LITTLE CPUs are admitted.
- No LITTLE frequency condition and no CPU hotplug are introduced.

## BIG progression retained
- CPU6 remains the first BIG core.
- CPU7 is held out of ordinary CFS/HMP destinations until CPU6 reaches the shared PELT threshold and its frequency is at least 2050 MHz.
- CPU7 admission is sticky until the shared mode is disabled.
- A zero threshold does not bypass the 2050 MHz requirement. The live frequency is now read through `cpufreq_quick_get(6)` at the gate decision.

## Migration and policy scope
- The implementation is intended to gate ordinary CFS/HMP destinations, not physically offline CPUs.
- No global migration ban is intended; cross-cluster migration must remain possible through eligible destinations.
- Task affinity remains authoritative.
- IRQs, RT/deadline tasks, per-CPU kernel threads and some vendor-specific work are outside the ordinary CFS/HMP gate. This is not hard CPU isolation.

## Build 150 status and evidence boundary
CI compile/package success proves that the image and AnyKernel3 package were produced. It does not prove that the phone boots or that the staged policy behaves correctly under load. The user has reported the build as successful, but no explicit Build 150 device boot confirmation is recorded here.

## Required device validation
1. Boot the Build 150 AnyKernel3 package.
2. Check the two shared sysctls and their 0/1 and 0..100 ranges.
3. Enable the policy and verify the initial pair can be any active LITTLE CPUs, not a fixed pair.
4. Verify one-at-a-time progression only after every currently admitted LITTLE CPU individually reaches threshold.
5. Verify the selected next CPU is not determined by fixed CPU index.
6. Verify admission remains sticky until disabling the shared mode.
7. Verify BIG CPU7 release requires both CPU6 load threshold and 2050 MHz.
8. Verify cross-cluster migration in both directions.
9. Disable and re-enable the mode; confirm both cluster gates reset and restart correctly.

## Follow-up documentation correction
The original Build 150 generated manifest text still described the obsolete fixed CPU0–2 first stage and reported the mode default as 1. This was a metadata-only defect; the patcher defines the shared mode default as 0 and the new runtime policy is progressive/unordered. It is corrected in commit `21740f3a6d85cc29dcba8d237c85aeff9b93defb` in `scripts/build_kernel.sh`. A follow-up build is required to produce an artifact whose embedded manifest matches the implementation.
