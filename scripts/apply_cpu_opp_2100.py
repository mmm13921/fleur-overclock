#!/usr/bin/env python3
"""Add distinct 2100/2055 MHz BIG OPPs without changing MT6781's 16-slot SRAM ABI."""
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1])
AUDIT = Path(sys.argv[2])

def read(rel):
    p = ROOT / rel
    if not p.is_file():
        raise SystemExit(f"required source file missing: {rel}")
    return p, p.read_text()

def write(p, text):
    p.write_text(text)

def macro(text, name, old, new, rel):
    pattern = rf"(^\s*#define\s+{re.escape(name)}\s+){re.escape(old)}(\s*(?:/\*.*)?$)"
    out, n = re.subn(pattern, rf"\g<1>{new}\g<2>", text, flags=re.M)
    if n != 1:
        raise SystemExit(f"{rel}: expected exactly one {name}={old}, found {n}")
    return out

def replace_once(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one exact source fragment, found {n}")
    return text.replace(old, new, 1)

opp_rel = "drivers/misc/mediatek/base/power/cpufreq_v1/src/mach/mt6781/mtk_cpufreq_opp_table.h"
p, s = read(opp_rel)
changes = [
    ("CPU_DVFS_FREQ0_L_6781T", "2050000", "2100000"),
    ("CPU_DVFS_FREQ1_L_6781T", "1986000", "2055000"),
    ("CPU_DVFS_VOLT0_VPROC2_6781T", "111875", "112500"),
    ("CPU_DVFS_VOLT1_VPROC2_6781T", "109375", "111875"),
    ("CPU_DVFS_FREQ0_L_6781", "2002000", "2100000"),
    ("CPU_DVFS_FREQ1_L_6781", "1955000", "2055000"),
    ("CPU_DVFS_VOLT0_VPROC2_6781", "110000", "112500"),
    ("CPU_DVFS_VOLT1_VPROC2_6781", "108125", "111875"),
]
for name, old, new in changes:
    s = macro(s, name, old, new, opp_rel)
write(p, s)

pv_rel = "drivers/misc/mediatek/base/power/cpufreq_v1/src/mach/mt6781/mtk_cpufreq_opp_pv_table.h"
p, s = read(pv_rel)
s = replace_once(
    s,
    "/* L */\n\t{ 2050, 99, 1, 1 },\n\t{ 1986, 95, 1, 1 },",
    "/* L */\n\t{ 2100, 100, 1, 1 },\n\t{ 2055, 99, 1, 1 },",
    "OPP_6781T_Tbl BIG rows",
)
s = replace_once(
    s,
    "/* L */\n\t{ 2002, 96, 1, 1 },\n\t{ 1955, 93, 1, 1 },",
    "/* L */\n\t{ 2100, 100, 1, 1 },\n\t{ 2055, 99, 1, 1 },",
    "OPP_6781_Tbl BIG rows",
)
write(p, s)

eem_rel = "drivers/misc/mediatek/base/power/eem_v2/mt6781/inc/mtk_eem_config.h"
p, s = read(eem_rel)
s = macro(s, "B_FREQ_BASE", "2050000", "2100000", eem_rel)
for name in ("VMAX_VAL_B", "VMAX_VAL_BH", "VMAX_VAL_BL"):
    s = macro(s, name, "(0x73)", "(0x74)", eem_rel)
# Keep comments truthful after raising the B-cluster EEM ceiling by one 625-unit step.
s = re.sub(r"(#define\s+VMAX_VAL_B(?:H|L)?\s+\(0x74\)\s*/\*\s*volt domain:\s*)1\.11875v", r"\g<1>1.125v", s)
write(p, s)

dts_rel = "arch/arm64/boot/dts/mediatek/mt6781.dts"
p, s = read(dts_rel)
# SSPM DOE B-table: same 16 rows and four columns; top slots become 2100/2055.
s = replace_once(
    s,
    "B-table = <2050 99 1 1\n\t\t\t   1986 95 1 1",
    "B-table = <2100 100 1 1\n\t\t\t   2055 99 1 1",
    "mt6781 DOE B-table",
)
# Linux OPP-v2 table is ascending; replace its two highest entries without changing table size.
block_match = re.search(r"(cluster1_opp:\s*opp_table1\s*\{.*?\n\t\};)", s, re.S)
if not block_match:
    raise SystemExit("mt6781.dts: cluster1_opp table not found")
block = block_match.group(1)
block = replace_once(
    block,
    "opp14 {\n\t\t\topp-hz = /bits/ 64 <1986000000>;\n\t\t\topp-microvolt = <1093750>;\n\t\t};",
    "opp14 {\n\t\t\topp-hz = /bits/ 64 <2055000000>;\n\t\t\topp-microvolt = <1118750>;\n\t\t};",
    "cluster1_opp opp14",
)
block = replace_once(
    block,
    "opp15 {\n\t\t\topp-hz = /bits/ 64 <2050000000>;\n\t\t\topp-microvolt = <1118750>;\n\t\t};",
    "opp15 {\n\t\t\topp-hz = /bits/ 64 <2100000000>;\n\t\t\topp-microvolt = <1125000>;\n\t\t};",
    "cluster1_opp opp15",
)
s = s[:block_match.start(1)] + block + s[block_match.end(1):]
# Both Cortex-A75 CPU nodes advertise the new highest OPP.
s, n = re.subn(r"(cpu[67]: cpu@10[23]\s*\{.*?clock-frequency = <)2050000000(>.*?\n\t\t\};)", r"\g<1>2100000000\g<2>", s, flags=re.S)
if n != 2:
    raise SystemExit(f"mt6781.dts: expected two BIG clock-frequency nodes, changed {n}")
write(p, s)

# Structural and safety assertions: keep the existing SSPM SRAM/CCI/IMAX ABI intact.
struct_rel = "drivers/misc/mediatek/base/power/cpufreq_v1/inc/mtk_cpufreq_struct.h"
_, struct = read(struct_rel)
plat_rel = "drivers/misc/mediatek/base/power/cpufreq_v1/src/mach/mt6781/mtk_cpufreq_platform.h"
_, plat = read(plat_rel)
if not re.search(r"#define\s+NR_FREQ\s+16\b", struct) or not re.search(r"#define\s+NR_FREQ\s+16\b", plat):
    raise SystemExit("NR_FREQ must remain 16 to preserve the SSPM shared-memory table layout")
if "#define IMAX_ENABLE" not in plat or "#define PPM_AP_SIDE" not in plat:
    raise SystemExit("PPM/IMAX protection configuration unexpectedly changed")
if "CONFIG_MTK_TINYSYS_SSPM_SUPPORT" not in plat:
    raise SystemExit("SSPM integration guard unexpectedly missing")
if "static unsigned char CCI_6781T_Tbl[32][16]" not in (ROOT / pv_rel).read_text():
    raise SystemExit("CCI mapping dimensions changed unexpectedly")
if "static unsigned char CCI_6781_Tbl[32][16]" not in (ROOT / pv_rel).read_text():
    raise SystemExit("CCI mapping dimensions changed unexpectedly")

# Verify all required frequency/voltage pairs in the source and device tree.
opp_text = (ROOT / opp_rel).read_text()
pv_text = (ROOT / pv_rel).read_text()
dts_text = (ROOT / dts_rel).read_text()
eem_text = (ROOT / eem_rel).read_text()
checks = [
    ("CPU_LEVEL_0 OPP0", "CPU_DVFS_FREQ0_L_6781T 2100000" in opp_text),
    ("CPU_LEVEL_0 OPP1", "CPU_DVFS_FREQ1_L_6781T 2055000" in opp_text),
    ("CPU_LEVEL_1 OPP0", "CPU_DVFS_FREQ0_L_6781 2100000" in opp_text),
    ("CPU_LEVEL_1 OPP1", "CPU_DVFS_FREQ1_L_6781 2055000" in opp_text),
    ("PVT top OPPs", "{ 2100, 100, 1, 1 }" in pv_text and "{ 2055, 99, 1, 1 }" in pv_text),
    ("DOE B-table", "B-table = <2100 100 1 1" in dts_text and "2055 99 1 1" in dts_text),
    ("DT OPP 2055", "<2055000000>" in dts_text and "<1118750>" in dts_text),
    ("DT OPP 2100", "<2100000000>" in dts_text and "<1125000>" in dts_text),
    ("EEM max frequency", "B_FREQ_BASE" in eem_text and "B_FREQ_BASE\t\t\t2100000" in eem_text),
    ("EEM VMAX", all(re.search(rf"#define\s+{x}\s+\(0x74\)", eem_text) for x in ("VMAX_VAL_B", "VMAX_VAL_BH", "VMAX_VAL_BL"))),
]
failed = [name for name, ok in checks if not ok]
if failed:
    raise SystemExit("post-patch verification failed: " + ", ".join(failed))

AUDIT.write_text(
    "result=PASS\n"
    "big_opp0=2100000 kHz=2100 MHz; voltage=112500 (mV*100) / 1125000 uV\n"
    "big_opp1=2055000 kHz=2055 MHz; voltage=111875 (mV*100) / 1118750 uV\n"
    "opp_slots=16; NR_FREQ unchanged; top two BIG slots updated in both 6781T and 6781 CPU levels\n"
    "little_opp_table=unchanged\n"
    "cci_frequency_table=unchanged\n"
    "cci_mapping_dimensions=unchanged (32x16)\n"
    "sspm_doe_b_table=16 rows x 4 columns; top two rows updated in place\n"
    "imax=enabled; imax_sram_offsets=unchanged\n"
    "ppm_ap_side=enabled; sspm_integration_guard=preserved\n"
    "eem_b_max_frequency=2100000 kHz\n"
    "eem_vmax_b_bh_bl=0x74 (1.125 V ceiling)\n"
    "thermal_and_ppm_limits=retained; no protection bypasses\n"
    "validation=source-level structural and OPP-value assertions passed\n"
)
print(AUDIT.read_text(), end="")
