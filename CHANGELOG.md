# MEYS V9.0 — Development changelog

Device target: Redmi Note 11S 4G (`fleur`), MediaTek MT6781 / Helio G96.  
Kernel base: Linux 4.19.325.

## V9.0 — source integration in progress

- Imported the Fleux V15 source tree as the starting point for the MEYS device kernel.
- Set the kernel build name to `MEYS V9.0` and local version to `-MEYS-V9.0`.
- Integrated the V8.9 scheduler and configuration work for review against the V15 source.
- Added EEVDF first-layer integration and removed unsupported per-task custom-slice assumptions from the patcher.
- Added real `sched_base_slice` range handling (0–4,000,000,000 ns) and live EEVDF reads.
- Adapted the capacity-margin patch/audit for the V15 scheduler consumer layout.
- Configured EAS as the intended scheduler path and disabled HMP, HMP+, VSMT, and WALT options in the device configuration.
- Added Android eBPF compatibility and retained the device's MT6781 configuration.

### Validation status

- Static source/configuration audits: passed in the latest workflow run.
- Kernel compilation: failed in `kernel/power/energy_model.o` because MTK unified-power constants were not visible through the current include/configuration path. This is an unresolved build issue.
- Boot/runtime validation: not yet performed.

### Deferred until verified

GPU 1,000 MHz operation, CPU 2,055 MHz policy behavior, and compiler/code-generation optimizations must be checked against the actual MT6781 source, generated configuration, OPP tables, and final compiler commands before they are described as active or considered complete.

### Upstream provenance

The imported starting tree is Fleux V15. Original upstream copyright notices and licensing information are retained; this changelog describes only the MEYS integration work.
