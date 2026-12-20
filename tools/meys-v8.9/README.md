# MEYS V8.9 source-port tooling

These pinned source-port and audit scripts make the V8.9-to-V9.0 migration reproducible. They are executed against the Fleux V15 source in this branch. Source changes are committed only after patchers, audits, config checks, and an Image.gz-dtb build pass.

Intentionally not imported from older experiments: HMP/Hybrid/VSMT scheduler paths, WALT scheduler/governor, the CCI 1850 MHz overclock, unlimited Ondemand sampling, PGO/AutoFDO/Propeller profiles without profile data, and NEON auto-vectorization. Fleux EAS and schedutil remain the defaults.
