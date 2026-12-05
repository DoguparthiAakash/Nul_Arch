"""NUL-P0/P1 trace-driven out-of-order cycle model.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).

This is a relative cycle model driven by synthetic traces. It is not RTL, not a
timing signoff model, and not evidence of performance, power, area, thermal,
security, or Linux behavior. Energy and power outputs are always zero because
no calibrated energy model exists.

SPEC: docs/architecture/NUL_X_PRODUCT_ARCHITECTURE.md §2, §5-§8, §12
SPEC: docs/architecture/POWER_ARCHITECTURE.md §2.2, §6
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from models.common.nulcommon import BAD_LENGTH, NOT_SUPPORTED


# ---------------------------------------------------------------------------
# Trace format (model convention; see GAP-61).
# ---------------------------------------------------------------------------

SUPPORTED_OPS = ("alu", "mul", "fp", "load", "store", "branch", "fence")
_MEMORY_OPS = ("load", "store")


class TraceError(Exception):
    """A malformed or unsupported trace, with a NUL status code."""

    def __init__(self, status: int, message: str):
        self.status = status
        self.message = message
        super().__init__(f"{status}: {message}")


@dataclass(frozen=True)
class TraceOp:
    """One dynamic instruction in the synthetic trace.

    `op` is a model event name, not an ISA encoding. Register names are opaque
    strings. `miss` applies to loads; `mispredict` applies to branches.
    """

    op: str
    dest: Optional[str] = None
    srcs: Tuple[str, ...] = ()
    addr: int = 0
    miss: bool = False
    mispredict: bool = False


def _parse_bool(text: str, line: int, field_name: str) -> bool:
    if text in ("0", "false", "False"):
        return False
    if text in ("1", "true", "True"):
        return True
    raise TraceError(BAD_LENGTH, f"line {line}: bad {field_name}={text!r}")


def validate_op(op: TraceOp) -> None:
    """Reject unsupported or internally inconsistent trace events."""
    if op.op not in SUPPORTED_OPS:
        raise TraceError(NOT_SUPPORTED, f"unsupported trace op {op.op!r}")
    if op.op in ("alu", "mul", "fp", "load"):
        if not op.dest:
            raise TraceError(BAD_LENGTH, f"{op.op} requires dest=")
    elif op.dest is not None:
        raise TraceError(BAD_LENGTH, f"{op.op} must not have dest=")
    if op.op == "fence":
        if op.srcs:
            raise TraceError(BAD_LENGTH, "fence must not have src=")
        if op.miss or op.mispredict:
            raise TraceError(BAD_LENGTH, "fence must not have miss/mispredict")
        return
    if op.op == "store":
        if not 1 <= len(op.srcs) <= 2:
            raise TraceError(BAD_LENGTH, "store requires one or two src= values")
        if op.miss or op.mispredict:
            raise TraceError(BAD_LENGTH, "store must not have miss/mispredict")
    elif op.op == "branch":
        if len(op.srcs) != 1:
            raise TraceError(BAD_LENGTH, "branch requires exactly one src= value")
        if op.miss:
            raise TraceError(BAD_LENGTH, "branch must not have miss=")
    elif op.op == "load":
        if len(op.srcs) != 1:
            raise TraceError(BAD_LENGTH, "load requires exactly one src= value")
        if op.mispredict:
            raise TraceError(BAD_LENGTH, "load must not have mispredict=")
    else:
        if not 1 <= len(op.srcs) <= 3:
            raise TraceError(
                BAD_LENGTH, f"{op.op} requires one to three src= values"
            )
        if op.miss or op.mispredict:
            raise TraceError(BAD_LENGTH, f"{op.op} must not have miss/mispredict")


def parse_trace(text: str) -> List[TraceOp]:
    """Parse the line-oriented synthetic trace format.

    Example:
        op=alu dest=r1 src=r2,r3
        op=load dest=r4 src=r5 addr=0x1000 miss=1
        op=store src=r6,r7 addr=0x2000
        op=branch src=r8 mispredict=1
        op=fence
    """
    ops: List[TraceOp] = []
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        fields: Dict[str, str] = {}
        for token in line.split():
            if "=" not in token:
                raise TraceError(
                    BAD_LENGTH, f"line {line_number}: expected key=value"
                )
            key, value = token.split("=", 1)
            if key in fields:
                raise TraceError(
                    BAD_LENGTH, f"line {line_number}: duplicate {key}="
                )
            fields[key] = value
        op_name = fields.pop("op", None)
        if op_name is None:
            raise TraceError(BAD_LENGTH, f"line {line_number}: missing op=")
        dest = fields.pop("dest", None)
        src_text = fields.pop("src", "")
        srcs = tuple(part for part in src_text.split(",") if part)
        addr_text = fields.pop("addr", "0")
        try:
            addr = int(addr_text, 0)
        except ValueError as exc:
            raise TraceError(
                BAD_LENGTH, f"line {line_number}: bad addr={addr_text!r}"
            ) from exc
        if addr < 0:
            raise TraceError(BAD_LENGTH, f"line {line_number}: negative addr")
        miss = _parse_bool(fields.pop("miss", "0"), line_number, "miss")
        mispredict = _parse_bool(
            fields.pop("mispredict", "0"), line_number, "mispredict"
        )
        if fields:
            names = ", ".join(sorted(fields))
            raise TraceError(
                NOT_SUPPORTED,
                f"line {line_number}: unsupported trace field(s): {names}",
            )
        op = TraceOp(
            op=op_name,
            dest=dest,
            srcs=srcs,
            addr=addr,
            miss=miss,
            mispredict=mispredict,
        )
        validate_op(op)
        ops.append(op)
    return ops


def load_trace(path: str) -> List[TraceOp]:
    return parse_trace(Path(path).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Profiles and configuration.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class NulPConfig:
    """Relative model parameters. Values are exploration points, not timing."""

    name: str
    width: int
    rob_size: int
    issue_width: int
    int_alus: int
    fp_pipes: int
    load_agus: int
    store_agus: int
    int_latency: int
    mul_latency: int
    fp_latency: int
    load_latency: int
    store_latency: int
    branch_latency: int
    mispredict_penalty: int
    l1_miss_latency: int
    l1i_kib: int
    l1d_kib: int
    l2_kib: int

    def __post_init__(self) -> None:
        positive = {
            "width": self.width,
            "rob_size": self.rob_size,
            "issue_width": self.issue_width,
            "int_alus": self.int_alus,
            "fp_pipes": self.fp_pipes,
            "load_agus": self.load_agus,
            "store_agus": self.store_agus,
            "int_latency": self.int_latency,
            "mul_latency": self.mul_latency,
            "fp_latency": self.fp_latency,
            "load_latency": self.load_latency,
            "store_latency": self.store_latency,
            "branch_latency": self.branch_latency,
            "l1i_kib": self.l1i_kib,
            "l1d_kib": self.l1d_kib,
            "l2_kib": self.l2_kib,
        }
        for key, value in positive.items():
            if value < 1:
                raise ValueError(f"{key} must be at least 1")
        if self.mispredict_penalty < 0:
            raise ValueError("mispredict_penalty must be non-negative")
        if self.l1_miss_latency < 0:
            raise ValueError("l1_miss_latency must be non-negative")
        if self.issue_width > self.width:
            raise ValueError("issue_width cannot exceed width")
        if self.rob_size < self.width:
            raise ValueError("rob_size must be at least width")


# Lower-bound exploration points from NUL_X_PRODUCT_ARCHITECTURE §2 and §5.
# GAP-66: the documents give ranges, not single values.
P0 = NulPConfig(
    name="P0",
    width=4,
    rob_size=128,
    issue_width=4,
    int_alus=3,
    fp_pipes=1,
    load_agus=2,
    store_agus=1,
    int_latency=1,
    mul_latency=3,
    fp_latency=4,
    load_latency=4,
    store_latency=1,
    branch_latency=1,
    mispredict_penalty=12,
    l1_miss_latency=12,
    l1i_kib=32,
    l1d_kib=32,
    l2_kib=512,
)

P1 = NulPConfig(
    name="P1",
    width=6,
    rob_size=256,
    issue_width=6,
    int_alus=4,
    fp_pipes=2,
    load_agus=3,
    store_agus=2,
    int_latency=1,
    mul_latency=3,
    fp_latency=4,
    load_latency=4,
    store_latency=1,
    branch_latency=1,
    mispredict_penalty=14,
    l1_miss_latency=12,
    l1i_kib=64,
    l1d_kib=64,
    l2_kib=1024,
)

PROFILES = {"P0": P0, "P1": P1}


def profile(name: str) -> NulPConfig:
    """Return a fresh copy of a named profile."""
    if name not in PROFILES:
        raise TraceError(NOT_SUPPORTED, f"unknown NUL-P profile {name!r}")
    return replace(PROFILES[name])


# ---------------------------------------------------------------------------
# Execution state.
# ---------------------------------------------------------------------------

@dataclass
class _Uop:
    trace_index: int
    seq: int
    op: str
    dest: Optional[str]
    srcs: Tuple[str, ...]
    addr: int
    miss: bool
    mispredict: bool
    deps: List["_Uop"] = field(default_factory=list)
    issue_cycle: int = -1
    done_cycle: int = -1
    commit_cycle: int = -1
    squashed: bool = False
    resolved: bool = False


@dataclass
class NulPResult:
    profile: str
    cycles: int
    retired: int
    ipc: float
    mispredicts: int
    flushes: int
    squashed: int
    stalls: Dict[str, int]
    energy_uJ: int = 0
    average_power_mW: int = 0

    def as_row(self) -> Dict[str, object]:
        row: Dict[str, object] = {
            "profile": self.profile,
            "cycles": self.cycles,
            "retired": self.retired,
            "ipc": f"{self.ipc:.4f}",
            "mispredicts": self.mispredicts,
            "flushes": self.flushes,
            "squashed": self.squashed,
            "energy_uJ": self.energy_uJ,
            "average_power_mW": self.average_power_mW,
        }
        for key in sorted(self.stalls):
            row[f"stall_{key}"] = self.stalls[key]
        return row


class NulP:
    """Trace-driven out-of-order model with in-order fetch and commit.

    SPEC: NUL_X_PRODUCT_ARCHITECTURE §5-§8
    """

    def __init__(self, config: Optional[NulPConfig] = None):
        self.config = config if config is not None else P0
        self._reset([])

    @classmethod
    def from_profile(cls, name: str) -> "NulP":
        return cls(profile(name))

    # -- public ------------------------------------------------------------

    def run(
        self, trace: Sequence[TraceOp], max_cycles: int = 1_000_000
    ) -> NulPResult:
        for op in trace:
            validate_op(op)
        self._reset(trace)
        if not trace:
            return self._result(0)
        cycle = 0
        while self.retired < len(self.trace):
            if cycle > max_cycles:
                raise RuntimeError(
                    f"NUL-P model exceeded {max_cycles} cycles "
                    f"(retired {self.retired}/{len(self.trace)})"
                )
            self._resolve_branches(cycle)
            self._commit(cycle)
            if self.retired == len(self.trace):
                break
            self._issue(cycle)
            self._fetch(cycle)
            cycle += 1
        return self._result(cycle)

    # -- state -------------------------------------------------------------

    def _reset(self, trace: Sequence[TraceOp]) -> None:
        self.trace = list(trace)
        self.rob: List[_Uop] = []
        self.reg_producer: Dict[str, _Uop] = {}
        self.fetch_index = 0
        self.next_seq = 0
        self.retired = 0
        self.cycles = 0
        self.mispredicts = 0
        self.flushes = 0
        self.squashed = 0
        self.fetch_resume_cycle = 0
        self.mispredicted_indices: set[int] = set()
        self.stalls = {
            "rob_full": 0,
            "fu_busy": 0,
            "dependencies": 0,
            "branch_flush": 0,
        }
        self._fu_free: Dict[str, List[int]] = {
            "alu": [0] * self.config.int_alus,
            "fp": [0] * self.config.fp_pipes,
            "load": [0] * self.config.load_agus,
            "store": [0] * self.config.store_agus,
        }

    def _result(self, cycles: int) -> NulPResult:
        ipc = (self.retired / cycles) if cycles else 0.0
        return NulPResult(
            profile=self.config.name,
            cycles=cycles,
            retired=self.retired,
            ipc=ipc,
            mispredicts=self.mispredicts,
            flushes=self.flushes,
            squashed=self.squashed,
            stalls=dict(self.stalls),
            energy_uJ=0,
            average_power_mW=0,
        )

    # -- pipeline stages ---------------------------------------------------

    def _fetch(self, cycle: int) -> None:
        if cycle < self.fetch_resume_cycle:
            self.stalls["branch_flush"] += 1
            return
        slots = self.config.rob_size - len(self.rob)
        if slots <= 0:
            self.stalls["rob_full"] += 1
            return
        available = len(self.trace) - self.fetch_index
        count = min(self.config.width, slots, available)
        for _ in range(count):
            trace_index = self.fetch_index
            spec = self.trace[trace_index]
            deps: List[_Uop] = []
            for src in spec.srcs:
                producer = self.reg_producer.get(src)
                if (
                    producer is not None
                    and not producer.squashed
                    and producer.commit_cycle < 0
                ):
                    deps.append(producer)
            uop = _Uop(
                trace_index=trace_index,
                seq=self.next_seq,
                op=spec.op,
                dest=spec.dest,
                srcs=spec.srcs,
                addr=spec.addr,
                miss=spec.miss,
                mispredict=(
                    spec.mispredict
                    and trace_index not in self.mispredicted_indices
                ),
                deps=deps,
            )
            self.next_seq += 1
            self.fetch_index += 1
            self.rob.append(uop)
            if uop.dest is not None:
                self.reg_producer[uop.dest] = uop

    def _deps_ready(self, uop: _Uop, cycle: int) -> bool:
        for dep in uop.deps:
            if dep.squashed:
                continue
            if dep.done_cycle < 0 or dep.done_cycle > cycle:
                return False
        return True

    def _fence_ready(self, uop: _Uop, cycle: int) -> bool:
        for other in self.rob:
            if other.seq >= uop.seq:
                break
            if other.squashed:
                continue
            # An older memory operation that has not issued yet is not done.
            # SPEC: NUL_X_PRODUCT_ARCHITECTURE §8; GAP-67.
            if other.op in _MEMORY_OPS and (
                other.done_cycle < 0 or other.done_cycle > cycle
            ):
                return False
        return True

    def _fu_class(self, op: str) -> str:
        if op in ("load",):
            return "load"
        if op in ("store",):
            return "store"
        if op in ("fp",):
            return "fp"
        return "alu"

    def _latency(self, uop: _Uop) -> int:
        config = self.config
        if uop.op == "alu":
            return config.int_latency
        if uop.op == "mul":
            return config.mul_latency
        if uop.op == "fp":
            return config.fp_latency
        if uop.op == "load":
            return config.load_latency + (
                config.l1_miss_latency if uop.miss else 0
            )
        if uop.op == "store":
            return config.store_latency
        if uop.op == "branch":
            return config.branch_latency
        if uop.op == "fence":
            return 1
        raise TraceError(NOT_SUPPORTED, f"unsupported trace op {uop.op!r}")

    def _pick_unit(self, fu_class: str, cycle: int) -> Optional[int]:
        for index, free_cycle in enumerate(self._fu_free[fu_class]):
            if free_cycle <= cycle:
                return index
        return None

    def _issue(self, cycle: int) -> None:
        ready = [
            uop
            for uop in self.rob
            if uop.issue_cycle < 0
            and not uop.squashed
            and self._deps_ready(uop, cycle)
        ]
        if not ready:
            if any(uop.issue_cycle < 0 for uop in self.rob):
                self.stalls["dependencies"] += 1
            return
        ready.sort(key=lambda uop: uop.seq)
        issued = 0
        for uop in ready:
            if issued >= self.config.issue_width:
                break
            if uop.op == "fence" and not self._fence_ready(uop, cycle):
                continue
            fu_class = self._fu_class(uop.op)
            unit = self._pick_unit(fu_class, cycle)
            if unit is None:
                self.stalls["fu_busy"] += 1
                continue
            self._fu_free[fu_class][unit] = cycle + 1
            uop.issue_cycle = cycle
            uop.done_cycle = cycle + max(1, self._latency(uop))
            issued += 1

    def _commit(self, cycle: int) -> None:
        committed = 0
        while self.rob and committed < self.config.width:
            uop = self.rob[0]
            if uop.squashed:
                self.rob.pop(0)
                continue
            if uop.done_cycle < 0 or uop.done_cycle > cycle:
                break
            self.rob.pop(0)
            uop.commit_cycle = cycle
            self.retired += 1
            committed += 1
            if uop.dest is not None:
                if self.reg_producer.get(uop.dest) is uop:
                    self.reg_producer.pop(uop.dest, None)

    def _resolve_branches(self, cycle: int) -> None:
        for uop in list(self.rob):
            if uop.squashed or uop.resolved:
                continue
            if uop.op != "branch":
                continue
            if uop.done_cycle < 0 or uop.done_cycle > cycle:
                continue
            uop.resolved = True
            if not uop.mispredict:
                continue
            if uop.trace_index in self.mispredicted_indices:
                continue
            self.mispredicted_indices.add(uop.trace_index)
            self.mispredicts += 1
            self.flushes += 1
            self._flush_after(uop, cycle)

    def _flush_after(self, branch: _Uop, cycle: int) -> None:
        position = None
        for index, uop in enumerate(self.rob):
            if uop is branch:
                position = index
                break
        if position is None:
            return
        removed = self.rob[position + 1 :]
        del self.rob[position + 1 :]
        for uop in removed:
            uop.squashed = True
            self.squashed += 1
        self.fetch_index = branch.trace_index + 1
        self.fetch_resume_cycle = max(
            self.fetch_resume_cycle,
            cycle + self.config.mispredict_penalty,
        )
        self.reg_producer = {}
        for uop in self.rob:
            if uop.dest is not None:
                self.reg_producer[uop.dest] = uop
