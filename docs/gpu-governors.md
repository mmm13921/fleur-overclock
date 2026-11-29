# MEYS GPU governor layer

Target: Fleux V12 / MT6781 / Mali-G57 MC2. The patch extends the existing MediaTek GED DVFS commit path; it does not create a second clock or voltage controller.

Sysfs root: `/sys/kernel/gpu/`

Governors:
- `ged`: original MediaTek GED policy; default and compatibility mode.
- `simple_ondemand`: load-based OPP stepping with separate up/down thresholds.
- `dummy`: leaves GED's selected OPP unchanged; useful for comparison and diagnostics.
- `performance`: requests the highest OPP allowed by configured bounds and native MTK limits.
- `powersave`: requests the lowest OPP allowed by configured bounds.
- `userspace`: requests the OPP nearest `force_freq`; zero holds the current OPP.
- `ondemand`: switches to the highest OPP above the up threshold and the lowest OPP below it.
- `conservative`: gradual OPP stepping in both directions.
- `interactive`: faster upward OPP stepping and gradual downward stepping.

Files:
- `governor`, `available_governors`
- `gpu_governor` (current selected policy), `gpu_available_governor` (one policy per line)
- `min_freq`, `max_freq`, `force_freq`
- `current_freq`, `gpu_load`
- `up_threshold`, `down_threshold`, `up_step`, `down_step`

Frequency values use the native units returned by `mt_gpufreq`; do not assume MHz or kHz. Read `current_freq` first and use the same units. OPP index direction is handled internally (index 0 is the highest-performance OPP).

The selected governor operates on GED's OPP index at the GED commit boundary. The original MediaTek customization, bottom-frequency, and thermal clamps run afterward and remain authoritative. No direct clock/voltage register writes are added.

The compatibility ABI keeps the current selection separate from the newline-delimited choice list. The default is `ged`, never a numeric `-1` sentinel.

The new governors are experimental. Keep `ged` selected until device validation; CI compilation and packaging do not prove runtime stability.
