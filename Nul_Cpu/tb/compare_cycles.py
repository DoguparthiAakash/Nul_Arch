#!/usr/bin/env python3
"""Run the same NUL program on the V0 and V1 RTL models and compare cycles.

This is a functional-simulation cycle count, not a synthesis or energy
measurement. It only quantifies front-end overlap and instruction-count
effects for the supplied program.
"""
from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path


def run(binary: Path, program: Path) -> tuple[int, str]:
    result = subprocess.run(
        [str(binary), f"+program={program}"],
        capture_output=True,
        text=True,
    )
    output = result.stdout + result.stderr
    if result.returncode != 0:
        raise RuntimeError(f"{binary} failed:\n{output}")
    match = re.search(r"cycles=(\d+)", output)
    if not match:
        raise RuntimeError(f"{binary} did not report a cycle count:\n{output}")
    return int(match.group(1)), output.strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v0", required=True, type=Path)
    parser.add_argument("--v1", required=True, type=Path)
    parser.add_argument(
        "--program",
        type=Path,
        default=Path("build/nul_smoke.hex"),
    )
    args = parser.parse_args()

    v0_cycles, v0_output = run(args.v0, args.program)
    v1_cycles, v1_output = run(args.v1, args.program)
    if "PASS" not in v0_output or "PASS" not in v1_output:
        raise RuntimeError("both runs must pass before comparing cycles")

    saving = v0_cycles - v1_cycles
    percent = (100.0 * saving / v0_cycles) if v0_cycles else 0.0
    print(f"program: {args.program}")
    print(f"V0 cycles: {v0_cycles}")
    print(f"V1 cycles: {v1_cycles}")
    print(f"cycle reduction: {saving} ({percent:.1f}%)")
    print("note: simulation counts only; no synthesis, power, or thermal claim")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
