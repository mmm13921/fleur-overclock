# MEYS V9.2 ARM64 errata mitigations

The following Linux ARM64 runtime erratum mitigations are integrated into
`MEYS-V9.2`:

- Cortex-A55 erratum 2441007: MIDR revisions r0p0 through r2p0.
- Cortex-A76 erratum 1286807: MIDR revisions r0p0 through r3p0.
- Cortex-A76 erratum 4193800 (CVE-2025-10263): Cortex-A76 MIDR range.

The kernel selects each workaround only when the corresponding CPU revision
matches. The repeat-TLBI capability reuses the Linux 4.19 alternatives sequence
and is shared with the existing Falkor 1009 workaround.

This is the conservative legacy workaround: on affected CPUs it repeats each
affected TLBI operation and may add TLB-maintenance overhead. It does not add
ARMv9 ISA instructions or change the advertised architecture.

## Validation status

- `fleur_defconfig` enables all three erratum options.
- The MEYS V9.2 build with these mitigations completed successfully in GitHub
  Actions run [51820544878](https://github.com/mmm13921/fleur-overclock/actions/runs/51820544878).
- The resulting AnyKernel3 ZIP was flashed and booted successfully on the
  Redmi Note 11S (`fleur`), as confirmed by the device owner.
- Runtime dmesg capability checks and comparative TLB-heavy/game frame-pacing
  benchmarks are not yet recorded.

The Cortex-A55 2441007 and Cortex-A76 1286807 MIDR ranges above are restricted
to their documented affected revisions. Erratum 4193800 is matched on
Cortex-A76 for the CVE-2025-10263 mitigation.
