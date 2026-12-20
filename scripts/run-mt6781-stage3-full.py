#!/usr/bin/env python3
import os,re,json,subprocess
from pathlib import Path
from datetime import datetime,timezone
ack=Path(os.environ["ACK_ROOT"]); ref=Path(os.environ["REFERENCE_KERNEL_ROOT"])
meys=Path(os.environ["MEYS_ROOT"]); dt=Path(os.environ["DEVICE_TREE_ROOT"])
out=Path(os.environ["OUT_DIR"]); out.mkdir(parents=True,exist_ok=True)
def getfiles(root,pats):
 r=[]
 for pat in pats:r.extend(root.rglob(pat))
 return sorted(set(x for x in r if x.is_file()))
def txt(p):
 try:return p.read_text(errors="replace")
 except:return ""
def rev(p):
 try:return subprocess.check_output(["git","-C",str(p),"rev-parse","HEAD"],text=True).strip()
 except:return "unavailable"
dts=getfiles(ref/"arch/arm64/boot/dts/mediatek",["*.dts","*.dtsi"])
mdts=getfiles(meys/"arch/arm64/boot/dts/mediatek",["*6781*.dts","*6781*.dtsi","*fleur*.dts","*fleur*.dtsi"])
cm={}
for p in set(dts+mdts):
 for m in re.finditer(r'compatible\s*=\s*((?:"[^"]+"\s*,?\s*)+)\s*;',txt(p),re.S):
  for c in re.findall(r'"([^"]+)"',m.group(1)):cm.setdefault(c,set()).add(str(p))
ackfiles=getfiles(ack,["*.c","*.h","*.yaml","*.yml","Kconfig","Makefile"])
# Scan each ACK source file once for all extracted compatibles to avoid N x M full-tree reads.
maps_by_comp={c:[] for c in cm}
if cm:
 pattern=re.compile("|".join(re.escape(c) for c in sorted(cm,key=len,reverse=True)))
 for p in ackfiles:
  if not (str(p).startswith(str(ack/"drivers")) or str(p).startswith(str(ack/"Documentation/devicetree/bindings"))):continue
  try:
   data=p.read_text(errors="ignore")
   rel=str(p.relative_to(ack))
   for match in set(pattern.findall(data)):
    if len(maps_by_comp[match])<40:maps_by_comp[match].append(rel)
  except:pass
maps=[]
for c,origins in sorted(cm.items()):
 hits=maps_by_comp[c]
 drv=[x for x in hits if x.startswith("drivers/") and x.endswith((".c",".h"))]
 sch=[x for x in hits if x.startswith("Documentation/devicetree/bindings/") and x.endswith((".yaml",".yml"))]
 status=("DRIVER_AND_SCHEMA_LITERAL_HIT_REVIEW_REQUIRED" if drv and sch else "DRIVER_LITERAL_HIT_SCHEMA_NOT_FOUND" if drv else "SCHEMA_LITERAL_HIT_DRIVER_NOT_FOUND" if sch else "NO_LITERAL_ACK_HIT_MANUAL_REVIEW_REQUIRED")
 maps.append(dict(compatible=c,status=status,reference_files=sorted(origins),ack_matches=hits))
cats={"clock_reset":["drivers/clk/mediatek","drivers/reset"],"pinctrl_gpio":["drivers/pinctrl/mediatek","drivers/gpio"],"soc_power":["drivers/soc/mediatek","drivers/interconnect","drivers/pmdomain"],"thermal_frequency":["drivers/thermal","drivers/cpufreq","drivers/devfreq"],"irq_timer":["drivers/irqchip","drivers/clocksource"],"regulator":["drivers/regulator"],"phy_usb":["drivers/phy/mediatek","drivers/usb"],"storage":["drivers/mmc","drivers/ufs"],"i2c_spi":["drivers/i2c","drivers/spi"],"gpu_display_media":["drivers/gpu","drivers/media","drivers/video"],"input":["drivers/input"],"audio":["sound/soc/mediatek","sound/soc"],"firmware_soc":["drivers/firmware","drivers/misc/mediatek"]}
inv=[]
for cat,dirs in cats.items():
 for root,label in ((ref,"REFERENCE"),(ack,"ACK")):
  for d in dirs:
   p=root/d
   if p.exists():inv.append((cat,label,str(p.relative_to(root)),sum(1 for x in p.rglob("*") if x.is_file())))
reserved=[]
for p in set(dts+mdts):
 for m in re.finditer(r'([\w,._@+-]+)\s*\{([^{}]*?(?:reg|size|alignment|alloc-ranges|reusable|no-map)[^{}]*?)\};',txt(p),re.S):
  b=m.group(2)
  if re.search(r'\b(reg|size|alloc-ranges)\s*=',b):reserved.append((str(p),m.group(1),re.sub(r'\s+',' ',b.strip())[:700]))
boot=[]
for p in getfiles(dt,["*.mk","*.bp","*.prop","*.rc","*.xml","fstab*"]):
 for n,line in enumerate(txt(p).splitlines(),1):
  if re.search(r'bootimage|vendor_boot|dtbo|BOARD_KERNEL|BOARD_BOOT_HEADER|PREBUILT_DTBO|modules|firmware|bootconfig|avb',line,re.I):
   boot.append((str(p.relative_to(dt)),n,line.strip()[:300]))
lines=["# MEYS 6.18 — Integrated Stage 3 static hardware audit","", "Generated UTC: "+datetime.now(timezone.utc).isoformat(),"",
"## Pinned source identities",f"- ACK common: {rev(ack)}",f"- MT6781 reference: {rev(ref)}",f"- MEYS reference: {rev(meys)}",f"- Fleur device tree: {rev(dt)}","",
"## Scope","This is a static source audit. It does not prove DTS integration, firmware ABI compatibility, boot-chain correctness or device boot.","",
"## ACK MT6781 DTS"]
ackd=ack/"arch/arm64/boot/dts/mediatek"
af=getfiles(ackd,["*6781*","*fleur*"]) if ackd.exists() else []
lines += [f"- Matching files: {len(af)}"]+[f"- {x.relative_to(ack)}" for x in af]
lines += ["","## Hardware facts requiring verification",
"- Live evidence: 6x Cortex-A55 + 2x Cortex-A76; live FDT labels A76 nodes as A75.",
"- MPIDR affinity is not confirmed; do not infer it from Linux CPU IDs or DTS reg.",
"- Live FDT memory bank: base 0x40000000, size 0x200000000 (8 GiB).",
"- Fixed and dynamic reserved-memory entries exist; consumers and final dynamic addresses remain unresolved.",
"- SSPM/SCP/ADSP/modem firmware ownership and ABI remain unresolved.","",
"## DTS inventory",[f"- Reference DTS/DTSI files: {len(dts)}",f"- MEYS MT6781/Fleur DTS/DTSI files: {len(mdts)}"],"",
"## Compatible map"]
for x in maps:lines.append(f"- {x['compatible']} — {x['status']}; origins={len(x['reference_files'])}; ACK matches: {', '.join(x['ack_matches'][:8]) or 'none'}")
lines += ["","## Reserved-memory candidates (source properties only)"]
for a,b,c in reserved:lines.append(f"- {b} ({a}): {c}")
lines += ["","## Subsystem source inventory"]
for x in inv:lines.append("- "+" | ".join(map(str,x)))
lines += ["","## Fleur boot/build references"]
for a,b,c in boot:lines.append(f"- {a}:{b}: {c}")
lines += ["","## Required remaining gates",
"- Resolve MPIDR, IRQ, timer, PSCI, clock/reset, pinctrl, regulator, power-domain and interconnect topology.",
"- Trace each reserved-memory region to its actual driver/firmware consumer; never guess dynamic carveout addresses.",
"- Review ACK of_device_id tables, binding schemas, Kconfig/Makefile dependencies, register definitions and firmware ABI for every block.",
"- Reconstruct SoC and board DTS/overlays; do not wholesale-copy legacy vendor DTS.",
"- Integrate DTS in isolated ACK/Kleaf target; run preprocessing, dtc, dt-schema and dtbs_check.",
"- Verify boot/vendor_boot/dtbo, bootconfig, AVB, module loading and KMI with real device artifacts.",
"- Run controlled device tests for CPU, RAM, storage, display/input, USB, audio, modem, thermal and suspend/resume.","",
"## Decision","STATIC AUDIT OUTPUT GENERATED; STAGE 3 DEVICE PORT NOT COMPLETE. Runtime validation requires the target device."]
(out/"MEYS-6.18-STAGE3-INTEGRATED-AUDIT.md").write_text("\n".join(lines)+"\n")
(out/"compatible-map.json").write_text(json.dumps(maps,indent=2)+"\n")
(out/"reserved-memory-candidates.tsv").write_text("source\tnode\tproperties\n"+"".join(f"{a}\t{b}\t{c}\n" for a,b,c in reserved))
(out/"subsystem-inventory.tsv").write_text("subsystem\ttree\tpath\tfile_count\n"+"".join("\t".join(map(str,x))+"\n" for x in inv))
(out/"boot-chain-references.tsv").write_text("file\tline\treference\n"+"".join(f"{a}\t{b}\t{c}\n" for a,b,c in boot))
print(f"Audit generated: DTS={len(dts)} compatibles={len(maps)} reserved-memory={len(reserved)} ACK indexed files={len(ackfiles)}")
