# Runtime CPU capacity margin — MEYS V7

## Implementation
- Exposes Fleux V12's EAS/MTK `capacity_margin` through `/proc/sys/kernel/sched_capacity_margin`.
- Boot default remains stock `1280`; sysctl accepts unsigned values from `0` to `4096`.
- The MTK `fits_capacity()` comparison reads the live variable with `READ_ONCE`.
- **schedutil capacity/frequency mapping does not read this sysctl**; the final build audit explicitly reports `schedutil_capacity_frequency_reads=0`. Capacity placement/migration and frequency selection remain decoupled.
- Writes are intended to take effect immediately; a root boot script can set the desired value after procfs is mounted.
- Fleur-native HMP migration guard remains separate at `HMP_CAPACITY_MARGIN=1280` to preserve down-migration behavior.

## Usage
```sh
cat /proc/sys/kernel/sched_capacity_margin
echo 1024 > /proc/sys/kernel/sched_capacity_margin
cat /proc/sys/kernel/sched_capacity_margin
```

Scale is 1024: 1280 is 25% headroom, 1024 is no extra headroom, and 0 disables the EAS/MTK capacity-headroom comparison for positive capacities. The maximum is bounded at 4096 to keep utilization multiplication within safe arithmetic limits.

## Final experimental build and device status
- Workflow: [GitHub Actions run 46319173094](https://github.com/mmm13921/fleur-overclock/actions/runs/46319173094).
- Branch: `sched-minus-one`.
- Source commit: `463c8c356f47c9becb8cefaaffadae906b078a1f`.
- Kernel: `4.19.325-MEYS-V7`; profile `meys-v12-build62-walt-full-mt6781`.
- Build audit: PASS; kernel compile: PASS; AnyKernel3 packaging: PASS; ZIP integrity: PASS; artifact upload: PASS.
- User confirmed the kernel boots on device on 2026-11-30. This is now the active stable baseline.
- Device-side read/write/readback for multiple margin values remains a separate validation item unless explicitly confirmed.

## Audit semantics
```text
result=PASS
sysctl=/proc/sys/kernel/sched_capacity_margin
backing_variable=capacity_margin
boot_default=1280
range=0..4096
scale=1024
stock_1280=25_percent_headroom
runtime_read=READ_ONCE
schedutil_capacity_frequency_reads=0
hmp_guard=independent;HMP_CAPACITY_MARGIN=1280
semantics=live EAS and MTK fits_capacity margin; HMP native migration guard is intentionally not coupled
```

## Boot persistence
Writes are immediate at runtime; no reboot is required. To apply a value at boot, put the same write command in a root boot script (for example a Kernel Manager boot script or Magisk `service.d` script) after procfs is mounted.

## Patcher failure and correction
The first workflow attempt failed because the new sysctl table entry was inserted before the trailing comma of the existing `sched_cpu_mode` entry. The patcher was corrected to locate and validate the trailing comma, then insert the new entry after it. The corrected patcher and archived copy were synchronized; final run 46319173094 passed. The failure's run ID was not captured in the available record, so none is invented here.
