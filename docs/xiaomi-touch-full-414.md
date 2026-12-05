# Complete Fleur Xiaomi Touch port — official 4.14 reference

This test branch audits the touch stack against Xiaomi's official `MiCode/Xiaomi_Kernel_OpenSource` branch `fleur-s-oss`, pinned at `32022887f842ec64e317fc22745fedf35e982837` (Redmi Note 11S / MT6781, Android S).

## Port scope

- The active controller path is `drivers/input/touchscreen/mediatek/ft3418_i2c`. Xiaomi's official Mediatek Makefile selects this path through `CONFIG_TOUCHSCREEN_FTS`. The separate top-level `drivers/input/touchscreen/FT3518` directory is not selected by that Makefile, so it is not copied as a second competing controller.
- FocalTech core integration: Xiaomi Touch mode table, callback registration, controller mode operations, and probe/remove cleanup.
- Xiaomi Touch framework: misc-device ioctl interface, sysfs palm sensor, Kconfig and Makefile registration, and the MT6781 device-tree node.
- Existing Fleur 4.14-derived LCT modules are retained and verified: touch information, self-test, touch work enable/disable, gesture, grip-area and palm interfaces. They are already present in Fleux V12 and selected by `CONFIG_TOUCHSCREEN_COMMON`; copying duplicate versions would be unnecessary.
- Existing FocalTech I2C, IRQ/report, gesture, ESD, point-report and flash subcomponents remain in the Fleux V12 controller tree. Their 4.19 adaptations are preserved rather than blindly replacing the whole driver with 4.14 code.

## Validation

The CI audit checks the active driver objects, all six LCT modules, Xiaomi framework registration, 15-mode interface, FocalTech callback bridge, required Fleur defconfig symbols, and the actual FT touch and Xiaomi platform nodes in the MT6781 DTS.

A passing build proves compile/link and static integration only. Touch controller probe, sysfs/ioctl behavior, multi-touch stability, game-mode register effects and measured input latency still require testing on the physical fleur device. No latency improvement is claimed without that test.

Official reference: https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/fleur-s-oss
