from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: apply_modem_sea_noirq.py SOURCE_DIR")

src = Path(sys.argv[1]).resolve()
platform = src / "drivers/misc/mediatek/eccci/mt6785/md_sys1_platform.c"
modem = src / "drivers/misc/mediatek/eccci/modem_sys1.c"
dpmaif_header = src / "drivers/misc/mediatek/eccci/hif/ccci_hif_dpmaif.h"

for path in (platform, modem, dpmaif_header):
    if not path.is_file():
        raise SystemExit("Required modem PM source is missing: " + str(path))

p = platform.read_text()
m = modem.read_text()
h = dpmaif_header.read_text()

include = '#include "hif/ccci_hif_dpmaif.h"'
if include not in p:
    anchor = '#include "modem_secure_base.h"'
    if p.count(anchor) != 1:
        raise SystemExit("Cannot locate unique md_sys1_platform.h include anchor")
    p = p.replace(anchor, anchor + "\n" + include, 1)

suspend = """int ccci_modem_suspend_noirq(struct device *dev)
{
	return dpmaif_suspend_noirq(dev);
}

int ccci_modem_resume_noirq(struct device *dev)
{
	return dpmaif_resume_noirq(dev);
}
"""

if "int ccci_modem_suspend_noirq(struct device *dev)" in p or "int ccci_modem_resume_noirq(struct device *dev)" in p:
    if suspend not in p:
        raise SystemExit("Conflicting modem noirq implementation already exists")
else:
    p = p.rstrip() + "\n\n/* Match the official SEA MT6781 modem noirq PM hooks. */\n" + suspend

for symbol in ("dpmaif_suspend_noirq", "dpmaif_resume_noirq"):
    if symbol not in h:
        raise SystemExit("DPMAIF public header lacks required declaration: " + symbol)
    if f"int __weak ccci_modem_{'suspend' if 'suspend' in symbol else 'resume'}_noirq" not in m:
        raise SystemExit("Expected weak compatibility fallback missing for " + symbol)

if p.count("int ccci_modem_suspend_noirq(struct device *dev)") != 1:
    raise SystemExit("Expected exactly one strong suspend_noirq hook")
if p.count("int ccci_modem_resume_noirq(struct device *dev)") != 1:
    raise SystemExit("Expected exactly one strong resume_noirq hook")
if "return dpmaif_suspend_noirq(dev);" not in p or "return dpmaif_resume_noirq(dev);" not in p:
    raise SystemExit("Strong hooks do not delegate to DPMAIF noirq callbacks")

platform.write_text(p)
print("Added official SEA MT6781 ccci_modem_suspend_noirq -> dpmaif_suspend_noirq hook.")
print("Added official SEA MT6781 ccci_modem_resume_noirq -> dpmaif_resume_noirq hook.")
print("Verified DPMAIF header declarations and Fleux weak compatibility fallbacks.")
