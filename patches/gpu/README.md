# GPU governor archive

The active patcher is `scripts/apply_gpu_governors.py`; this folder keeps a synchronized snapshot. It extends MediaTek GED at the OPP-index commit boundary and exposes `/sys/kernel/gpu`. The original `ged` policy remains the default. Keep the archived patcher synchronized with the active script. CI does not prove device stability.
