# MEYS MT6781 CPU Probe

Read-only KernelSU / Magisk / APatch diagnostic module for Redmi Note 11S 4G (fleur, MT6781).

## What it collects
- Device identity and kernel version
- CPU topology, per-CPU capacity and cpufreq policies
- MediaTek `/proc/cpufreq` OPP/frequency/voltage interfaces
- Readable EEM and SSPM/HVFS/DVFS nodes
- Relevant device-tree node names, `/proc/iomem`, and visible kernel symbols
- Filtered DVFS/SSPM/EEM/PLL/thermal kernel log messages

## Safety
This first-stage module does not load a kernel module and does not write to CSRAM, PLL, PMIC, EEM margins, cpufreq limits, SSPM or any thermal control. It only reads exposed diagnostic interfaces. It does not change `kptr_restrict`.

## Install and return the report
1. Install the ZIP from the Actions artifact in KernelSU / Magisk / APatch.
2. Reboot and wait about 30 seconds after Android finishes booting.
3. Upload `/sdcard/Download/MEYS-MT6781-DIAG-report.txt` here. If shared storage is unavailable, retrieve `/data/adb/MEYS-MT6781-DIAG/report.txt`.

The report is needed before implementing any write-capable OC module. The MT6785 CSRAM offsets and voltage assumptions from Rosemary are deliberately not reused on MT6781.
