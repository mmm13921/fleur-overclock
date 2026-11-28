set -eu
if [ "$(id -u)" != "0" ]; then
    echo "Run this script as root (su -c sh modem_runtime_check.sh)." >&2
    exit 1
fi
BASE="${1:-/sdcard/Download}"
STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="$BASE/MDM-$STAMP"
mkdir -p "$OUT"
logcat -b all -d -v threadtime > "$OUT/logcat-all.txt" 2>&1 || true
logcat -b radio -d -v threadtime > "$OUT/logcat-radio.txt" 2>&1 || true
dmesg > "$OUT/dmesg-full.txt" 2>&1 || true
{
    echo "===== MODEM PROPERTIES ====="
    getprop | grep -iE 'ril|radio|modem|baseband|init.svc' || true
    echo "===== CCCI/DPMAIF INTERRUPTS ====="
    grep -iE 'ccci|md1|dpmaif|cldma|ccif' /proc/interrupts || true
    echo "===== CCCI/DPMAIF MODULES ====="
    grep -iE 'ccci|dpmaif|cldma' /proc/modules || true
    echo "===== RIL SERVICE ====="
    getprop init.svc.vendor.ril-daemon-mtk
} > "$OUT/modem-status.txt" 2>&1
for f in "$OUT"/*.txt; do
    [ -f "$f" ] || continue
    sed -i 's/[0-9]\{14,22\}/[REDACTED]/g' "$f"
done
echo "Modem diagnostic files saved in: $OUT"
echo "Long numeric identifiers were redacted; review logs before sharing."
