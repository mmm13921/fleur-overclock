# Compiler Optimization Documentation

This directory documents LLVM/Clang features used or tested in the MEYS project. Each feature has its own directory, and its status must be based on actual build evidence.

## Feature Status

| Feature | Recorded Status | Notes |
|---|---|---|
| ThinLTO | Enabled in the V8.2 baseline | Lightweight inter-module link-time optimization |
| Machine Outliner | Enabled and build-validated in the previous baseline | Shares repeated machine-instruction sequences |
| IPSCCP | Included in the LLVM -O3 pipeline | Not added again as a duplicate standalone pass |
| GlobalISel | Independent successful build experiment | AArch64 tests and an experimental build succeeded; runtime performance and boot status must be validated separately |

Features such as Polly, MLGO, Propeller, and BOLT must not be considered active project features until they have actually been implemented and validated.

Each document must distinguish the LLVM version, compiler flags, test scope, build result, and limitations. A successful compilation alone does not prove improved performance or runtime stability.
