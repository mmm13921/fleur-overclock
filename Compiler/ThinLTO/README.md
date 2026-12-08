# ThinLTO

## Purpose

ThinLTO is LLVM's lower-overhead form of link-time optimization. During linking, module summaries are used for inter-module analysis and selected optimizations. Unlike Full LTO, it does not require all IR modules to be merged into one large unit.

## MEYS Status

- ThinLTO was enabled in the MEYS V8.2 baseline.
- The GlobalISel experiment also retained the ThinLTO configuration.
- The presence of the setting in a build does not guarantee higher FPS or lower power consumption.

## Validation

- The final kernel configuration and build manifest must be checked in the artifact from that build.
- Every new build must use an audit to confirm that the LTO options are preserved.

## Limitations

ThinLTO consumes link-time resources and memory. Its performance impact depends on the toolchain, module count, and workload.
