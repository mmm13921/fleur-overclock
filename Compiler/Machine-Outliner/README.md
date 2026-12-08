# AArch64 Machine Outliner

## Purpose

Machine Outliner identifies repeated machine-instruction sequences and can extract them into a shared outlined function to reduce code size.

## MEYS Status

- It was present in the compiler pipeline of the V8.2 experimental baseline, which built successfully.
- Its preservation in later builds must be checked with the Machine Outliner audit.

## Validation

The project audit must record whether the AArch64 feature is enabled and whether its test passed. A reduction in code size alone does not prove a speed improvement; calling an outlined function can introduce additional runtime overhead.

## Limitations

The final benefit depends on code repetition patterns and backend decisions. No latency or FPS improvement should be claimed without measurements on the device.
