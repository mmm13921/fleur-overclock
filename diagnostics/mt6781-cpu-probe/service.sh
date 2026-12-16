#!/system/bin/sh
MODDIR=${0%/*}
LOG=/data/adb/MEYS-MT6781-DIAG/service.log
mkdir -p /data/adb/MEYS-MT6781-DIAG
until [ "$(getprop sys.boot_completed)" = "1" ]; do sleep 2; done
sleep 20
"$MODDIR/collect.sh" >> "$LOG" 2>&1
