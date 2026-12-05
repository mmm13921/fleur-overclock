#!/usr/bin/env python3
from pathlib import Path
import shutil, sys
ROOT = Path(__file__).resolve().parents[1]
SRC = Path(sys.argv[1]).resolve()
AUDIT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None
PATCH = ROOT / "patches" / "xiaomi-touch"
SRC_DIR = SRC / "drivers/input/touchscreen/mediatek"
FILES = ("xiaomi_touch.c", "xiaomi_touch.h", "Kconfig", "Makefile")
def fail(message): raise SystemExit('Xiaomi Touch import failed: ' + message)
def ensure_line(path, line):
    text = path.read_text()
    if line not in text: path.write_text(text.rstrip() + "\n" + line + "\n")
def main():
    if not SRC_DIR.is_dir(): fail('MediaTek touchscreen directory missing')
    kconfig = SRC_DIR / "Kconfig"
    makefile = SRC_DIR / "Makefile"
    if not kconfig.is_file() or not makefile.is_file(): fail('MediaTek Kconfig/Makefile missing')
    for name in FILES:
        if not (PATCH / name).is_file(): fail('missing patch input: ' + name)
    dest = SRC_DIR / "xiaomi"
    dest.mkdir(parents=True, exist_ok=True)
    for name in FILES: shutil.copyfile(PATCH / name, dest / name)
    ensure_line(kconfig, 'source "drivers/input/touchscreen/mediatek/xiaomi/Kconfig"')
    ensure_line(makefile, "obj-$(CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE) += xiaomi/")
    dts = SRC / "arch/arm64/boot/dts/mediatek"
    mt6781 = dts / "mt6781.dts"
    touchscreen = dts / "touchscreen.dtsi"
    if not mt6781.is_file() or not touchscreen.is_file(): fail('MT6781 device-tree files missing')
    if 'xiaomi_touch:' not in mt6781.read_text(): fail('MT6781 device tree has no xiaomi_touch label')
    ts = touchscreen.read_text()
    if '&xiaomi_touch' not in ts:
        ts = ts.rstrip() + '\n\n&xiaomi_touch {\n\tstatus = "okay";\n\tcompatible = "xiaomi-touch";\n\ttouch,name = "xiaomi-touch";\n};\n'
        touchscreen.write_text(ts)
    report = ["result=PASS", "source=Fleur Xiaomi Touch Feature framework", "source_commit=e5422a5ca3bfd008be15eaad80226ba5d92456ef", "framework_files=4", "kconfig=registered", "makefile=registered", "device_tree=PASS", "config_required=CONFIG_TOUCHSCREEN_MTK=y CONFIG_TOUCHSCREEN_XIAOMI_TOUCHFEATURE=y", "panel_binding=framework only; controller callback integration requires separate validation"]
    if AUDIT:
        AUDIT.parent.mkdir(parents=True, exist_ok=True)
        AUDIT.write_text("\n".join(report) + "\n")
    print("\n".join(report))
if __name__ == "__main__": main()
