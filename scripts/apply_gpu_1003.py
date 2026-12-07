#!/usr/bin/env python3
"""Apply and verify the Fleur V12 MT6781 Mali-G57 1003 MHz OPP patch."""
import importlib.util
import pathlib
import sys

if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] != "--thinlto"):
    raise SystemExit("Usage: apply_gpu_1003.py INPUT_IMAGE OUTPUT_IMAGE [--thinlto]")
allow_thinlto_codegen = len(sys.argv) == 4 and sys.argv[3] == "--thinlto"

root = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("port_mods", root / "port_mods.py")
pm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pm)

src = pathlib.Path(sys.argv[1])
dst = pathlib.Path(sys.argv[2])
image = src.read_bytes()
kernel, tail, was_gzip = pm.split_kernel(image)
words = pm.words(kernel)
tables = pm.gpu_runs(words)
log = []

if len(tables) != 1:
    words.release()
    raise SystemExit("GPU OC: expected exactly one 49-row MT6781 GPU OPP table; found %d" % len(tables))

base, rows = tables[0]
if rows != 49:
    words.release()
    raise SystemExit("GPU OC: expected 49 OPP rows; found %d" % rows)

target = (1003000, 1002000, 1001000, 1000000)
expected_voltage = 93125
expected_vsram = 103125
reference_freq = words[base + 20]
reference_volt = words[base + 21]
reference_vsram = words[base + 22]

if reference_freq <= 0 or reference_volt <= 0 or reference_vsram <= reference_volt:
    words.release()
    raise SystemExit("GPU OC: invalid reference OPP row 4; refusing to guess voltage")

new_rows = []
for index, freq in enumerate(target):
    delta = round((freq - reference_freq) / 10000) * 625
    volt = reference_volt + delta
    vsram = reference_vsram + delta
    posdiv = 1 if freq >= 999424 else 2
    new_rows.append((freq, volt, vsram, posdiv, 625))

if new_rows[0][1] != expected_voltage or new_rows[0][2] != expected_vsram:
    words.release()
    raise SystemExit(
        "GPU OC: voltage reference mismatch; computed 1003 MHz row is %s, expected (%d, %d). No patch applied."
        % (new_rows[0], expected_voltage, expected_vsram)
    )

already = all(tuple(words[base + 5 * i:base + 5 * i + 5]) == row for i, row in enumerate(new_rows))
if not already:
    for index, row in enumerate(new_rows):
        old = tuple(words[base + 5 * index:base + 5 * index + 5])
        for offset, value in enumerate(row):
            words[base + 5 * index + offset] = value
        log.append("opp%d %s -> %s" % (index, old, row))
else:
    log.append("top four OPP rows already match the 1003/1002/1001/1000 MHz profile")

if not pm.ddsv6(words, log):
    if not allow_thinlto_codegen:
        words.release()
        raise SystemExit("GPU OC: Fleux V6+ native DDS/posdiv signature not found; legacy DDS patch is forbidden")
    # ThinLTO may legally reshape the native C implementation. The pinned
    # Fleux V12 source is checked by build_kernel.sh before this mode is used.
    # Never rewrite DDS machine code; only the independently verified OPP rows.
    log.append("dds=Fleux V12 native source implementation retained; ThinLTO codegen differs from the legacy binary signature; no DDS machine-code patch applied")

words.release()
patched_kernel = pm.gz9(bytes(kernel)) if was_gzip else bytes(kernel)
output = patched_kernel + tail
dst.write_bytes(output)

# Re-read and independently verify the emitted image.
check_image = dst.read_bytes()
check_kernel, check_tail, check_gzip = pm.split_kernel(check_image)
check_words = pm.words(check_kernel)
check_tables = pm.gpu_runs(check_words)
if len(check_tables) != 1 or check_tables[0][1] != 49:
    check_words.release()
    raise SystemExit("GPU OC: output verification failed: OPP table layout changed")
check_base, _ = check_tables[0]
for index, expected in enumerate(new_rows):
    actual = tuple(check_words[check_base + 5 * index:check_base + 5 * index + 5])
    if actual != expected:
        check_words.release()
        raise SystemExit("GPU OC: output verification failed at OPP row %d: %s != %s" % (index, actual, expected))
if not pm.ddsv6(check_words, []) and not allow_thinlto_codegen:
    check_words.release()
    raise SystemExit("GPU OC: output verification failed: native DDS signature missing")
check_words.release()

audit = pathlib.Path(str(dst) + ".audit")
audit.write_text(
    "result=PASS\n"
    "platform=MT6781 Mali-G57 MC2\n"
    "opp_table_count=1\n"
    "opp_table_rows=49\n"
    "gpu_top_opps_khz=1003000,1002000,1001000,1000000\n"
    "gpu_1003_voltage=93125\n"
    "gpu_1003_vsram=103125\n"
    "posdiv=1 for frequencies >= 999424 kHz\n"
    + ("dds=Fleux V12 native C implementation; ThinLTO codegen signature accepted without binary rewriting\n" if allow_thinlto_codegen else "dds=Fleux V6+ native implementation; no legacy binary patch applied\n")
    + "\n".join(log) + "\n"
)
print(audit.read_text(), end="")
