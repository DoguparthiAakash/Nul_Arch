"""Deterministic NUL-P0/P1 parameter sweep.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).

The sweep runs the relative cycle model on synthetic traces. It is not a
performance, power, area, thermal, security, or Linux result. Energy and power
columns are zero because no calibrated model exists.

SPEC: docs/architecture/NUL_X_PRODUCT_ARCHITECTURE.md §5-§8
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import replace
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from models.nulp.nulp_model import (
    P0,
    P1,
    NulP,
    NulPConfig,
    TraceOp,
)

SWEEP_SEED = 0x5EED_1000
EVIDENCE_LABEL = "Modeled (Phase 2a, pre-approval, DR-23)"

CSV_FIELDS = [
    "profile",
    "width",
    "rob_size",
    "issue_width",
    "int_alus",
    "load_agus",
    "mispredict_penalty",
    "trace",
    "cycles",
    "retired",
    "ipc",
    "mispredicts",
    "flushes",
    "squashed",
    "stall_rob_full",
    "stall_fu_busy",
    "stall_dependencies",
    "stall_branch_flush",
    "energy_uJ",
    "average_power_mW",
]


def trace_alu_independent(count: int = 64) -> List[TraceOp]:
    return [
        TraceOp("alu", dest=f"r{index}", srcs=("r0",))
        for index in range(1, count + 1)
    ]


def trace_alu_chain(count: int = 64) -> List[TraceOp]:
    ops = [TraceOp("alu", dest="r1", srcs=("r0",))]
    for index in range(2, count + 1):
        ops.append(TraceOp("alu", dest=f"r{index}", srcs=(f"r{index - 1}",)))
    return ops


def trace_memory_mix(count: int = 48) -> List[TraceOp]:
    ops: List[TraceOp] = []
    for index in range(count):
        addr = 0x1000 + (index // 2) * 8
        if index % 3 == 0:
            ops.append(
                TraceOp(
                    "load",
                    dest=f"r{index + 1}",
                    srcs=("r0",),
                    addr=addr,
                    miss=(index % 12 == 0),
                )
            )
        else:
            ops.append(TraceOp("store", srcs=("r0", f"r{index}"), addr=addr))
    return ops


def trace_branchy(count: int = 40) -> List[TraceOp]:
    ops: List[TraceOp] = []
    for index in range(count):
        if index % 8 == 0:
            ops.append(
                TraceOp(
                    "branch",
                    srcs=("r0",),
                    mispredict=(index % 16 == 0),
                )
            )
        elif index % 5 == 0:
            ops.append(TraceOp("fp", dest=f"f{index}", srcs=("f0",)))
        elif index % 3 == 0:
            ops.append(TraceOp("mul", dest=f"r{index}", srcs=("r0", "r1")))
        else:
            ops.append(TraceOp("alu", dest=f"r{index}", srcs=("r0", "r1")))
    return ops


def default_traces() -> Dict[str, List[TraceOp]]:
    return {
        "alu_independent": trace_alu_independent(),
        "alu_chain": trace_alu_chain(),
        "memory_mix": trace_memory_mix(),
        "branchy": trace_branchy(),
    }


def default_configs() -> List[NulPConfig]:
    configs: List[NulPConfig] = []
    for base, widths in ((P0, (4,)), (P1, (6, 8))):
        for width in widths:
            for rob_size in (
                (128, 192) if base.name == "P0" else (256, 512)
            ):
                for int_alus in ((3, 4) if base.name == "P0" else (4, 6)):
                    for load_agus in (2, 3):
                        for penalty in (8, 12, 16):
                            configs.append(
                                replace(
                                    base,
                                    name=f"{base.name}-w{width}-rob{rob_size}"
                                    f"-alu{int_alus}-ld{load_agus}-mp{penalty}",
                                    width=width,
                                    rob_size=rob_size,
                                    issue_width=width,
                                    int_alus=int_alus,
                                    load_agus=load_agus,
                                    mispredict_penalty=penalty,
                                )
                            )
    return configs


def _row(
    config: NulPConfig, trace_name: str, result
) -> Dict[str, object]:
    return {
        "profile": config.name,
        "width": config.width,
        "rob_size": config.rob_size,
        "issue_width": config.issue_width,
        "int_alus": config.int_alus,
        "load_agus": config.load_agus,
        "mispredict_penalty": config.mispredict_penalty,
        "trace": trace_name,
        "cycles": result.cycles,
        "retired": result.retired,
        "ipc": f"{result.ipc:.4f}",
        "mispredicts": result.mispredicts,
        "flushes": result.flushes,
        "squashed": result.squashed,
        "stall_rob_full": result.stalls["rob_full"],
        "stall_fu_busy": result.stalls["fu_busy"],
        "stall_dependencies": result.stalls["dependencies"],
        "stall_branch_flush": result.stalls["branch_flush"],
        "energy_uJ": result.energy_uJ,
        "average_power_mW": result.average_power_mW,
    }


def run_sweep(
    output_dir: str,
    *,
    configs: Optional[Sequence[NulPConfig]] = None,
    traces: Optional[Dict[str, List[TraceOp]]] = None,
) -> List[Dict[str, object]]:
    """Run the sweep and write `sweep.csv` and `SWEEP.md`."""
    chosen_configs = list(configs) if configs is not None else default_configs()
    chosen_traces = traces if traces is not None else default_traces()
    rows: List[Dict[str, object]] = []
    for config in chosen_configs:
        for trace_name, trace in chosen_traces.items():
            result = NulP(config).run(trace)
            rows.append(_row(config, trace_name, result))

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "sweep.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    markdown = _markdown(rows, chosen_configs, chosen_traces)
    (out / "SWEEP.md").write_text(markdown, encoding="utf-8")
    return rows


def _markdown(
    rows: Sequence[Dict[str, object]],
    configs: Sequence[NulPConfig],
    traces: Dict[str, List[TraceOp]],
) -> str:
    lines = [
        "# NUL-P0/P1 model sweep",
        "",
        f"**Evidence label: {EVIDENCE_LABEL}.**",
        "",
        "This is a relative cycle-model sweep on synthetic traces. It is not a",
        "performance, power, area, thermal, security, or Linux result. Energy and",
        "power columns are zero because no calibrated model exists.",
        "",
        f"- Seed: `0x{SWEEP_SEED:X}`",
        f"- Configurations: {len(configs)}",
        f"- Traces: {len(traces)}",
        f"- Rows: {len(rows)}",
        "",
        "## Trace suite",
        "",
        "| Trace | Dynamic instructions |",
        "| --- | ---: |",
    ]
    for name, trace in traces.items():
        lines.append(f"| `{name}` | {len(trace)} |")
    lines += [
        "",
        "## Relative cycle range by profile and trace",
        "",
        "| Profile | Trace | Min cycles | Max cycles | Min IPC | Max IPC |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    grouped: Dict[Tuple[str, str], List[Dict[str, object]]] = {}
    for row in rows:
        base_profile = str(row["profile"]).split("-", 1)[0]
        key = (base_profile, str(row["trace"]))
        grouped.setdefault(key, []).append(row)
    for (profile_name, trace_name), group in sorted(grouped.items()):
        cycles = [int(row["cycles"]) for row in group]
        ipcs = [float(row["ipc"]) for row in group]
        lines.append(
            f"| `{profile_name}` | `{trace_name}` | {min(cycles)} | "
            f"{max(cycles)} | {min(ipcs):.4f} | {max(ipcs):.4f} |"
        )
    lines += [
        "",
        "## Limits",
        "",
        "- No cache arrays, predictor state, TLB, coherence, or power model.",
        "- Latencies are relative model parameters, not timing or frequency.",
        "- A smaller cycle count is a model output, not a product claim.",
        "- The full per-configuration data is in `sweep.csv`.",
        "",
    ]
    return "\n".join(lines)


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        default="models/results",
        help="output directory (default: models/results)",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)
    rows = run_sweep(args.out)
    print(f"Wrote {len(rows)} rows to {args.out}/sweep.csv and SWEEP.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
