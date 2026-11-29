# MEYS GPU governor layer

Target: Fleux V12 / MT6781 / Mali-G57 MC2. The patch extends the existing MediaTek GED DVFS policy; it does not create a second clock or voltage controller.

Sysfs root: `/sys/kernel/gpu/`

Governors:
- `ged`: original MediaTek GED policy; default.
- `meys`: load-based hysteresis with configurable thresholds and OPP step sizes.
- `performance`: highest OPP allowed by configured bounds and the existing MediaTek thermal/OPP path.
- `powersave`: lowest OPP allowed by configured bounds.
- `userspace`: holds the selected `force_freq` OPP; if unset, holds current OPP.
- `ondemand`: jumps to highest OPP above up threshold and steps down below down threshold.
- `conservative`: gradual up/down OPP changes.
- `interactive`: faster upward response and gradual downward response.

Files:
- `governor`
- `available_governors`
- `min_freq`, `max_freq`, `force_freq`
- `current_freq`, `gpu_load`
- `up_threshold`, `down_threshold`, `up_step`, `down_step`

Frequency values use the native units returned by `mt_gpufreq`; do not assume MHz or kHz. Read `current_freq` first and use the same units. OPP index direction and mapping are handled internally.

Safety: GED's original commit function remains in charge of OPP commits and thermal limits. No direct clock/voltage register writes are added. The new governors are experimental; keep `ged` selected until device validation. The default remains `ged`.
