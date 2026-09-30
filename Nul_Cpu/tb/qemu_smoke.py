#!/usr/bin/env python3
"""Run directed NUL CISC V0 programs on the QEMU NUL32 target."""
from __future__ import annotations

import argparse
import struct
import subprocess
import tempfile
from pathlib import Path

from nul_asm import assemble


ROOT = Path(__file__).resolve().parents[2]
PROGRAMS = ROOT / "Nul_Cpu" / "tb" / "programs"
DEFAULT_QEMU = (ROOT / "Nul_Cpu" / "qemu-upstream" / "build" /
                "qemu-system-nul32")


def run_program(qemu: Path, source: Path) -> subprocess.CompletedProcess[str]:
    words = assemble(source)
    with tempfile.NamedTemporaryFile(suffix=".bin") as image:
        image.write(b"".join(struct.pack("<I", word) for word in words))
        image.flush()
        return subprocess.run(
            [str(qemu), "-M", "nul32-sim", "-kernel", image.name,
             "-nographic", "-monitor", "none", "-serial", "none"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--qemu", type=Path, default=DEFAULT_QEMU)
    args = parser.parse_args()
    qemu = args.qemu.resolve()
    if not qemu.is_file():
        parser.error(f"QEMU binary not found: {qemu}")

    good = run_program(qemu, PROGRAMS / "qemu_smoke.nul")
    if good.returncode != 0:
        print("FAIL: valid arithmetic/branch/store program")
        print(good.stdout, end="")
        print(good.stderr, end="")
        return 1
    print("PASS: arithmetic, CMP/JCC, LDIL, tohost pass exit")

    bad = run_program(qemu, PROGRAMS / "qemu_illegal.nul")
    if bad.returncode == 0:
        print("FAIL: illegal instruction returned success")
        print(bad.stdout, end="")
        print(bad.stderr, end="")
        return 1
    print(f"PASS: illegal instruction rejected (QEMU exit {bad.returncode})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
