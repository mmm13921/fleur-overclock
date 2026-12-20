#!/usr/bin/env python3
"""Static consistency checks for the provisional MT6781 ACK CPU DTS fragment."""
# Validation policy: syntax/structure only; MPIDR is not inferred.
from pathlib import Path
import re
import sys

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "arch/arm64/boot/dts/mediatek/mt6781-cpus-ack.dtsi"
)
source = path.read_text(encoding="utf-8")
errors = []
\nif not re.search(r"(?m)^\\s*#address-cells\\s*=\\s*<\\s*1\\s*>;", source):\n    errors.append("cpus: expected #address-cells = <1> for the provisional single-cell MPIDR format")\nif not re.search(r"(?m)^\\s*#size-cells\\s*=\\s*<\\s*0\\s*>;", source):\n    errors.append("cpus: expected #size-cells = <0>")

def block_after(text, marker):
    pos = text.find(marker)
    if pos < 0:
        return None
    start = text.find("{", pos)
    if start < 0:
        return None
    depth = 0
    for end in range(start, len(text)):
        if text[end] == "{":
            depth += 1
        elif text[end] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:end]
    return None

cpu_re = re.compile(
    r"(?P<label>cpu(?P<idx>[0-7])):\s*cpu@(?P<unit>[0-9a-fA-F]+)\s*\{(?P<body>.*?)\n\s*\};",
    re.S,
)
cpus = list(cpu_re.finditer(source))
if len(cpus) != 8:
    errors.append(f"expected 8 CPU nodes, found {len(cpus)}")

seen_idx, seen_reg = set(), set()
for match in cpus:
    idx = int(match.group("idx"))
    unit = match.group("unit").lower().lstrip("0") or "0"
    body = match.group("body")
    seen_idx.add(idx)
    reg_match = re.search(r"\breg\s*=\s*<\s*(0x[0-9a-fA-F]+|[0-9]+)\s*>", body)
    comp_match = re.search(r'\bcompatible\s*=\s*"(arm,cortex-[a-z0-9-]+)"', body)
    if not reg_match:
        errors.append(f"cpu{idx}: missing single-cell reg")
        continue
    reg = int(reg_match.group(1), 0)
    if reg in seen_reg:
        errors.append(f"cpu{idx}: duplicate reg {reg:#x}")
    seen_reg.add(reg)
    if unit != format(reg, "x"):
        errors.append(f"cpu{idx}: unit-address {unit} does not match reg {reg:#x}")
    expected = "arm,cortex-a55" if idx < 6 else "arm,cortex-a76"
    if not comp_match or comp_match.group(1) != expected:
        errors.append(f"cpu{idx}: expected compatible {expected}")
    if 'enable-method = "psci";' not in body:
        errors.append(f"cpu{idx}: missing PSCI enable-method")

if seen_idx != set(range(8)):
    errors.append(f"CPU labels must be cpu0..cpu7; got {sorted(seen_idx)}")

cpu_map = block_after(source, "cpu-map")
if cpu_map is None:
    errors.append("missing cpu-map")
else:
    cluster0 = block_after(cpu_map, "cluster0")
    cluster1 = block_after(cpu_map, "cluster1")
    if cluster0 is None:
        errors.append("missing cluster0")
    if cluster1 is None:
        errors.append("missing cluster1")
    refs = re.findall(r"cpu\s*=\s*<&(cpu[0-7])>", cpu_map)
    if sorted(refs) != [f"cpu{i}" for i in range(8)]:
        errors.append(f"cpu-map must reference each CPU exactly once; got {refs}")
    if cluster0 is not None:
        c0 = re.findall(r"cpu\s*=\s*<&(cpu[0-7])>", cluster0)
        if c0 != [f"cpu{i}" for i in range(6)]:
            errors.append(f"cluster0 must map cpu0..cpu5; got {c0}")
    if cluster1 is not None:
        c1 = re.findall(r"cpu\s*=\s*<&(cpu[0-7])>", cluster1)
        if c1 != ["cpu6", "cpu7"]:
            errors.append(f"cluster1 must map cpu6,cpu7; got {c1}")

if errors:
    print("MT6781 CPU DTS static validation: FAIL")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)

print("MT6781 CPU DTS static validation: PASS")
print("8 nodes, 6x Cortex-A55, 2x Cortex-A76, unique reg/unit-address, PSCI, 6+2 cpu-map.")
print("MPIDR values remain provisional and are NOT validated by this script.")\nprint("The validator checks DTS internal consistency only; it cannot certify hardware affinity values.")
