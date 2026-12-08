# IPSCCP

## Purpose

IPSCCP (Interprocedural Sparse Conditional Constant Propagation) performs interprocedural constant analysis. It can simplify branches and computations whose outcomes can be determined from constant values.

## MEYS Status

- IPSCCP is included in LLVM's optimization pipeline at `-O3`.
- The project verifies its presence through an audit; the pass is not manually added to the pipeline a second time.

## Validation

The project audit should report whether IPSCCP is present in the actual pipeline of the selected toolchain. Using `-O3` alone is not sufficient evidence of the ordering or execution of a particular pass, so the audit is maintained separately.

## Limitations

The result depends on how much of the data flow can be analyzed. Enabling the pass does not guarantee a measurable improvement for every workload.
