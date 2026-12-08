# MEYS V8.1 — AutoFDO / PGO collection

## Scope

This is the **profile-collection** stage of sample-based PGO (AutoFDO). It keeps the previously boot-tested ThinLTO and SUGOV_EXT configuration and adds Clang profiling debug metadata to kernel C objects. The build intentionally supplies no profile, so it is not yet a PGO-optimized kernel.

The unstripped `vmlinux` from this exact build is preserved in the Actions artifact. Keep it paired with the trace collected from this kernel; do not rebuild or switch kernels before the profile is generated.

## Device-side capability check

After flashing and booting the collector kernel, check whether this device exposes CoreSight ETM:

```sh
simpleperf list | grep -i -E 'cs-etm|coresight'
ls -d /sys/bus/coresight/devices/coresight-etm* 2>/dev/null
cat /sys/bus/coresight/devices/coresight-etm0/mgmt/trcauthstatus 2>/dev/null
```

If `cs-etm` is listed and the ETM device is authorized, collect kernel samples while running a representative workload (for this project, COD Mobile gameplay):

```sh
simpleperf record -e cs-etm:k -a --duration 180 -o /data/local/tmp/meys-pgo-etm.data
```

Keep the produced data file. It must be converted on a host using the matching unstripped `vmlinux` from this collector build and the Android simpleperf/AutoFDO tools; the resulting LLVM sample profile will be consumed by a separate profile-use build.

## Important hardware limitation

ARM64 AutoFDO normally relies on SPE or ETM trace. ETM is not guaranteed on retail devices: the CoreSight driver and a complete device-tree trace path are required, and the bootloader may disable non-invasive debug. If `cs-etm` is absent or recording fails, do not substitute a generic CPU-cycle trace and call it a valid AutoFDO profile. Report the outputs of the checks above first.

## What this build validates

- `CONFIG_AUTOFDO_CLANG=y` and Clang 23.1.7 accept the profiling debug flags.
- The kernel retains ThinLTO and SUGOV_EXT.
- The GPU PLL object is excluded from AutoFDO object flags to protect the verified DDS/posdiv implementation.
- `vmlinux` is retained with DWARF line information for offline profile generation.

Performance gains are not established until a valid profile is generated, consumed in a second build, and the resulting kernel is tested on-device against the same workload.
