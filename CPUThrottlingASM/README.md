# CPU Throttling Test ASM (ARM64)

Android ARM64 app project. The sustained integer benchmark loop is hand-written AArch64 assembly; Java provides the Android UI and a small C JNI bridge handles timing and native calls.

## Build
Pushes to branch `cpu-throttling-asm` run GitHub Actions. The workflow builds a debug APK for `arm64-v8a` and uploads it as an artifact named `CPUThrottlingASM-arm64-debug`.

The APK is a debug-signed installable build. Download it from the successful Actions run under **Artifacts**.

## Notes
- This is a first implementation based on the visible sections of the supplied CPU Throttling Test app, not a verified pixel-perfect reproduction.
- Thermal sensor values are read-only from `/sys/class/thermal`; Android SELinux may block access.
- The benchmark uses synthetic workloads. The Java, C and Assembly workloads are not identical and must not be interpreted as a pure language speed comparison.
