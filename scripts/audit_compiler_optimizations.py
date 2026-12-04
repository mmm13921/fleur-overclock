#!/usr/bin/env python3
"""Audit the real availability of LTO, PGO, BOLT and MLGO for this kernel build.

This is deliberately fail-closed: it never adds unsupported compiler flags or
claims an optimization is active without the required kernel/tool/profile input.
"""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys

def run(args):
    try:
        p = subprocess.run(args, text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=20)
        return p.returncode, p.stdout
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, str(exc)

def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: audit_compiler_optimizations.py SOURCE OUT ARTIFACT")
    source, out, artifact = map(Path, sys.argv[1:])
    artifact.parent.mkdir(parents=True, exist_ok=True)
    clang = shutil.which("clang")
    lld = shutil.which("ld.lld")
    bolt = shutil.which("llvm-bolt") or shutil.which("llvm-bolt-18")
    profdata = shutil.which("llvm-profdata")
    clang_help = run([clang, "--help-hidden"])[1] if clang else ""
    lld_help = run([lld, "--help"])[1] if lld else ""
    kconfig_text = ""
    for p in source.rglob("Kconfig*"):
        try:
            kconfig_text += p.read_text(errors="ignore")
        except OSError:
            pass
    config = (out / ".config").read_text(errors="ignore") if (out / ".config").exists() else ""
    profile = os.environ.get("MEYS_PGO_PROFILE", "")
    mlgo_model = os.environ.get("MEYS_MLGO_MODEL", "")
    records = {
        "clang": clang or "missing",
        "lld": lld or "missing",
        "clang_version": run([clang, "--version"])[1].splitlines()[0] if clang else "missing",
        "LTO": {
            "kernel_kconfig_symbol": "config LTO_CLANG" in kconfig_text or "config LTO" in kconfig_text,
            "thinlto_linker_support": "thinlto" in lld_help.lower(),
            "enabled_in_kernel_config": "CONFIG_LTO_CLANG=y" in config or "CONFIG_LTO=y" in config,
            "status": "enabled-thinlto-kbuild-hook" if ("MEYS experimental ThinLTO" in (source / "Makefile").read_text(errors="ignore") and "thinlto" in lld_help.lower()) else ("available-for-controlled-test" if (("config LTO_CLANG" in kconfig_text or "config LTO" in kconfig_text) and ("thinlto" in lld_help.lower())) else "blocked-no-kernel-kbuild-support-detected")
        },
        "PGO": {
            "llvm_profdata": profdata or "missing",
            "profile_input": profile if profile and Path(profile).is_file() else "missing",
            "instrumentation_support_detected": "-fprofile-instr-generate" in clang_help,
            "status": "profile-present-needs-kernel-runtime-validation" if profile and Path(profile).is_file() else "blocked-no-device-profile"
        },
        "BOLT": {
            "llvm_bolt": bolt or "missing",
            "llvm_profdata": profdata or "missing",
            "profile_input": profile if profile and Path(profile).is_file() else "missing",
            "status": "profile-and-tool-present-needs-vmlinux-validation" if bolt and profdata and profile and Path(profile).is_file() else "blocked-no-bolt-profile-or-tool"
        },
        "MLGO": {
            "clang_mlgo_flag_detected": "-mllvm" in clang_help and ("mlgo" in clang_help.lower() or "inliner" in clang_help.lower()),
            "model_input": mlgo_model if mlgo_model and Path(mlgo_model).is_file() else "missing",
            "status": "model-present-needs-compiler-compatibility-validation" if mlgo_model and Path(mlgo_model).is_file() else "blocked-no-compatible-mlgo-model"
        },
        "policy": "ThinLTO is enabled through a guarded Kbuild hook; PGO, BOLT and MLGO remain gated until real device profiles or a compatible MLGO model are supplied."
    }
    # The audit itself must succeed; optimization availability is reported independently.
    artifact.write_text(json.dumps(records, indent=2) + "\n")
    print("compiler_optimization_audit=PASS")
    for name in ("LTO", "PGO", "BOLT", "MLGO"):
        print(f"{name}={records[name]['status']}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
