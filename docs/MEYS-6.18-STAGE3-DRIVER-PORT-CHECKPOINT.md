# MEYS 6.18 Stage 3 — MT6781 driver port checkpoint

## Completed in this checkpoint

- Added the Xiaomi Fleur board compatible to the MediaTek root binding:
  `xiaomi,fleur` followed by `mediatek,mt6781`.
- Extended the DTB CI workflow to install `dtschema`, run `dt-doc-validate`, generate the processed schema set, compile the board DTB, and run `dt-validate` against that DTB.
- The previous independent DTB compile passed (GitHub Actions run 50607440945). This does not imply schema validation or hardware boot success.

## Driver source comparison

Reference source inspected: `xiaomi-mt6781-fleur-dev/android_kernel_mt6781`, branch `lineage-20.0`.

### Clock / reset

The reference tree has MT6781-specific clock sources:
- `drivers/clk/mediatek/clk-mt6781.c`
- `drivers/clk/mediatek/clk-mt6781-pg.c`
- `drivers/clk/mediatek/clk-mt6781-pg.h`
- `include/dt-bindings/clock/mt6781-clk.h`

Its Makefile also links vendor-era `clk-mtk-v1.o`, `clkdbg.o`, `clkchk.o`, `clk-bringup.o` and related debug/checker code. The main clock file uses raw register access, global MMIO bases and MediaTek-specific legacy helpers. The power-gating file contains MTCMOS control logic. This is not a drop-in upstream CCF driver; the clock IDs, parent topology, register layout, power sequencing and reset relationships must be reconciled before porting.

### Pinctrl / GPIO / EINT

The reference tree has:
- `drivers/pinctrl/mediatek/pinctrl-mt6781.c`
- `drivers/pinctrl/mediatek/pinctrl-mtk-mt6781.h`

The SoC pin controller uses multiple IO configuration bases (GPIO plus nine IOCFG banks) and the MediaTek Paris pinctrl core. The upstream ACK tree has the generic Paris core but no MT6781-specific pin description registered in its current Makefile/Kconfig. Porting requires the full pin/function/drive/IES/SMT tables, bank mapping, EINT routing and compatible/resource descriptions; a placeholder driver would be unsafe.

## Remaining work

1. Run the new schema-aware CI and resolve every reported schema/DTS issue.
2. Reconcile all dynamic reserved-memory allocations and firmware consumers against live FDT/vendor boot evidence.
3. Port the MT6781 clock tree and power-domain logic to current CCF/reset APIs; compile-test each unit.
4. Port the MT6781 pinctrl tables and EINT integration against the current Paris core; compile-test.
5. Continue with regulators/PMIC, interconnect/IOMMU, CPU DVFS/SSPM, SCP/ADSP, modem and board peripherals.
6. Integrate the complete DTB and modules into an Android 17 ACK device build, then perform device boot/runtime validation.

No vendor driver has been copied into the ACK tree in this checkpoint. No kernel image or flashable ZIP is claimed.
