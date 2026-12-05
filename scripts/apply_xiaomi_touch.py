#!/usr/bin/env python3
from pathlib import Path
import shutil, sys
ROOT = Path(__file__).resolve().parents[1]
SRC = Path(sys.argv[1]).resolve()
AUDIT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
PATCH = ROOT / "patches" / "xiaomi-touch"
SRC_DIR = SRC / "drivers/input/touchscreen/mediatek"
FILES = ("xiaomi_touch.c", "xiaomi_touch.h", "Kconfig", "Makefile")
EXTRA = ("focaltech_xiaomi_callbacks.inc", "focaltech_xiaomi_probe.inc")
def fail(message): raise SystemExit('Xiaomi Touch import failed: ' + message)
def ensure_line(path, line):
    text = path.read_text()
    if line not in text: path.write_text(text.rstrip() + "\n" + line + "\n")
def main():
    if not SRC_DIR.is_dir(): fail('MediaTek touchscreen directory missing')
    kconfig = SRC_DIR / "Kconfig"
    makefile = SRC_DIR / "Makefile"
    if not kconfig.is_file() or not makefile.is_file(): fail('MediaTek Kconfig/Makefile missing')
    for name in FILES + EXTRA:
        if not (PATCH / name).is_file(): fail('missing patch input: ' + name)
    dest = SRC_DIR / "xiaomi"
    dest.mkdir(parents=True, exist_ok=True)
    for name in FILES: shutil.copyfile(PATCH / name, dest / name)
    ensure_line(kconfig, 'source "drivers/input/touchscreen/mediatek/xiaomi/Kconfig"')
    ensure_line(makefile, "obj-$(CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE) += xiaomi/")
    core = SRC_DIR / "ft3418_i2c" / "focaltech_core.c"
    if not core.is_file(): fail('Focaltech core source missing; cannot bind touch modes')
    text = core.read_text()
    include_anchor = '#include "focaltech_core.h"'
    include_block = include_anchor + '\n#ifdef CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE\n#include "../xiaomi/xiaomi_touch.h"\nstatic struct xiaomi_touch_interface xiaomi_touch_interfaces;\nstatic int fts_get_mode_value(int mode, int value_type);\nstatic int fts_get_mode_all(int mode, int *value);\nstatic int fts_reset_mode(int mode);\nstatic int fts_set_cur_value(int mode, int value);\nstatic void fts_init_touchmode_data(void);\n#endif'
    if '../xiaomi/xiaomi_touch.h' not in text:
        if include_anchor not in text: fail('Focaltech header include anchor missing')
        text = text.replace(include_anchor, include_block, 1)
    probe_start = '/* 2020.12.21 longcheer yangming add (xiaomi game mode) start */'
    probe_end = '/* 2020.12.21 longcheer yangming add (xiaomi game mode ) end */'
    if probe_start not in text or probe_end not in text: fail('Focaltech probe insertion markers missing')
    a = text.index(probe_start)
    b = text.index(probe_end, a) + len(probe_end)
    probe = (PATCH / "focaltech_xiaomi_probe.inc").read_text().strip()
    text = text[:a] + probe + text[b:]
    if 'static void fts_init_touchmode_data(void)\n{' not in text:
        pm_anchor = "#if defined(CONFIG_PM) && FTS_PATCH_COMERR_PM\nstatic int fts_pm_suspend(struct device *dev)"
        if pm_anchor not in text: fail('Focaltech callback insertion anchor missing')
        callbacks = (PATCH / "focaltech_xiaomi_callbacks.inc").read_text()
        text = text.replace(pm_anchor, callbacks + "\n" + pm_anchor, 1)
    cleanup_anchor = '    fts_ex_mode_exit(ts_data);'
    cleanup = cleanup_anchor + '\n#ifdef CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE\n    if (ts_data->fts_touch_dev && ts_data->fts_tp_class) {\n        device_destroy(ts_data->fts_tp_class, 0x38);\n        ts_data->fts_touch_dev = NULL;\n    }\n    ts_data->fts_tp_class = NULL;\n#endif'
    if 'device_destroy(ts_data->fts_tp_class, 0x38)' not in text:
        if cleanup_anchor not in text: fail('Focaltech remove cleanup anchor missing')
        text = text.replace(cleanup_anchor, cleanup, 1)
    err_old = 'err_class_create:\n\tclass_destroy(ts_data->fts_tp_class);\n\tts_data->fts_tp_class = NULL;'
    err_new = 'err_class_create:\n#ifdef CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE\n\tif (ts_data->fts_touch_dev && ts_data->fts_tp_class) {\n\t\tdevice_destroy(ts_data->fts_tp_class, 0x38);\n\t\tts_data->fts_touch_dev = NULL;\n\t}\n\tts_data->fts_tp_class = NULL;\n#else\n\tclass_destroy(ts_data->fts_tp_class);\n\tts_data->fts_tp_class = NULL;\n#endif'
    if err_old in text: text = text.replace(err_old, err_new, 1)
    elif err_new not in text: fail('Focaltech error cleanup anchor missing')
    core.write_text(text)
    core_h = SRC_DIR / "ft3418_i2c" / "focaltech_core.h"
    if not core_h.is_file(): fail('Focaltech core header missing')
    htext = core_h.read_text()
    h_anchor = '#include "focaltech_common.h"'
    h_block = h_anchor + '\\n#ifdef CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE\\n#include "../xiaomi/xiaomi_touch.h"\\n#endif'
    if '../xiaomi/xiaomi_touch.h' not in htext:
        if h_anchor not in htext: fail('Focaltech core header include anchor missing')
        htext = htext.replace(h_anchor, h_block, 1)
    field_anchor = '\\tstruct mutex reg_lock;'
    field_block = '#ifdef CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE\\n    u8 palm_sensor_switch;\\n    bool palm_sensor_changed;\\n    bool gamemode_enabled;\\n#endif\\n' + field_anchor
    if 'palm_sensor_switch' not in htext:
        if field_anchor not in htext: fail('Focaltech core state insertion anchor missing')
        htext = htext.replace(field_anchor, field_block, 1)
    core_h.write_text(htext)
    config_h = SRC_DIR / "ft3418_i2c" / "focaltech_config.h"
    if not config_h.is_file(): fail('Focaltech config header missing')
    cfg = config_h.read_text()
    import re
    cfg, count = re.subn(r'(?m)^\\s*#define\\s+LCT_TP_PALM_EN\\s+\\d+.*
    mt6781 = dts / "mt6781.dts"
    touchscreen = dts / "touchscreen.dtsi"
    if not mt6781.is_file() or not touchscreen.is_file(): fail('MT6781 device-tree files missing')
    if 'xiaomi_touch:' not in mt6781.read_text(): fail('MT6781 device tree has no xiaomi_touch label')
    ts = touchscreen.read_text()
    if '&xiaomi_touch' not in ts:
        ts = ts.rstrip() + '\n\n&xiaomi_touch {\n\tstatus = "okay";\n\tcompatible = "xiaomi-touch";\n\ttouch,name = "xiaomi-touch";\n};\n'
        touchscreen.write_text(ts)
    report = ["result=PASS", "source=Fleur Xiaomi Touch Feature framework", "implementation_commit=e5422a5ca3bfd008be15eaad80226ba5d92456ef", "official_reference=MiCode/Xiaomi_Kernel_OpenSource:fleur-s-oss@32022887f842ec64e317fc22745fedf35e982837", "framework_files=4", "focaltech_callbacks=ported", "focaltech_core_header=ported", "lct_palm=enabled", "lct_grip_area_callback=connected", "focaltech_cleanup=registered", "kconfig=registered", "makefile=registered", "device_tree=PASS", "config_required=CONFIG_TOUCHSCREEN_MTK=y CONFIG_TOUCHSCREEN_FTS=y CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE=y", "panel_binding=Focaltech ft3418_i2c callback bridge installed; device runtime validation required"]
    if AUDIT:
        AUDIT.parent.mkdir(parents=True, exist_ok=True)
        AUDIT.write_text("\n".join(report) + "\n")
    print("\n".join(report))
if __name__ == "__main__": main()
,
                         '#define LCT_TP_PALM_EN                          1 /* official fleur 4.14 palm support */',
                         cfg, count=1)
    if count != 1: fail('LCT_TP_PALM_EN definition missing or ambiguous')
    config_h.write_text(cfg)
    ex_fun = SRC_DIR / "ft3418_i2c" / "focaltech_ex_fun.c"
    if not ex_fun.is_file(): fail('Focaltech extended-functions source missing')
    ex_text = ex_fun.read_text()
    old_grip = 'init_lct_tp_grip_area(lct_fts_tp_set_screen_angle_callback, NULL)'
    new_grip = 'init_lct_tp_grip_area(lct_fts_tp_set_screen_angle_callback, lct_fts_tp_get_screen_angle_callback)'
    if old_grip in ex_text:
        ex_text = ex_text.replace(old_grip, new_grip, 1)
    elif new_grip not in ex_text:
        fail('LCT grip-area callback insertion anchor missing')
    ex_fun.write_text(ex_text)
    dts = SRC / "arch/arm64/boot/dts/mediatek"
    mt6781 = dts / "mt6781.dts"
    touchscreen = dts / "touchscreen.dtsi"
    if not mt6781.is_file() or not touchscreen.is_file(): fail('MT6781 device-tree files missing')
    if 'xiaomi_touch:' not in mt6781.read_text(): fail('MT6781 device tree has no xiaomi_touch label')
    ts = touchscreen.read_text()
    if '&xiaomi_touch' not in ts:
        ts = ts.rstrip() + '\n\n&xiaomi_touch {\n\tstatus = "okay";\n\tcompatible = "xiaomi-touch";\n\ttouch,name = "xiaomi-touch";\n};\n'
        touchscreen.write_text(ts)
    report = ["result=PASS", "source=Fleur Xiaomi Touch Feature framework", "implementation_commit=e5422a5ca3bfd008be15eaad80226ba5d92456ef", "official_reference=MiCode/Xiaomi_Kernel_OpenSource:fleur-s-oss@32022887f842ec64e317fc22745fedf35e982837", "framework_files=4", "focaltech_callbacks=ported", "focaltech_cleanup=registered", "kconfig=registered", "makefile=registered", "device_tree=PASS", "config_required=CONFIG_TOUCHSCREEN_MTK=y CONFIG_TOUCHSCREEN_FTS=y CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE=y", "panel_binding=Focaltech ft3418_i2c callback bridge installed; device runtime validation required"]
    if AUDIT:
        AUDIT.parent.mkdir(parents=True, exist_ok=True)
        AUDIT.write_text("\n".join(report) + "\n")
    print("\n".join(report))
if __name__ == "__main__": main()
