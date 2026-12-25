# MEYS V9.2 ARM64 errata backport

This test branch adds Linux ARM64 runtime erratum matching for:

- Cortex-A55 erratum 2441007: all Cortex-A55 MIDR revisions are matched.
- Cortex-A76 erratum 1286807: MIDR revisions r0p0 through r3p0 are matched.
- Cortex-A76 erratum 4193800 (CVE-2025-10263): all Cortex-A76 MIDR revisions are matched.

The kernel only selects the workaround when a matching CPU is detected. The generic
repeat-TLBI capability is shared with the existing Falkor 1009 workaround, and the
existing Linux 4.19 alternatives sequence is reused.

Important limitation: this is the conservative legacy workaround. On a matching
CPU it repeats each affected TLBI operation, which can add TLB-maintenance overhead.
The newer upstream optimization batches the synchronization and performs one
additional broadcast TLBI at the synchronization point; that design needs a
separate compatibility backport to this 4.19 tree and is not claimed here.

This does not add ARMv9 ISA instructions or change the advertised architecture.
It is an ARM64 kernel software workaround for older Cortex cores.

Validation required:
- build the fleur_defconfig with all three erratum options enabled;
- inspect the generated .config;
- boot-test on device;
- check dmesg for the runtime erratum capability messages;
- benchmark TLB-heavy workloads and game frame pacing against the boot-confirmed V9.2 baseline.

The fleur_defconfig explicitly enables all three options.

MIDR matching note: Cortex-A55 erratum 2441007 is restricted to r0p0 through r2p0, matching Arm's published affected-revision list. Cortex-A76 erratum 1286807 is restricted to r0p0 through r3p0; erratum 4193800 is matched on Cortex-A76 as specified by the upstream CVE-2025-10263 mitigation.
