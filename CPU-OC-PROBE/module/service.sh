#!/system/bin/sh
MODDIR=${0%/*}
OUT=/sdcard/MT6781_CPUOC_PROBE
mkdir -p "$OUT"
until [ "$(getprop sys.boot_completed)" = "1" ]; do sleep 2; done
sleep 20
"$MODDIR/dump.sh" "$OUT/report.txt" >/dev/null 2>&1
