"""NUL-XE 1.0 command-processor reference model.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).
This is an executable interface model, not RTL, not a performance model, and
not evidence of power, area, thermal, security, or Linux behavior.

SPEC: docs/specifications/NUL_XE_SPEC.md
SPEC: docs/architecture/NXD1_SPEC.md §8
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from models.common.nulcommon import (
    BAD_ADDRESS,
    BAD_CLASS,
    BAD_DEPENDENCY,
    BAD_LENGTH,
    BAD_OPCODE,
    BAD_PERMISSION,
    BAD_VERSION,
    CANCELED,
    CLASS_NAMES,
    CLASS_NDB,
    CLASS_NDP,
    CLASS_NGR,
    CLASS_NMT,
    CLASS_NPR,
    CLASS_NSY,
    CLASS_NVX,
    CLASS_NMX,
    ENGINE_DMA,
    ENGINE_NUL_D,
    ENGINE_RESERVED_MASK,
    FAULT,
    FLAG_COMPLETION_IRQ,
    FLAG_ERROR_ABORT,
    FLAG_FENCE_AFTER,
    FLAG_FENCE_BEFORE,
    FLAG_NO_COMPLETION,
    FLAG_ORDERED,
    FLAG_PRIVILEGED,
    FLAG_RESERVED_MASK,
    FLAG_SECURE,
    INTERNAL,
    MEM_NULXE,
    Memory,
    MemFault,
    NO_RESOURCE,
    NOT_SUPPORTED,
    NXD1_ENGINE_MASK,
    OK,
    OPCODES,
    PERM_R,
    PERM_W,
    TIMEOUT,
    Window,
    is_power_of_two,
    serial_newer,
    status_name,
    window_check,
)
from models.nuld.nuld_model import (
    GRAPH_HEADER_SIZE,
    GRAPH_MAGIC,
    GRAPH_STATUS_CANCELED,
    GRAPH_STATUS_FAULT,
    GRAPH_STATUS_OK,
    GRAPH_VERSION,
    NODE_STATUS_DONE,
    NODE_STATUS_RUNNING,
    Graph,
    GraphAdmissionError,
    NulD,
    parse_header,
)


# ---------------------------------------------------------------------------
# NUL-XE layout. SPEC: NUL_XE_SPEC §5.1, §5.7; NXD1_SPEC §4, §8
# ---------------------------------------------------------------------------
NULXE_BASE = MEM_NULXE
CONTEXT_STRIDE = 0x1000
CONTEXT_COUNT = 4
GLOBAL_OFFSET = 0xF000
QUEUE_MAX_ENTRIES = 16
SQ_ENTRY_SIZE = 128
CQ_ENTRY_SIZE = 32
DESCRIPTOR_SIZE = 128
DESCRIPTOR_ALIGN = 128
COMPLETION_SIZE = 32
GRAPH_STATUS_SIZE = 32
ENERGY_SNAPSHOT_SIZE = 32
NXD1_QUEUE_ENTRIES = 16
NXD1_CONTEXT_COUNT = 4

# Per-context register offsets. SPEC: NUL_XE_SPEC §5.7.2
CTRL = 0x000
STATUS = 0x004
ERROR_STATUS = 0x008
ERROR_INFO = 0x00C
SQ_BASE_LO = 0x010
SQ_BASE_HI = 0x014
SQ_SIZE = 0x018
SQ_HEAD = 0x01C
SQ_TAIL = 0x020
CQ_BASE_LO = 0x024
CQ_BASE_HI = 0x028
CQ_SIZE = 0x02C
CQ_HEAD = 0x030
CQ_TAIL = 0x034
CQ_CTRL = 0x038
CQ_STATUS = 0x03C
IRQ_STATUS = 0x040
IRQ_ENABLE = 0x044
TIMEOUT_MS = 0x048
SEQUENCE = 0x04C
INFLIGHT_COUNT = 0x050
WINDOW0 = 0x060
WINDOW1 = 0x080
WINDOW2 = 0x0A0
WINDOW3 = 0x0C0
ASID = 0x0E0
SEC_DOMAIN = 0x0E4
PRIVILEGE = 0x0E8
ENGINE_MASK = 0x0EC
CONTEXT_ID = 0x0F0
CAPABILITIES = 0x0F4
ACTIVE_GRAPH_COUNT = 0x0F8
CONTEXT_RESERVED_FC = 0x0FC

# Global register offsets. SPEC: NUL_XE_SPEC §5.7.1
G_VERSION = 0xF000
G_CAPABILITIES0 = 0xF004
G_CAPABILITIES1 = 0xF008
G_CAPABILITIES2 = 0xF00C
G_CONTEXT_COUNT = 0xF010
G_QUEUE_MAX_ENTRIES = 0xF014
G_GLOBAL_CTRL = 0xF018
G_GLOBAL_STATUS = 0xF01C
G_GLOBAL_IRQ_STATUS = 0xF020
G_GLOBAL_IRQ_ENABLE = 0xF024
G_GLOBAL_ERROR_STATUS = 0xF028
G_GLOBAL_ERROR_INFO = 0xF02C
G_COUNTER_CONTROL = 0xF030
G_DESCRIPTOR_COUNT_LO = 0xF040
G_DESCRIPTOR_COUNT_HI = 0xF044
G_COMPLETION_COUNT_LO = 0xF048
G_COMPLETION_COUNT_HI = 0xF04C
G_ERROR_COUNT_LO = 0xF050
G_ERROR_COUNT_HI = 0xF054

# CTRL bits. SPEC: NUL_XE_SPEC §5.7.2
CTRL_ENABLE = 1 << 0
CTRL_COMPLETION_IRQ = 1 << 1
CTRL_ERROR_IRQ = 1 << 2
CTRL_ABORT_ON_ERROR = 1 << 3
CTRL_RESET_QUEUES = 1 << 4
CTRL_VALID_MASK = 0x1F

# STATUS state values. SPEC: NUL_XE_SPEC §5.7.2, §5.7.3
STATE_DISABLED = 0
STATE_IDLE = 1
STATE_BUSY = 2
STATE_STALLED = 3
STATE_FAULT = 4

# ERROR_STATUS bits. SPEC: NUL_XE_SPEC §5.7.2
ERR_BAD_CONFIG = 1 << 0
ERR_QUEUE_FULL = 1 << 1
ERR_BAD_DESCRIPTOR = 1 << 2
ERR_ADDRESS = 1 << 3
ERR_PERMISSION = 1 << 4
ERR_DEPENDENCY = 1 << 5
ERR_TIMEOUT = 1 << 6
ERR_ENGINE_FAULT = 1 << 7
ERR_INTERNAL = 1 << 8
ERR_STALLED = 1 << 9
ERROR_VALID_MASK = 0x3FF

# IRQ bits. SPEC: NUL_XE_SPEC §5.6
IRQ_COMPLETION = 1 << 0
IRQ_ERROR = 1 << 1
IRQ_THRESHOLD = 1 << 2
IRQ_VALID_MASK = 0x7

# Window register sub-offsets. SPEC: NUL_XE_SPEC §5.7.2
W_BASE_LO = 0x00
W_BASE_HI = 0x04
W_LIMIT_LO = 0x08
W_LIMIT_HI = 0x0C
W_PERMISSIONS = 0x10
W_ENABLE = 0x14

# Class/opcode values used by the NXD-1 subset. SPEC: NUL_XE_SPEC §4.4
NGR_CREATE = 0x01
NGR_DESTROY = 0x02
NGR_QUERY = 0x03
NDP_LAUNCH = 0x01
NDP_CANCEL = 0x02
NDP_QUERY = 0x03
NDP_SIGNAL = 0x04
NMT_COPY = 0x01
NMT_FILL = 0x02
NMT_PREFETCH = 0x03
NMT_FENCE = 0x04
NPR_SET_BUDGET = 0x01
NPR_QUERY_ENERGY = 0x02
NPR_MODE_REQUEST = 0x03
NSY_FENCE = 0x01
NSY_BARRIER = 0x02
NSY_SEM_POST = 0x03
NSY_SEM_WAIT = 0x04
NSY_EVENT_SIGNAL = 0x05
NDB_MARKER = 0x01
NDB_TIMESTAMP = 0x02
NDB_COUNTER_READ = 0x03

# Classes implemented by the NXD-1 target. SPEC: NXD1_SPEC §8. NXD1_SPEC is
# the more specific target definition; NUL_XE_SPEC §4.4 names the classes but
# not the exact NXD-1 opcode subset. NDP SIGNAL and NMT PREFETCH are outside
# the NXD-1 subset and return NOT_SUPPORTED; GAP-44 records the conflict.
NXD1_SUPPORTED = {
    (CLASS_NDP, NDP_LAUNCH),
    (CLASS_NDP, NDP_CANCEL),
    (CLASS_NDP, NDP_QUERY),
    (CLASS_NMT, NMT_COPY),
    (CLASS_NMT, NMT_FILL),
    (CLASS_NMT, NMT_FENCE),
    (CLASS_NPR, NPR_QUERY_ENERGY),
    (CLASS_NSY, NSY_FENCE),
    (CLASS_NSY, NSY_BARRIER),
    (CLASS_NSY, NSY_EVENT_SIGNAL),
    (CLASS_NDB, NDB_MARKER),
    (CLASS_NDB, NDB_TIMESTAMP),
}

NXD1_CLASS_MASK = 0xF2  # NDP, NMT, NPR, NSY, NDB
NXD1_CAPABILITIES2 = 0b1001  # range checker + descriptor-boundary preemption
NXD1_VERSION = 0x0001

# Completion-record engine identifiers. The spec does not normatively map
# these to the descriptor engine-mask bit positions; the model uses the
# NUL-D engine-class values 2 (NUL-D PE) and 5 (DMA). GAP-46.
ENGINE_ID_COMMAND = 0
ENGINE_ID_NUL_D = 2
ENGINE_ID_DMA = 5

FAULT_STATUS_MASK = (
    ERR_BAD_DESCRIPTOR
    | ERR_ADDRESS
    | ERR_PERMISSION
    | ERR_DEPENDENCY
    | ERR_TIMEOUT
    | ERR_ENGINE_FAULT
    | ERR_INTERNAL
)


class RegisterError(Exception):
    """A register access returned SLVERR. SPEC: NUL_XE_SPEC §5.7."""

    def __init__(self, addr: int, reason: str = "SLVERR"):
        self.addr = addr
        self.reason = reason
        super().__init__(f"register 0x{addr:08x}: {reason}")


def _get(data: bytes, offset: int, width: int) -> int:
    return int.from_bytes(data[offset : offset + width], "little")


def _put(buf: bytearray, offset: int, width: int, value: int) -> None:
    mask = (1 << (width * 8)) - 1
    buf[offset : offset + width] = (int(value) & mask).to_bytes(width, "little")


# ---------------------------------------------------------------------------
# Descriptor. SPEC: NUL_XE_SPEC §4.1, §4.2
# ---------------------------------------------------------------------------


@dataclass
class Descriptor:
    version_major: int = 0
    version_minor: int = 0
    class_id: int = 0
    opcode: int = 0
    flags: int = 0
    descriptor_len: int = DESCRIPTOR_SIZE
    descriptor_id: int = 0
    context_id: int = 0
    graph_id: int = 0
    stream_id: int = 0
    priority: int = 0
    qos: int = 0
    sequence: int = 0
    completion_slot: int = 0
    src0_addr: int = 0
    src1_addr: int = 0
    dst0_addr: int = 0
    dst1_addr: int = 0
    dim0: int = 0
    dim1: int = 0
    dim2: int = 0
    dim3: int = 0
    stride0: int = 0
    stride1: int = 0
    stride2: int = 0
    stride3: int = 0
    elem_type: int = 0
    precision: int = 0
    layout: int = 0
    rank: int = 0
    reduction: int = 0
    activation: int = 0
    reserved_66: int = 0
    dep_list_addr: int = 0
    dep_count: int = 0
    engine_mask: int = 0
    fence_flags: int = 0
    security_domain: int = 0
    energy_budget_uJ: int = 0
    deadline_ms: int = 0
    power_hint: int = 0
    dvfs_class: int = 0
    privilege: int = 0
    reserved_7f: int = 0

    def serialize(self) -> bytes:
        buf = bytearray(DESCRIPTOR_SIZE)
        _put(buf, 0x00, 1, self.version_major)
        _put(buf, 0x01, 1, self.version_minor)
        _put(buf, 0x02, 1, self.class_id)
        _put(buf, 0x03, 1, self.opcode)
        _put(buf, 0x04, 2, self.flags)
        _put(buf, 0x06, 2, self.descriptor_len)
        _put(buf, 0x08, 8, self.descriptor_id)
        _put(buf, 0x10, 2, self.context_id)
        _put(buf, 0x12, 4, self.graph_id)
        _put(buf, 0x16, 2, self.stream_id)
        _put(buf, 0x18, 1, self.priority)
        _put(buf, 0x19, 1, self.qos)
        _put(buf, 0x1A, 4, self.sequence)
        _put(buf, 0x1E, 2, self.completion_slot)
        _put(buf, 0x20, 8, self.src0_addr)
        _put(buf, 0x28, 8, self.src1_addr)
        _put(buf, 0x30, 8, self.dst0_addr)
        _put(buf, 0x38, 8, self.dst1_addr)
        _put(buf, 0x40, 4, self.dim0)
        _put(buf, 0x44, 4, self.dim1)
        _put(buf, 0x48, 4, self.dim2)
        _put(buf, 0x4C, 4, self.dim3)
        _put(buf, 0x50, 4, self.stride0)
        _put(buf, 0x54, 4, self.stride1)
        _put(buf, 0x58, 4, self.stride2)
        _put(buf, 0x5C, 4, self.stride3)
        _put(buf, 0x60, 1, self.elem_type)
        _put(buf, 0x61, 1, self.precision)
        _put(buf, 0x62, 1, self.layout)
        _put(buf, 0x63, 1, self.rank)
        _put(buf, 0x64, 1, self.reduction)
        _put(buf, 0x65, 1, self.activation)
        _put(buf, 0x66, 2, self.reserved_66)
        _put(buf, 0x68, 8, self.dep_list_addr)
        _put(buf, 0x70, 2, self.dep_count)
        _put(buf, 0x72, 4, self.engine_mask)
        _put(buf, 0x76, 1, self.fence_flags)
        _put(buf, 0x77, 1, self.security_domain)
        _put(buf, 0x78, 2, self.energy_budget_uJ)
        _put(buf, 0x7A, 2, self.deadline_ms)
        _put(buf, 0x7C, 1, self.power_hint)
        _put(buf, 0x7D, 1, self.dvfs_class)
        _put(buf, 0x7E, 1, self.privilege)
        _put(buf, 0x7F, 1, self.reserved_7f)
        return bytes(buf)

    @classmethod
    def parse_bytes(cls, data: bytes) -> "Descriptor":
        if len(data) != DESCRIPTOR_SIZE:
            raise ValueError("descriptor must be exactly 128 bytes")
        return cls(
            version_major=_get(data, 0x00, 1),
            version_minor=_get(data, 0x01, 1),
            class_id=_get(data, 0x02, 1),
            opcode=_get(data, 0x03, 1),
            flags=_get(data, 0x04, 2),
            descriptor_len=_get(data, 0x06, 2),
            descriptor_id=_get(data, 0x08, 8),
            context_id=_get(data, 0x10, 2),
            graph_id=_get(data, 0x12, 4),
            stream_id=_get(data, 0x16, 2),
            priority=_get(data, 0x18, 1),
            qos=_get(data, 0x19, 1),
            sequence=_get(data, 0x1A, 4),
            completion_slot=_get(data, 0x1E, 2),
            src0_addr=_get(data, 0x20, 8),
            src1_addr=_get(data, 0x28, 8),
            dst0_addr=_get(data, 0x30, 8),
            dst1_addr=_get(data, 0x38, 8),
            dim0=_get(data, 0x40, 4),
            dim1=_get(data, 0x44, 4),
            dim2=_get(data, 0x48, 4),
            dim3=_get(data, 0x4C, 4),
            stride0=_get(data, 0x50, 4),
            stride1=_get(data, 0x54, 4),
            stride2=_get(data, 0x58, 4),
            stride3=_get(data, 0x5C, 4),
            elem_type=_get(data, 0x60, 1),
            precision=_get(data, 0x61, 1),
            layout=_get(data, 0x62, 1),
            rank=_get(data, 0x63, 1),
            reduction=_get(data, 0x64, 1),
            activation=_get(data, 0x65, 1),
            reserved_66=_get(data, 0x66, 2),
            dep_list_addr=_get(data, 0x68, 8),
            dep_count=_get(data, 0x70, 2),
            engine_mask=_get(data, 0x72, 4),
            fence_flags=_get(data, 0x76, 1),
            security_domain=_get(data, 0x77, 1),
            energy_budget_uJ=_get(data, 0x78, 2),
            deadline_ms=_get(data, 0x7A, 2),
            power_hint=_get(data, 0x7C, 1),
            dvfs_class=_get(data, 0x7D, 1),
            privilege=_get(data, 0x7E, 1),
            reserved_7f=_get(data, 0x7F, 1),
        )

    @classmethod
    def parse(cls, mem: Memory, addr: int) -> "Descriptor":
        return cls.parse_bytes(mem.read(addr, DESCRIPTOR_SIZE))


# ---------------------------------------------------------------------------
# Completion, graph status, and energy records.
# SPEC: NUL_XE_SPEC §6, §6.2
# ---------------------------------------------------------------------------


@dataclass
class Completion:
    descriptor_id: int = 0
    sequence: int = 0
    status: int = OK
    engine_id: int = 0
    flags: int = 0
    timestamp: int = 0
    fault_code: int = 0
    fault_info: int = 0
    bytes_done: int = 0

    def serialize(self) -> bytes:
        buf = bytearray(COMPLETION_SIZE)
        _put(buf, 0x00, 8, self.descriptor_id)
        _put(buf, 0x08, 4, self.sequence)
        _put(buf, 0x0C, 2, self.status)
        _put(buf, 0x0E, 1, self.engine_id)
        _put(buf, 0x0F, 1, self.flags)
        _put(buf, 0x10, 8, self.timestamp)
        _put(buf, 0x18, 2, self.fault_code)
        _put(buf, 0x1A, 2, self.fault_info)
        _put(buf, 0x1C, 4, self.bytes_done)
        return bytes(buf)


def parse_completion(mem: Memory, addr: int) -> Completion:
    data = mem.read(addr, COMPLETION_SIZE)
    return Completion(
        descriptor_id=_get(data, 0x00, 8),
        sequence=_get(data, 0x08, 4),
        status=_get(data, 0x0C, 2),
        engine_id=_get(data, 0x0E, 1),
        flags=_get(data, 0x0F, 1),
        timestamp=_get(data, 0x10, 8),
        fault_code=_get(data, 0x18, 2),
        fault_info=_get(data, 0x1A, 2),
        bytes_done=_get(data, 0x1C, 4),
    )


def graph_status_bytes(
    graph_id: int,
    state: int,
    completed_nodes: int,
    total_nodes: int,
    cycles: int,
) -> bytes:
    buf = bytearray(GRAPH_STATUS_SIZE)
    _put(buf, 0x00, 4, graph_id)
    _put(buf, 0x04, 2, state)
    _put(buf, 0x06, 2, 0)
    _put(buf, 0x08, 4, completed_nodes)
    _put(buf, 0x0C, 4, total_nodes)
    _put(buf, 0x10, 8, cycles)
    _put(buf, 0x18, 4, 0)  # energy_uJ must not be fabricated
    return bytes(buf)


def energy_snapshot_bytes(cycles: int, timestamp: int) -> bytes:
    buf = bytearray(ENERGY_SNAPSHOT_SIZE)
    _put(buf, 0x00, 4, 0)  # energy_uJ
    _put(buf, 0x04, 4, 0)  # average_power_mW
    _put(buf, 0x08, 8, cycles)
    _put(buf, 0x10, 8, timestamp)
    return bytes(buf)


# ---------------------------------------------------------------------------
# Runtime state
# ---------------------------------------------------------------------------


@dataclass
class DescriptorState:
    descriptor_id: int
    sequence: int
    accepted: bool
    completed: bool = False
    status: int = OK


@dataclass
class InFlight:
    descriptor: Descriptor
    slot: int
    accepted_tick: int
    order: int
    state: str = "QUEUED"  # QUEUED, WAITING_BARRIER, RUNNING, DONE
    graph: Optional[Graph] = None
    engine_id: int = 0
    dep_ids: List[int] = field(default_factory=list)
    bytes_done: int = 0
    fault_code: int = 0
    fault_info: int = 0
    finished: bool = False


@dataclass
class CompletionJob:
    descriptor: Descriptor
    status: int
    engine_id: int = 0
    bytes_done: int = 0
    fault_code: int = 0
    fault_info: int = 0
    inflight: Optional[InFlight] = None


@dataclass
class ActiveGraph:
    graph: Graph
    inflight: InFlight


@dataclass
class Barrier:
    barrier_id: int
    count: int
    waiting: List[InFlight] = field(default_factory=list)


@dataclass
class FieldUse:
    src0: bool = False
    src1: bool = False
    dst0: bool = False
    dst1: bool = False
    dims: Tuple[bool, bool, bool, bool] = (False, False, False, False)
    strides: Tuple[bool, bool, bool, bool] = (False, False, False, False)
    elem_type: bool = False
    precision: bool = False
    layout: bool = False
    rank: bool = False
    reduction: bool = False
    activation: bool = False


class Context:
    """One NUL-XE context: queues, windows, isolation, and in-flight work.

    SPEC: NUL_XE_SPEC §7
    """

    def __init__(self, index: int, memory: Memory, owner: "NulXe"):
        self.index = index
        self.memory = memory
        self.owner = owner
        self.ctrl = 0
        self.error_status = 0
        self.error_info = 0
        self.sq_base = 0
        self.sq_size = 0
        self.sq_head = 0
        self.sq_tail = 0
        self.cq_base = 0
        self.cq_size = 0
        self.cq_head = 0
        self.cq_tail = 0
        self.cq_ctrl = 0
        self.irq_status = 0
        self.irq_enable = 0
        self.timeout_ms = 0
        self.sequence = 0xFFFF_FFFF
        self.asid = 0
        self.sec_domain = 0
        self.privilege = 0
        self.engine_mask = 0
        # [base_lo, base_hi, limit_lo, limit_hi, permissions, enable]
        self.window_regs = [[0, 0, 0, 0, 0, 0] for _ in range(4)]
        self.pending_hi: Dict[object, int] = {}

        self.queued: List[InFlight] = []
        self.inflight: Dict[int, InFlight] = {}
        self.descriptor_index: Dict[int, DescriptorState] = {}
        self.active_graphs: Dict[int, ActiveGraph] = {}
        self.graphs: Dict[int, Graph] = {}
        self.barriers: Dict[int, Barrier] = {}
        self.events: Dict[Tuple[int, int], int] = {}
        self.markers: List[Tuple[int, int, bytes]] = []
        self.pending_records: List[CompletionJob] = []
        self.pending_finish: List[InFlight] = []
        self.stalled = False
        self.stall_since: Optional[int] = None
        self.order_counter = 0

    # -- derived state -----------------------------------------------------

    @property
    def enabled(self) -> bool:
        return bool(self.ctrl & CTRL_ENABLE)

    @property
    def is_secure(self) -> bool:
        # Context 0 is firmware; PRIVILEGE=3 and a non-zero security domain
        # are the explicit secure markers. GAP-45.
        return self.index == 0 or self.privilege == 3 or self.sec_domain != 0

    @property
    def inflight_count(self) -> int:
        return len(self.inflight)

    @property
    def active_graph_count(self) -> int:
        return len(self.active_graphs)

    def cq_occupancy(self) -> int:
        if self.cq_size <= 0:
            return 0
        return (self.cq_tail - self.cq_head) & 0xFFFF_FFFF

    def cq_full(self) -> bool:
        return self.cq_size > 0 and self.cq_occupancy() >= self.cq_size

    def status_value(self) -> int:
        if not self.enabled:
            state = STATE_DISABLED
        elif self.error_status & FAULT_STATUS_MASK:
            state = STATE_FAULT
        elif self.stalled:
            state = STATE_STALLED
        elif self.inflight_count or self.active_graph_count:
            state = STATE_BUSY
        else:
            state = STATE_IDLE
        flags = 0
        if state != STATE_DISABLED:
            flags |= 1 << 0  # enabled
        if state == STATE_BUSY:
            flags |= 1 << 1
        if state == STATE_IDLE:
            flags |= 1 << 2
        if state == STATE_STALLED:
            flags |= 1 << 3
        if state == STATE_FAULT:
            flags |= 1 << 4
        return (state << 5) | flags

    def windows(self) -> List[Window]:
        result: List[Window] = []
        for index, raw in enumerate(self.window_regs):
            base_lo, base_hi, limit_lo, limit_hi, perms, enable = raw
            if not (enable & 1):
                continue
            base = (base_hi << 32) | base_lo
            limit = (limit_hi << 32) | limit_lo
            if base >= limit:
                continue
            result.append(Window(base, limit, perms & 0x1F, True, index))
        return result

    def check_range(self, addr: int, n: int, perm: int) -> int:
        """Return OK, BAD_ADDRESS, or BAD_PERMISSION for a context range."""
        if addr < 0 or n < 0 or addr > 0xFFFF_FFFF:
            return BAD_ADDRESS
        if n > 0 and addr + n > 0x1_0000_0000:
            return BAD_ADDRESS
        wins = self.windows()
        if window_check(wins, addr, n, perm):
            return OK
        if window_check(wins, addr, n, 0):
            return BAD_PERMISSION
        return BAD_ADDRESS

    def ring_ranges(self) -> List[Tuple[int, int]]:
        ranges: List[Tuple[int, int]] = []
        if self.sq_size > 0:
            ranges.append((self.sq_base, self.sq_size * SQ_ENTRY_SIZE))
        if self.cq_size > 0:
            ranges.append((self.cq_base, self.cq_size * CQ_ENTRY_SIZE))
        return ranges

    def reset_queues(self) -> None:
        self.sq_head = 0
        self.sq_tail = 0
        self.cq_head = 0
        self.cq_tail = 0
        self.sequence = 0xFFFF_FFFF
        self.pending_records.clear()
        self.pending_finish.clear()
        self.barriers.clear()
        self.events.clear()
        self.stalled = False
        self.stall_since = None

    def next_order(self) -> int:
        self.order_counter += 1
        return self.order_counter


@dataclass
class Candidate:
    descriptor: Descriptor
    slot: int
    desc_addr: int
    status: int = OK
    graph: Optional[Graph] = None
    dep_ids: List[int] = field(default_factory=list)


class NulXe:
    """NUL-XE 1.0 command processor.

    The model owns the 64 KiB register block, four contexts, the SQ/CQ rings in
    shared memory, and a deterministic virtual clock. One tick is one abstract
    millisecond for watchdog purposes; this is not a timing claim (GAP-11).

    SPEC: NUL_XE_SPEC §5, §7, §12
    """

    def __init__(
        self,
        memory: Memory,
        nuld: Optional[NulD] = None,
        *,
        context_count: int = NXD1_CONTEXT_COUNT,
        queue_entries: int = NXD1_QUEUE_ENTRIES,
    ):
        if context_count < 1 or context_count > 8:
            raise ValueError("context_count must be 1..8")
        if queue_entries < 16 or queue_entries > 4096:
            raise ValueError("queue_entries must be 16..4096")
        if not is_power_of_two(queue_entries):
            raise ValueError("queue_entries must be a power of two")
        self.memory = memory
        self.nuld = nuld
        self.queue_entries = queue_entries
        self.contexts = [Context(i, memory, self) for i in range(context_count)]
        self.tick_count = 0

        self.global_ctrl = 0
        self.global_irq_status = 0
        self.global_irq_enable = 0
        self.global_error_status = 0
        self.global_error_info = 0
        self.counter_control = 0
        self.descriptor_count = 0
        self.completion_count = 0
        self.error_count = 0

    # -- register bus ------------------------------------------------------

    def read(self, addr: int, *, priv: int = 2, debug: bool = False) -> int:
        off = addr - NULXE_BASE
        if off < 0 or off >= 0x1_0000:
            raise RegisterError(addr, "outside NUL-XE block")
        if GLOBAL_OFFSET <= off < GLOBAL_OFFSET + 0x100:
            if not (priv >= 2 or debug):
                raise RegisterError(addr, "global registers require M-mode")
            return self._global_read(off, addr)
        if 0 <= off < CONTEXT_COUNT * CONTEXT_STRIDE:
            index, reg = divmod(off, CONTEXT_STRIDE)
            if index >= len(self.contexts):
                raise RegisterError(addr, "context not implemented")
            self._check_context_access(index, reg, False, priv, debug)
            return self._ctx_read(self.contexts[index], reg, addr)
        raise RegisterError(addr, "reserved NUL-XE offset")

    def write(
        self, addr: int, value: int, *, priv: int = 2, debug: bool = False
    ) -> None:
        off = addr - NULXE_BASE
        if off < 0 or off >= 0x1_0000:
            raise RegisterError(addr, "outside NUL-XE block")
        if GLOBAL_OFFSET <= off < GLOBAL_OFFSET + 0x100:
            if debug:
                raise RegisterError(addr, "debug agent may not program global control")
            if priv < 2:
                raise RegisterError(addr, "global registers require M-mode")
            self._global_write(off, value & 0xFFFF_FFFF, addr)
            return
        if 0 <= off < CONTEXT_COUNT * CONTEXT_STRIDE:
            index, reg = divmod(off, CONTEXT_STRIDE)
            if index >= len(self.contexts):
                raise RegisterError(addr, "context not implemented")
            self._check_context_access(index, reg, True, priv, debug)
            self._ctx_write(self.contexts[index], reg, value & 0xFFFF_FFFF, addr)
            return
        raise RegisterError(addr, "reserved NUL-XE offset")

    def _check_context_access(
        self, index: int, reg: int, write: bool, priv: int, debug: bool
    ) -> None:
        if debug:
            if write:
                raise RegisterError(
                    NULXE_BASE + index * CONTEXT_STRIDE + reg,
                    "debug agent is read-only",
                )
            return
        if index == 0:
            if priv < 2:
                raise RegisterError(
                    NULXE_BASE + reg, "context 0 is firmware-only"
                )
            return
        ctx = self.contexts[index]
        if priv == 0:
            # A userspace doorbell mapping, if provided, exposes only SQ_TAIL.
            if write and reg == SQ_TAIL:
                return
            raise RegisterError(
                NULXE_BASE + index * CONTEXT_STRIDE + reg,
                "userspace may only write SQ_TAIL",
            )
        if ctx.is_secure and priv < 2:
            raise RegisterError(
                NULXE_BASE + index * CONTEXT_STRIDE + reg,
                "secure context requires M-mode",
            )

    # -- global registers --------------------------------------------------

    def _global_read(self, off: int, addr: int) -> int:
        if off == G_VERSION:
            return NXD1_VERSION
        if off == G_CAPABILITIES0:
            return NXD1_CLASS_MASK
        if off == G_CAPABILITIES1:
            return NXD1_ENGINE_MASK
        if off == G_CAPABILITIES2:
            return NXD1_CAPABILITIES2
        if off == G_CONTEXT_COUNT:
            return len(self.contexts)
        if off == G_QUEUE_MAX_ENTRIES:
            return self.queue_entries
        if off == G_GLOBAL_CTRL:
            return self.global_ctrl
        if off == G_GLOBAL_STATUS:
            busy = any(
                c.inflight_count or c.active_graph_count for c in self.contexts
            )
            fault = bool(self.global_error_status) or any(
                c.error_status & FAULT_STATUS_MASK for c in self.contexts
            )
            return 1 | (2 if busy else 0) | (4 if fault else 0)
        if off == G_GLOBAL_IRQ_STATUS:
            return (self.global_irq_status & ~1) | self._context_error_summary()
        if off == G_GLOBAL_IRQ_ENABLE:
            return self.global_irq_enable
        if off == G_GLOBAL_ERROR_STATUS:
            return self.global_error_status
        if off == G_GLOBAL_ERROR_INFO:
            return self.global_error_info
        if off == G_COUNTER_CONTROL:
            return self.counter_control
        if off == G_DESCRIPTOR_COUNT_LO:
            return self.descriptor_count & 0xFFFF_FFFF
        if off == G_DESCRIPTOR_COUNT_HI:
            return (self.descriptor_count >> 32) & 0xFFFF_FFFF
        if off == G_COMPLETION_COUNT_LO:
            return self.completion_count & 0xFFFF_FFFF
        if off == G_COMPLETION_COUNT_HI:
            return (self.completion_count >> 32) & 0xFFFF_FFFF
        if off == G_ERROR_COUNT_LO:
            return self.error_count & 0xFFFF_FFFF
        if off == G_ERROR_COUNT_HI:
            return (self.error_count >> 32) & 0xFFFF_FFFF
        raise RegisterError(addr, "reserved global offset")

    def _global_write(self, off: int, value: int, addr: int) -> None:
        if off == G_GLOBAL_CTRL:
            self.global_ctrl = value & 0x3
            return
        if off == G_GLOBAL_IRQ_STATUS:
            self.global_irq_status &= ~(value & 0x3)
            return
        if off == G_GLOBAL_IRQ_ENABLE:
            self.global_irq_enable = value & 0x3
            return
        if off == G_GLOBAL_ERROR_STATUS:
            self.global_error_status &= ~(value & 0x7)
            return
        if off == G_COUNTER_CONTROL:
            if value & 0x2:
                self.descriptor_count = 0
                self.completion_count = 0
                self.error_count = 0
            self.counter_control = value & 0x1
            return
        raise RegisterError(addr, "register is read-only or reserved")

    def _context_error_summary(self) -> int:
        for ctx in self.contexts:
            if (ctx.irq_status & ctx.irq_enable & IRQ_ERROR) != 0:
                return 1
        return 0

    def _refresh_global_irq(self) -> None:
        # Bit 0 is a level summary of context error IRQs; bit 1 is sticky fatal.
        # It is recomputed on read; no stored state is needed for bit 0.
        if self._context_error_summary():
            self.global_irq_status |= 1
        else:
            self.global_irq_status &= ~1

    # -- per-context registers --------------------------------------------

    def _ctx_read(self, ctx: Context, reg: int, addr: int) -> int:
        if WINDOW0 <= reg < WINDOW0 + 4 * 0x20:
            widx, sub = divmod(reg - WINDOW0, 0x20)
            return self._window_read(ctx, widx, sub, addr)
        if reg == CTRL:
            return ctx.ctrl
        if reg == STATUS:
            return ctx.status_value()
        if reg == ERROR_STATUS:
            return ctx.error_status
        if reg == ERROR_INFO:
            return ctx.error_info
        if reg == SQ_BASE_LO:
            return ctx.sq_base & 0xFFFF_FFFF
        if reg == SQ_BASE_HI:
            return (ctx.sq_base >> 32) & 0xFFFF_FFFF
        if reg == SQ_SIZE:
            return ctx.sq_size
        if reg == SQ_HEAD:
            return ctx.sq_head
        if reg == SQ_TAIL:
            return ctx.sq_tail
        if reg == CQ_BASE_LO:
            return ctx.cq_base & 0xFFFF_FFFF
        if reg == CQ_BASE_HI:
            return (ctx.cq_base >> 32) & 0xFFFF_FFFF
        if reg == CQ_SIZE:
            return ctx.cq_size
        if reg == CQ_HEAD:
            return ctx.cq_head
        if reg == CQ_TAIL:
            return ctx.cq_tail
        if reg == CQ_CTRL:
            return ctx.cq_ctrl
        if reg == CQ_STATUS:
            occupancy = ctx.cq_occupancy()
            full = 1 if ctx.cq_full() else 0
            empty = 1 if occupancy == 0 else 0
            return occupancy | (full << 16) | (empty << 17)
        if reg == IRQ_STATUS:
            return ctx.irq_status
        if reg == IRQ_ENABLE:
            return ctx.irq_enable
        if reg == TIMEOUT_MS:
            return ctx.timeout_ms
        if reg == SEQUENCE:
            return ctx.sequence
        if reg == INFLIGHT_COUNT:
            return ctx.inflight_count
        if reg == ASID:
            return ctx.asid
        if reg == SEC_DOMAIN:
            return ctx.sec_domain
        if reg == PRIVILEGE:
            return ctx.privilege
        if reg == ENGINE_MASK:
            return ctx.engine_mask
        if reg == CONTEXT_ID:
            return ctx.index
        if reg == CAPABILITIES:
            return NXD1_CLASS_MASK
        if reg == ACTIVE_GRAPH_COUNT:
            return ctx.active_graph_count
        if reg == CONTEXT_RESERVED_FC:
            return 0
        raise RegisterError(addr, "reserved context offset")

    def _ctx_write(self, ctx: Context, reg: int, value: int, addr: int) -> None:
        if WINDOW0 <= reg < WINDOW0 + 4 * 0x20:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            widx, sub = divmod(reg - WINDOW0, 0x20)
            self._window_write(ctx, widx, sub, value, addr)
            return

        if reg == CTRL:
            self._write_ctrl(ctx, value)
            return
        if reg in (
            STATUS,
            ERROR_INFO,
            SQ_HEAD,
            CQ_TAIL,
            SEQUENCE,
            INFLIGHT_COUNT,
            CONTEXT_ID,
            CAPABILITIES,
            ACTIVE_GRAPH_COUNT,
        ):
            raise RegisterError(addr, "register is read-only")
        if reg == ERROR_STATUS:
            ctx.error_status &= ~(value & ERROR_VALID_MASK)
            return
        if reg == SQ_BASE_HI:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.pending_hi[("sq_base",)] = value
            return
        if reg == SQ_BASE_LO:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            hi = ctx.pending_hi.pop(
                ("sq_base",), (ctx.sq_base >> 32) & 0xFFFF_FFFF
            )
            candidate = (hi << 32) | value
            if hi != 0 or candidate % 128 != 0:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.sq_base = candidate
            return
        if reg == SQ_SIZE:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            if not is_power_of_two(value) or not (
                16 <= value <= self.queue_entries
            ):
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.sq_size = value
            return
        if reg == SQ_TAIL:
            self._doorbell(ctx, value)
            return
        if reg == CQ_BASE_HI:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.pending_hi[("cq_base",)] = value
            return
        if reg == CQ_BASE_LO:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            hi = ctx.pending_hi.pop(
                ("cq_base",), (ctx.cq_base >> 32) & 0xFFFF_FFFF
            )
            candidate = (hi << 32) | value
            if hi != 0 or candidate % 32 != 0:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.cq_base = candidate
            return
        if reg == CQ_SIZE:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            if not is_power_of_two(value) or not (
                16 <= value <= self.queue_entries
            ):
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.cq_size = value
            return
        if reg == CQ_HEAD:
            advance = (value - ctx.cq_head) & 0xFFFF_FFFF
            remaining = (ctx.cq_tail - value) & 0xFFFF_FFFF
            if advance > ctx.cq_size or remaining > ctx.cq_size:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.cq_head = value
            return
        if reg == CQ_CTRL:
            ctx.cq_ctrl = value & 0x1_FFFF
            return
        if reg == IRQ_STATUS:
            ctx.irq_status &= ~(value & IRQ_VALID_MASK)
            self._refresh_global_irq()
            return
        if reg == IRQ_ENABLE:
            ctx.irq_enable = value & IRQ_VALID_MASK
            self._refresh_global_irq()
            return
        if reg == TIMEOUT_MS:
            ctx.timeout_ms = value
            return
        if reg == ASID:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.asid = value
            return
        if reg == SEC_DOMAIN:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            if value > 0xFF:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.sec_domain = value
            return
        if reg == PRIVILEGE:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            if value > 3:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.privilege = value
            return
        if reg == ENGINE_MASK:
            if ctx.enabled:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            if value & ~0x7F:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.engine_mask = value
            return
        if reg == CONTEXT_RESERVED_FC:
            raise RegisterError(addr, "reserved context offset")
        raise RegisterError(addr, "reserved context offset")

    def _write_ctrl(self, ctx: Context, value: int) -> None:
        value &= CTRL_VALID_MASK
        was_enabled = ctx.enabled
        new_enable = value & CTRL_ENABLE

        # Queue reset is legal only while disabled and idle. An illegal reset
        # request is fail-closed and leaves CTRL unchanged.
        if value & CTRL_RESET_QUEUES:
            if (
                was_enabled
                or new_enable
                or ctx.inflight_count
                or ctx.active_graph_count
            ):
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            ctx.reset_queues()
            value &= ~CTRL_RESET_QUEUES

        if was_enabled and (value & 0x0E) != (ctx.ctrl & 0x0E):
            # CTRL bits other than ENABLE are disabled-only.
            self._set_error(ctx, ERR_BAD_CONFIG)
            value = (value & CTRL_ENABLE) | (ctx.ctrl & 0x0E)

        ctx.ctrl = value
        if new_enable and not was_enabled:
            if not self._validate_queue_setup(ctx):
                ctx.ctrl &= ~CTRL_ENABLE
                self._set_error(ctx, ERR_BAD_CONFIG)

    def _window_read(self, ctx: Context, widx: int, sub: int, addr: int) -> int:
        raw = ctx.window_regs[widx]
        if sub == W_BASE_LO:
            return raw[0]
        if sub == W_BASE_HI:
            return raw[1]
        if sub == W_LIMIT_LO:
            return raw[2]
        if sub == W_LIMIT_HI:
            return raw[3]
        if sub == W_PERMISSIONS:
            return raw[4]
        if sub == W_ENABLE:
            return raw[5]
        if 0x18 <= sub < 0x20:
            return 0
        raise RegisterError(addr, "reserved window offset")

    def _window_write(
        self, ctx: Context, widx: int, sub: int, value: int, addr: int
    ) -> None:
        raw = ctx.window_regs[widx]
        if sub == W_BASE_HI:
            ctx.pending_hi[("wbase", widx)] = value
            return
        if sub == W_BASE_LO:
            hi = ctx.pending_hi.pop(("wbase", widx), raw[1])
            if hi != 0 or value % 0x1000 != 0:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            raw[0] = value
            raw[1] = 0
            return
        if sub == W_LIMIT_HI:
            ctx.pending_hi[("wlimit", widx)] = value
            return
        if sub == W_LIMIT_LO:
            hi = ctx.pending_hi.pop(("wlimit", widx), raw[3])
            if hi != 0 or value % 0x1000 != 0:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            raw[2] = value
            raw[3] = 0
            return
        if sub == W_PERMISSIONS:
            if value & ~0x1F:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            raw[4] = value
            return
        if sub == W_ENABLE:
            enable = value & 1
            base = (raw[1] << 32) | raw[0]
            limit = (raw[3] << 32) | raw[2]
            if enable and limit <= base:
                self._set_error(ctx, ERR_BAD_CONFIG)
                return
            raw[5] = enable
            return
        if 0x18 <= sub < 0x20:
            return  # reserved bits read zero and ignore writes
        raise RegisterError(addr, "reserved window offset")

    def _validate_queue_setup(self, ctx: Context) -> bool:
        if ctx.sq_size != self.queue_entries or ctx.cq_size != self.queue_entries:
            return False
        if ctx.sq_base % 128 != 0 or ctx.cq_base % 32 != 0:
            return False
        sq_len = ctx.sq_size * SQ_ENTRY_SIZE
        cq_len = ctx.cq_size * CQ_ENTRY_SIZE
        if ctx.sq_base + sq_len > 0x1_0000_0000:
            return False
        if ctx.cq_base + cq_len > 0x1_0000_0000:
            return False
        if ctx.check_range(ctx.sq_base, sq_len, PERM_R | PERM_W) != OK:
            return False
        if ctx.check_range(ctx.cq_base, cq_len, PERM_R | PERM_W) != OK:
            return False
        if ctx.sq_base < ctx.cq_base + cq_len and ctx.cq_base < ctx.sq_base + sq_len:
            return False
        return True

    # -- error and counter helpers ----------------------------------------

    def _set_error(
        self, ctx: Context, bit: int, status: int = 0, detail: int = 0
    ) -> None:
        ctx.error_status |= bit & ERROR_VALID_MASK
        ctx.error_info = ((detail & 0xFFFF) << 16) | (status & 0xFFFF)
        if ctx.ctrl & CTRL_ERROR_IRQ and ctx.irq_enable & IRQ_ERROR:
            ctx.irq_status |= IRQ_ERROR
        self._refresh_global_irq()

    def _inc_descriptor_count(self) -> None:
        if self.counter_control & 1:
            self.descriptor_count = (self.descriptor_count + 1) & 0xFFFF_FFFF_FFFF_FFFF

    def _inc_completion_count(self) -> None:
        if self.counter_control & 1:
            self.completion_count = (
                self.completion_count + 1
            ) & 0xFFFF_FFFF_FFFF_FFFF

    def _inc_error_count(self) -> None:
        if self.counter_control & 1:
            self.error_count = (self.error_count + 1) & 0xFFFF_FFFF_FFFF_FFFF


    # -- submission and validation ----------------------------------------

    def _doorbell(self, ctx: Context, new_tail: int) -> None:
        """Accept or reject a producer tail write. SPEC: §5.3, §5.5."""
        if (
            not (self.global_ctrl & 1)
            or (self.global_ctrl & 2)
            or not ctx.enabled
        ):
            self._set_error(ctx, ERR_BAD_CONFIG)
            return
        if ctx.sq_size == 0 or ctx.cq_size == 0:
            self._set_error(ctx, ERR_BAD_CONFIG)
            return
        head = ctx.sq_head
        distance = (new_tail - head) & 0xFFFF_FFFF
        current = (ctx.sq_tail - head) & 0xFFFF_FFFF
        if distance > ctx.sq_size or distance < current:
            self._set_error(ctx, ERR_QUEUE_FULL)
            return
        if distance == current:
            return  # idempotent tail write
        count = distance - current
        candidates: List[Candidate] = []
        for i in range(count):
            index = (ctx.sq_tail + i) & 0xFFFF_FFFF
            desc_addr = ctx.sq_base + (index % ctx.sq_size) * SQ_ENTRY_SIZE
            try:
                data = self.memory.read(desc_addr, DESCRIPTOR_SIZE)
                desc = Descriptor.parse_bytes(data)
            except (MemFault, ValueError):
                desc = Descriptor()
                candidates.append(
                    Candidate(desc, index, desc_addr, BAD_ADDRESS)
                )
                continue
            status, graph = self._validate_descriptor(ctx, desc, desc_addr)
            candidates.append(Candidate(desc, index, desc_addr, status, graph))
        self._process_batch(ctx, candidates)
        ctx.sq_head = new_tail
        ctx.sq_tail = new_tail

    def _validate_descriptor(
        self, ctx: Context, desc: Descriptor, desc_addr: int
    ) -> Tuple[int, Optional[Graph]]:
        """Validate a descriptor in the order of §12.

        Sequence is checked in submission order by _process_batch, after the
        per-descriptor checks, because serial comparison needs the batch.
        """
        # 1. version and descriptor length.
        if desc.version_major != 1:
            return BAD_VERSION, None
        if desc.version_minor > 0:
            return BAD_VERSION, None
        if desc.descriptor_len != DESCRIPTOR_SIZE:
            return BAD_LENGTH, None

        # 2. class and opcode.
        if desc.class_id not in CLASS_NAMES:
            return BAD_CLASS, None
        if desc.opcode not in OPCODES.get(desc.class_id, {}):
            return BAD_OPCODE, None
        if (desc.class_id, desc.opcode) not in NXD1_SUPPORTED:
            return NOT_SUPPORTED, None
        status = self._check_field_values(desc)
        if status != OK:
            return status, None

        # 3. context and graph identity.
        if desc.context_id != ctx.index:
            return BAD_PERMISSION, None
        if (desc.class_id, desc.opcode) == (CLASS_NDP, NDP_LAUNCH):
            if desc.graph_id == 0:
                return BAD_DEPENDENCY, None
            if desc.graph_id in ctx.active_graphs:
                return BAD_DEPENDENCY, None

        # 4. addresses and lengths against windows.
        specs = self._address_specs(desc)
        for addr, length, _perm, _align in specs:
            if not self._contains(ctx, addr, length):
                return BAD_ADDRESS, None
        if desc.dep_count:
            if desc.dep_list_addr == 0:
                return BAD_ADDRESS, None
            if not self._contains(
                ctx, desc.dep_list_addr, desc.dep_count * 8
            ):
                return BAD_ADDRESS, None

        # 5. alignment, overflow, and queue-ring exclusion.
        for addr, length, _perm, align in specs:
            if addr > 0xFFFF_FFFF or length > 0xFFFF_FFFF:
                return BAD_ADDRESS, None
            if addr + length > 0x1_0000_0000:
                return BAD_ADDRESS, None
            if align and addr % align != 0:
                return BAD_ADDRESS, None
            if self._overlaps_ring(ctx, addr, length):
                return BAD_ADDRESS, None
        if desc.dep_count:
            if desc.dep_count > 64:
                return BAD_LENGTH, None
            if desc.dep_list_addr % 8 != 0:
                return BAD_ADDRESS, None
            if self._overlaps_ring(
                ctx, desc.dep_list_addr, desc.dep_count * 8
            ):
                return BAD_ADDRESS, None
            if self._ranges_overlap(
                desc.dep_list_addr, desc.dep_count * 8, desc_addr, DESCRIPTOR_SIZE
            ):
                return BAD_ADDRESS, None

        # 6. permissions, privilege, and security domain.
        for addr, length, perm, _align in specs:
            if not self._permits(ctx, addr, length, perm):
                return BAD_PERMISSION, None
        if desc.dep_count and not self._permits(
            ctx, desc.dep_list_addr, desc.dep_count * 8, PERM_R
        ):
            return BAD_PERMISSION, None
        if desc.privilege > 3:
            return BAD_PERMISSION, None
        if desc.privilege > ctx.privilege:
            return BAD_PERMISSION, None
        if (desc.flags & FLAG_PRIVILEGED) and ctx.privilege < 1:
            return BAD_PERMISSION, None
        if (desc.flags & FLAG_SECURE) and not ctx.is_secure:
            return BAD_PERMISSION, None
        if desc.security_domain != ctx.sec_domain:
            return BAD_PERMISSION, None

        # 7. engine mask.
        if desc.engine_mask & ENGINE_RESERVED_MASK:
            return BAD_PERMISSION, None
        if desc.engine_mask & ~ctx.engine_mask:
            return BAD_PERMISSION, None
        if desc.engine_mask & ~NXD1_ENGINE_MASK:
            return NO_RESOURCE, None
        if desc.class_id == CLASS_NMT and desc.opcode in (
            NMT_COPY,
            NMT_FILL,
            NMT_PREFETCH,
        ):
            if desc.engine_mask and not (desc.engine_mask & ENGINE_DMA):
                return BAD_PERMISSION, None
        if (desc.class_id, desc.opcode) == (CLASS_NDP, NDP_LAUNCH):
            if desc.engine_mask and not (desc.engine_mask & ENGINE_NUL_D):
                return BAD_PERMISSION, None

        # 8. dependency list format and target graph validation. Existence,
        # duplicate IDs, and cycles are checked by _process_batch.
        graph: Optional[Graph] = None
        if (desc.class_id, desc.opcode) == (CLASS_NDP, NDP_LAUNCH):
            status, graph = self._check_graph(ctx, desc)
            if status != OK:
                return status, None

        # 9. queue slot and completion_slot.
        if desc.completion_slot != 0:
            return BAD_LENGTH, None
        if (desc.flags & FLAG_NO_COMPLETION) and (
            desc.flags & FLAG_COMPLETION_IRQ
        ):
            return BAD_LENGTH, None

        # 10. reserved bits and unused fields.
        # NUL_XE_SPEC §10 assigns BAD_VERSION to a non-zero reserved field in
        # v1.0. Out-of-range non-reserved enum fields remain format errors.
        if desc.flags & FLAG_RESERVED_MASK:
            return BAD_VERSION, None
        if desc.reserved_66 != 0 or desc.reserved_7f != 0:
            return BAD_VERSION, None
        if desc.qos > 3 or desc.power_hint > 3 or desc.dvfs_class > 3:
            return BAD_LENGTH, None
        if desc.fence_flags & ~0x0F:
            return BAD_LENGTH, None
        status = self._check_unused_fields(desc)
        if status != OK:
            return status, None
        return OK, graph

    def _field_use(self, desc: Descriptor) -> FieldUse:
        c, o = desc.class_id, desc.opcode
        if c == CLASS_NDP:
            if o == NDP_LAUNCH:
                return FieldUse(src0=True)
            if o == NDP_QUERY:
                return FieldUse(dst0=True)
            if o == NDP_SIGNAL:
                return FieldUse(dims=(True, False, False, False))
        if c == CLASS_NMT:
            if o == NMT_COPY:
                return FieldUse(
                    src0=True,
                    dst0=True,
                    dims=(True, False, False, False),
                    elem_type=True,
                )
            if o == NMT_FILL:
                return FieldUse(
                    src0=True, dst0=True, dims=(True, False, False, False)
                )
            if o == NMT_PREFETCH:
                return FieldUse(src0=True, dims=(True, False, False, False))
        if c == CLASS_NPR and o == NPR_QUERY_ENERGY:
            return FieldUse(dst0=True)
        if c == CLASS_NSY:
            if o == NSY_BARRIER:
                return FieldUse(dims=(True, True, False, False))
            if o == NSY_EVENT_SIGNAL:
                return FieldUse(src0=True, dims=(True, False, False, False))
        if c == CLASS_NDB:
            if o == NDB_MARKER:
                return FieldUse(src0=True, dims=(True, False, False, False))
            if o == NDB_TIMESTAMP:
                return FieldUse(dst0=True)
        return FieldUse()

    def _check_field_values(self, desc: Descriptor) -> int:
        """Opcode-specific scalar constraints. Part of §12 step 2."""
        if (desc.class_id, desc.opcode) == (CLASS_NMT, NMT_COPY):
            if desc.elem_type not in (0, 1):
                return BAD_LENGTH
        if (desc.class_id, desc.opcode) == (CLASS_NSY, NSY_BARRIER):
            if desc.dim1 == 0:
                return BAD_LENGTH
        return OK

    def _check_unused_fields(self, desc: Descriptor) -> int:
        """Unused address, dimension, stride, and scalar fields must be zero."""
        use = self._field_use(desc)
        address_fields = (
            (use.src0, desc.src0_addr),
            (use.src1, desc.src1_addr),
            (use.dst0, desc.dst0_addr),
            (use.dst1, desc.dst1_addr),
        )
        for used, value in address_fields:
            if not used and value != 0:
                return BAD_LENGTH
        for i in range(4):
            if not use.dims[i] and getattr(desc, f"dim{i}") != 0:
                return BAD_LENGTH
            if not use.strides[i] and getattr(desc, f"stride{i}") != 0:
                return BAD_LENGTH
        scalar_fields = (
            (use.elem_type, desc.elem_type),
            (use.precision, desc.precision),
            (use.layout, desc.layout),
            (use.rank, desc.rank),
            (use.reduction, desc.reduction),
            (use.activation, desc.activation),
        )
        for used, value in scalar_fields:
            if not used and value != 0:
                return BAD_LENGTH
        return OK

    def _address_specs(
        self, desc: Descriptor
    ) -> List[Tuple[int, int, int, int]]:
        c, o = desc.class_id, desc.opcode
        if (c, o) == (CLASS_NDP, NDP_LAUNCH):
            return [(desc.src0_addr, GRAPH_HEADER_SIZE, PERM_R, 64)]
        if (c, o) == (CLASS_NDP, NDP_QUERY):
            return [(desc.dst0_addr, GRAPH_STATUS_SIZE, PERM_W, 32)]
        if (c, o) == (CLASS_NMT, NMT_COPY):
            return [
                (desc.src0_addr, desc.dim0, PERM_R, 0),
                (desc.dst0_addr, desc.dim0, PERM_W, 0),
            ]
        if (c, o) == (CLASS_NMT, NMT_FILL):
            return [(desc.dst0_addr, desc.dim0, PERM_W, 0)]
        if (c, o) == (CLASS_NMT, NMT_PREFETCH):
            return [(desc.src0_addr, desc.dim0, PERM_R, 0)]
        if (c, o) == (CLASS_NPR, NPR_QUERY_ENERGY):
            return [(desc.dst0_addr, ENERGY_SNAPSHOT_SIZE, PERM_W, 32)]
        if (c, o) == (CLASS_NSY, NSY_EVENT_SIGNAL):
            return [(desc.src0_addr, 8, PERM_W, 8)]
        if (c, o) == (CLASS_NDB, NDB_MARKER):
            return [(desc.src0_addr, desc.dim0, PERM_R, 0)]
        if (c, o) == (CLASS_NDB, NDB_TIMESTAMP):
            return [(desc.dst0_addr, 8, PERM_W, 8)]
        return []

    def _check_address(
        self, ctx: Context, addr: int, length: int, perm: int, align: int
    ) -> int:
        if addr > 0xFFFF_FFFF or length > 0xFFFF_FFFF:
            return BAD_ADDRESS
        if addr + length > 0x1_0000_0000:
            return BAD_ADDRESS
        if align and addr % align != 0:
            return BAD_ADDRESS
        if not self._contains(ctx, addr, length):
            return BAD_ADDRESS
        if not self._permits(ctx, addr, length, perm):
            return BAD_PERMISSION
        if self._overlaps_ring(ctx, addr, length):
            return BAD_ADDRESS
        return OK

    def _contains(self, ctx: Context, addr: int, length: int) -> bool:
        if addr < 0 or length < 0 or addr > 0xFFFF_FFFF:
            return False
        return window_check(ctx.windows(), addr, length, 0)

    def _permits(self, ctx: Context, addr: int, length: int, perm: int) -> bool:
        if addr < 0 or length < 0 or addr > 0xFFFF_FFFF:
            return False
        return window_check(ctx.windows(), addr, length, perm)

    def _overlaps_ring(self, ctx: Context, addr: int, length: int) -> bool:
        if length == 0:
            return False
        for base, size in ctx.ring_ranges():
            if addr < base + size and base < addr + length:
                return True
        return False

    @staticmethod
    def _ranges_overlap(a: int, an: int, b: int, bn: int) -> bool:
        if an == 0 or bn == 0:
            return False
        return a < b + bn and b < a + an

    def _check_graph(
        self, ctx: Context, desc: Descriptor
    ) -> Tuple[int, Optional[Graph]]:
        if self.nuld is None:
            return NOT_SUPPORTED, None
        if desc.graph_id == 0:
            return BAD_DEPENDENCY, None
        if desc.graph_id in ctx.active_graphs:
            return BAD_DEPENDENCY, None
        try:
            header = parse_header(self.memory, desc.src0_addr)
        except MemFault:
            return BAD_ADDRESS, None
        if header.graph_id != desc.graph_id:
            return BAD_DEPENDENCY, None
        if header.context_id != ctx.index:
            return BAD_DEPENDENCY, None
        if (
            header.magic != GRAPH_MAGIC
            or header.version != GRAPH_VERSION
            or header.header_size != GRAPH_HEADER_SIZE
        ):
            return BAD_LENGTH, None
        try:
            ranges = self.nuld.graph_memory_ranges(desc.src0_addr)
        except GraphAdmissionError as exc:
            return exc.status, None
        except MemFault:
            return BAD_ADDRESS, None
        for addr, length, perm in ranges:
            status = ctx.check_range(addr, length, perm)
            if status != OK:
                return status, None
            if self._overlaps_ring(ctx, addr, length):
                return BAD_ADDRESS, None
        error_abort = bool(desc.flags & FLAG_ERROR_ABORT) or bool(
            ctx.ctrl & CTRL_ABORT_ON_ERROR
        )
        try:
            graph = self.nuld.admit(
                desc.src0_addr,
                error_abort=error_abort,
                expected_graph_id=desc.graph_id,
                expected_context_id=ctx.index,
            )
        except GraphAdmissionError as exc:
            return exc.status, None
        return OK, graph

    # -- batch acceptance and dependency resolution ----------------------

    def _process_batch(self, ctx: Context, candidates: List[Candidate]) -> None:
        last_seq = ctx.sequence
        for cand in candidates:
            if cand.status != OK:
                continue
            if not serial_newer(cand.descriptor.sequence, last_seq):
                cand.status = BAD_DEPENDENCY
            else:
                last_seq = cand.descriptor.sequence

        seen = set(ctx.descriptor_index.keys())
        batch_ids: Dict[int, Candidate] = {}
        for cand in candidates:
            if cand.status != OK:
                continue
            did = cand.descriptor.descriptor_id
            if did in seen:
                cand.status = BAD_DEPENDENCY
            else:
                seen.add(did)
                batch_ids[did] = cand

        for cand in candidates:
            if cand.status != OK or cand.descriptor.dep_count == 0:
                continue
            try:
                data = self.memory.read(
                    cand.descriptor.dep_list_addr,
                    cand.descriptor.dep_count * 8,
                )
            except MemFault:
                cand.status = BAD_ADDRESS
                continue
            deps = [
                int.from_bytes(data[i * 8 : (i + 1) * 8], "little")
                for i in range(cand.descriptor.dep_count)
            ]
            cand.dep_ids = deps
            known = set(ctx.descriptor_index.keys()) | set(batch_ids.keys())
            if any(dep not in known for dep in deps):
                cand.status = BAD_DEPENDENCY
            elif cand.descriptor.descriptor_id in deps:
                cand.status = BAD_DEPENDENCY

        graph: Dict[int, List[int]] = {}
        for did, cand in batch_ids.items():
            if cand.status == OK:
                graph[did] = [d for d in cand.dep_ids if d in batch_ids]

        cycle: set = set()
        done: set = set()

        def visit(node: int, path: List[int]) -> None:
            if node in path:
                cycle.update(path[path.index(node) :])
                return
            if node in done:
                return
            for dep in graph.get(node, []):
                visit(dep, path + [node])
            done.add(node)

        for did in list(graph):
            visit(did, [])
        for did in cycle:
            batch_ids[did].status = BAD_DEPENDENCY

        changed = True
        while changed:
            changed = False
            for did, cand in batch_ids.items():
                if cand.status != OK:
                    continue
                for dep in cand.dep_ids:
                    dep_cand = batch_ids.get(dep)
                    if dep_cand is not None and dep_cand.status != OK:
                        cand.status = BAD_DEPENDENCY
                        changed = True
                        break

        for cand in candidates:
            if cand.status != OK:
                self._reject(ctx, cand.descriptor, cand.status)
                continue
            did = cand.descriptor.descriptor_id
            if did in ctx.descriptor_index:
                self._reject(ctx, cand.descriptor, BAD_DEPENDENCY)
                continue
            inf = InFlight(
                descriptor=cand.descriptor,
                slot=cand.slot,
                accepted_tick=self.tick_count,
                order=ctx.next_order(),
                graph=cand.graph,
                dep_ids=list(cand.dep_ids),
            )
            ctx.queued.append(inf)
            ctx.inflight[did] = inf
            ctx.descriptor_index[did] = DescriptorState(
                did, cand.descriptor.sequence, True
            )
            ctx.sequence = cand.descriptor.sequence
            if cand.graph is not None:
                ctx.graphs[cand.descriptor.graph_id] = cand.graph
            self._inc_descriptor_count()

    def _reject(self, ctx: Context, desc: Descriptor, status: int) -> None:
        if desc.descriptor_id not in ctx.descriptor_index:
            ctx.descriptor_index[desc.descriptor_id] = DescriptorState(
                desc.descriptor_id, desc.sequence, False, True, status
            )
        self._publish(
            ctx, CompletionJob(desc, status, engine_id=0, fault_code=0)
        )

    # -- completion publishing --------------------------------------------

    def _status_error_bit(self, status: int) -> int:
        if status == BAD_VERSION:
            return ERR_BAD_CONFIG
        if status in (BAD_CLASS, BAD_OPCODE, BAD_LENGTH):
            return ERR_BAD_DESCRIPTOR
        if status == BAD_ADDRESS:
            return ERR_ADDRESS
        if status == BAD_PERMISSION:
            return ERR_PERMISSION
        if status == BAD_DEPENDENCY:
            return ERR_DEPENDENCY
        if status == TIMEOUT:
            return ERR_TIMEOUT
        if status == FAULT:
            return ERR_ENGINE_FAULT
        if status == INTERNAL:
            return ERR_INTERNAL
        if status == NO_RESOURCE:
            return ERR_BAD_CONFIG
        return 0

    def _publish(self, ctx: Context, job: CompletionJob) -> bool:
        desc = job.descriptor
        if job.status == OK and (desc.flags & FLAG_NO_COMPLETION):
            self._finalize_job(ctx, job)
            return True
        if ctx.cq_full():
            ctx.pending_records.append(job)
            if ctx.stall_since is None:
                ctx.stall_since = self.tick_count
            return False
        record = Completion(
            descriptor_id=desc.descriptor_id,
            sequence=desc.sequence,
            status=job.status,
            engine_id=job.engine_id,
            flags=0,
            timestamp=self.tick_count,
            fault_code=job.fault_code,
            fault_info=job.fault_info,
            bytes_done=job.bytes_done,
        )
        addr = ctx.cq_base + (ctx.cq_tail % ctx.cq_size) * CQ_ENTRY_SIZE
        try:
            self.memory.write(addr, COMPLETION_SIZE, record.serialize())
        except MemFault:
            self.global_error_status |= 1 << 1
            self.global_error_info = addr & 0xFFFF_FFFF
            ctx.error_status |= ERR_INTERNAL
            return False
        ctx.cq_tail = (ctx.cq_tail + 1) & 0xFFFF_FFFF
        self._inc_completion_count()
        if job.status not in (OK, CANCELED):
            self._inc_error_count()
            self._set_error(
                ctx,
                self._status_error_bit(job.status),
                job.status,
                job.fault_info,
            )
        elif job.status == OK:
            if (
                (desc.flags & FLAG_COMPLETION_IRQ)
                and (ctx.ctrl & CTRL_COMPLETION_IRQ)
                and (ctx.irq_enable & IRQ_COMPLETION)
            ):
                ctx.irq_status |= IRQ_COMPLETION
        if (
            (ctx.cq_ctrl & 0x1_0000)
            and ctx.cq_occupancy() >= (ctx.cq_ctrl & 0xFFFF)
            and (ctx.irq_enable & IRQ_THRESHOLD)
        ):
            ctx.irq_status |= IRQ_THRESHOLD
        self._finalize_job(ctx, job)
        return True

    def _finalize_job(self, ctx: Context, job: CompletionJob) -> None:
        inf = job.inflight
        if inf is not None:
            inf.finished = True
            if inf.state == "WAITING_BARRIER":
                barrier = ctx.barriers.get(inf.descriptor.dim0)
                if barrier is not None and inf in barrier.waiting:
                    barrier.waiting.remove(inf)
            inf.state = "DONE"
            ctx.inflight.pop(inf.descriptor.descriptor_id, None)
            if inf in ctx.queued:
                ctx.queued.remove(inf)
            if inf in ctx.pending_finish:
                ctx.pending_finish.remove(inf)
            if inf.graph is not None:
                ctx.active_graphs.pop(inf.descriptor.graph_id, None)
        state = ctx.descriptor_index.get(job.descriptor.descriptor_id)
        if state is not None:
            state.completed = True
            state.status = job.status
        if job.status not in (OK, CANCELED):
            self._abort_stream(ctx, job.descriptor)

    def _abort_stream(self, ctx: Context, desc: Descriptor) -> None:
        if not (
            (desc.flags & FLAG_ERROR_ABORT)
            or (ctx.ctrl & CTRL_ABORT_ON_ERROR)
        ):
            return
        if (desc.class_id, desc.opcode) == (CLASS_NDP, NDP_LAUNCH):
            graph = ctx.graphs.get(desc.graph_id)
            if graph is not None and not graph.done and self.nuld is not None:
                self.nuld.cancel(graph)
                self._drain_canceled(graph)
        for other in list(ctx.inflight.values()):
            if other.finished:
                continue
            same_graph = (
                desc.graph_id != 0
                and other.descriptor.graph_id == desc.graph_id
            )
            same_stream = (
                desc.stream_id != 0
                and other.descriptor.stream_id == desc.stream_id
            )
            if same_graph or same_stream:
                self._finish(ctx, other, CANCELED, engine_id=other.engine_id)


    # -- execution ---------------------------------------------------------

    def _step_graphs(self, ctx: Context, ms: int) -> None:
        if self.nuld is None:
            return
        for gid, active in list(ctx.active_graphs.items()):
            if active.graph.done:
                self._finish_graph(ctx, active)
                continue
            for _ in range(ms):
                if active.graph.done:
                    break
                self.nuld.step(active.graph, 1)
            if active.graph.done:
                self._finish_graph(ctx, active)

    def _finish_graph(self, ctx: Context, active: ActiveGraph) -> None:
        gid = active.inflight.descriptor.graph_id
        ctx.active_graphs.pop(gid, None)
        if active.inflight.finished:
            return
        status = {
            GRAPH_STATUS_OK: OK,
            GRAPH_STATUS_FAULT: FAULT,
            GRAPH_STATUS_CANCELED: CANCELED,
        }.get(active.graph.status, INTERNAL)
        self._finish(
            ctx, active.inflight, status, engine_id=ENGINE_ID_NUL_D
        )

    def _check_timeouts(self, ctx: Context) -> None:
        if ctx.timeout_ms <= 0:
            return
        for inf in list(ctx.inflight.values()):
            if inf.finished:
                continue
            limit = ctx.timeout_ms
            if inf.descriptor.deadline_ms > 0:
                limit = min(limit, inf.descriptor.deadline_ms)
            if self.tick_count - inf.accepted_tick < limit:
                continue
            if (
                inf.graph is not None
                and not inf.graph.done
                and self.nuld is not None
            ):
                self.nuld.cancel(inf.graph)
                self._drain_canceled(inf.graph)
            ctx.active_graphs.pop(inf.descriptor.graph_id, None)
            self._finish(
                ctx,
                inf,
                TIMEOUT,
                engine_id=inf.engine_id,
                fault_code=1,
            )

    def _drain_canceled(self, graph: Graph) -> None:
        """Let in-flight nodes reach a safe point and write the CANCELED record.

        SPEC: DATAFLOW_ARCHITECTURE §6.3 steps 3-5.
        """
        if graph.done or self.nuld is None:
            return
        running = [
            n for n in graph.nodes.values() if n.status == NODE_STATUS_RUNNING
        ]
        remaining = max(
            (n.finish_tick - graph.cycles for n in running), default=0
        )
        for _ in range(max(1, remaining + 2)):
            if graph.done:
                break
            self.nuld.step(graph, 1)

    def _dispatch(self, ctx: Context) -> None:
        if not (self.global_ctrl & 1) or not ctx.enabled:
            return
        ready = [
            inf
            for inf in ctx.queued
            if not inf.finished and inf.state == "QUEUED"
        ]
        ready.sort(key=lambda i: (-i.descriptor.priority, i.order))
        for inf in ready:
            if inf.finished or inf.state != "QUEUED":
                continue
            if not self._dependencies_ready(ctx, inf):
                continue
            if self._ordered_blocked(ctx, inf):
                continue
            inf.state = "DISPATCHING"
            self._dispatch_one(ctx, inf)

    def _dependencies_ready(self, ctx: Context, inf: InFlight) -> bool:
        for dep in inf.dep_ids:
            state = ctx.descriptor_index.get(dep)
            if state is None:
                return False
            # SPEC: NUL_XE_SPEC §4.7 — eligible only when all dependencies
            # have completed successfully. Acceptance alone is not completion.
            if not state.completed:
                return False
            if state.status != OK:
                self._finish(
                    ctx,
                    inf,
                    FAULT,
                    engine_id=inf.engine_id,
                    fault_code=1,
                    fault_info=dep & 0xFFFF,
                )
                return False
        return True

    def _ordered_blocked(self, ctx: Context, inf: InFlight) -> bool:
        if not (inf.descriptor.flags & FLAG_ORDERED):
            return False
        for other in ctx.inflight.values():
            if other is inf or other.finished:
                continue
            if other.descriptor.graph_id != inf.descriptor.graph_id:
                continue
            if other.descriptor.stream_id != inf.descriptor.stream_id:
                continue
            if not (other.descriptor.flags & FLAG_ORDERED):
                continue
            if serial_newer(
                inf.descriptor.sequence, other.descriptor.sequence
            ):
                return True
        return False

    def _dispatch_one(self, ctx: Context, inf: InFlight) -> None:
        desc = inf.descriptor
        c, o = desc.class_id, desc.opcode
        try:
            if (c, o) == (CLASS_NDP, NDP_LAUNCH):
                graph = inf.graph
                if graph is None:
                    self._finish(ctx, inf, INTERNAL, engine_id=ENGINE_ID_NUL_D)
                    return
                if graph.done:
                    status = {
                        GRAPH_STATUS_OK: OK,
                        GRAPH_STATUS_FAULT: FAULT,
                        GRAPH_STATUS_CANCELED: CANCELED,
                    }.get(graph.status, INTERNAL)
                    self._finish(ctx, inf, status, engine_id=ENGINE_ID_NUL_D)
                    return
                self.nuld.start(graph)
                ctx.active_graphs[desc.graph_id] = ActiveGraph(graph, inf)
                inf.state = "RUNNING"
                inf.engine_id = ENGINE_ID_NUL_D
                return

            if (c, o) == (CLASS_NDP, NDP_CANCEL):
                graph = ctx.graphs.get(desc.graph_id)
                if (
                    graph is not None
                    and not graph.done
                    and self.nuld is not None
                ):
                    self.nuld.cancel(graph)
                    self._drain_canceled(graph)
                self._finish(ctx, inf, OK, engine_id=ENGINE_ID_NUL_D)
                return

            if (c, o) == (CLASS_NDP, NDP_QUERY):
                state, completed, total, cycles = self._graph_status(
                    ctx, desc.graph_id
                )
                self.memory.write(
                    desc.dst0_addr,
                    GRAPH_STATUS_SIZE,
                    graph_status_bytes(
                        desc.graph_id, state, completed, total, cycles
                    ),
                )
                self._finish(ctx, inf, OK, engine_id=ENGINE_ID_NUL_D)
                return

            if (c, o) == (CLASS_NDP, NDP_SIGNAL):
                ctx.events[(desc.graph_id, desc.stream_id)] = desc.dim0
                self._finish(ctx, inf, OK, engine_id=ENGINE_ID_NUL_D)
                return

            if (c, o) == (CLASS_NMT, NMT_COPY):
                data = self.memory.read(desc.src0_addr, desc.dim0)
                self.memory.write(desc.dst0_addr, desc.dim0, data)
                self._finish(
                    ctx,
                    inf,
                    OK,
                    engine_id=ENGINE_ID_DMA,
                    bytes_done=desc.dim0,
                )
                return

            if (c, o) == (CLASS_NMT, NMT_FILL):
                pattern = desc.src0_addr.to_bytes(8, "little")
                blob = (pattern * ((desc.dim0 + 7) // 8))[: desc.dim0]
                self.memory.write(desc.dst0_addr, desc.dim0, blob)
                self._finish(
                    ctx,
                    inf,
                    OK,
                    engine_id=ENGINE_ID_DMA,
                    bytes_done=desc.dim0,
                )
                return

            if (c, o) == (CLASS_NMT, NMT_PREFETCH):
                self._finish(ctx, inf, OK, engine_id=ENGINE_ID_DMA)
                return

            if (c, o) in ((CLASS_NMT, NMT_FENCE), (CLASS_NSY, NSY_FENCE)):
                self._finish(ctx, inf, OK, engine_id=0)
                return

            if (c, o) == (CLASS_NSY, NSY_BARRIER):
                self._barrier_arrive(ctx, inf)
                return

            if (c, o) == (CLASS_NSY, NSY_EVENT_SIGNAL):
                self.memory.write(
                    desc.src0_addr,
                    8,
                    desc.dim0.to_bytes(8, "little"),
                )
                self._finish(ctx, inf, OK, engine_id=0)
                return

            if (c, o) == (CLASS_NDB, NDB_MARKER):
                data = self.memory.read(desc.src0_addr, desc.dim0)
                ctx.markers.append(
                    (desc.descriptor_id, self.tick_count, data)
                )
                self._finish(ctx, inf, OK, engine_id=0)
                return

            if (c, o) == (CLASS_NDB, NDB_TIMESTAMP):
                self.memory.write(
                    desc.dst0_addr,
                    8,
                    self.tick_count.to_bytes(8, "little"),
                )
                self._finish(ctx, inf, OK, engine_id=0)
                return

            if (c, o) == (CLASS_NPR, NPR_QUERY_ENERGY):
                self.memory.write(
                    desc.dst0_addr,
                    ENERGY_SNAPSHOT_SIZE,
                    energy_snapshot_bytes(self.tick_count, self.tick_count),
                )
                self._finish(ctx, inf, OK, engine_id=0)
                return
        except MemFault:
            self._finish(
                ctx,
                inf,
                FAULT,
                engine_id=inf.engine_id,
                fault_code=1,
            )
            return

        # Validation admits only the supported set above.
        self._finish(ctx, inf, NOT_SUPPORTED, engine_id=inf.engine_id)

    def _barrier_arrive(self, ctx: Context, inf: InFlight) -> None:
        desc = inf.descriptor
        barrier_id = desc.dim0
        count = desc.dim1
        barrier = ctx.barriers.get(barrier_id)
        if barrier is None:
            barrier = Barrier(barrier_id, count)
            ctx.barriers[barrier_id] = barrier
        elif barrier.count != count:
            self._finish(ctx, inf, BAD_DEPENDENCY, engine_id=0)
            return
        barrier.waiting.append(inf)
        inf.state = "WAITING_BARRIER"
        if len(barrier.waiting) >= barrier.count:
            waiting = list(barrier.waiting)
            ctx.barriers.pop(barrier_id, None)
            for waiter in waiting:
                self._finish(ctx, waiter, OK, engine_id=0)

    def _graph_status(
        self, ctx: Context, graph_id: int
    ) -> Tuple[int, int, int, int]:
        graph = ctx.graphs.get(graph_id)
        if graph is None:
            return 0, 0, 0, 0
        completed = sum(
            1
            for node in graph.nodes.values()
            if node.status == NODE_STATUS_DONE
        )
        total = len(graph.nodes)
        if graph.done:
            state = {
                GRAPH_STATUS_OK: 3,
                GRAPH_STATUS_FAULT: 4,
                GRAPH_STATUS_CANCELED: 5,
            }.get(graph.status, 0)
        elif graph_id in ctx.active_graphs:
            state = 2
        else:
            state = 1
        return state, completed, total, graph.cycles

    def _finish(
        self,
        ctx: Context,
        inf: InFlight,
        status: int,
        *,
        engine_id: int = 0,
        bytes_done: int = 0,
        fault_code: int = 0,
        fault_info: int = 0,
    ) -> None:
        if inf.finished:
            return
        if inf in ctx.pending_finish:
            return
        inf.engine_id = engine_id
        inf.bytes_done = bytes_done
        inf.fault_code = fault_code
        inf.fault_info = fault_info
        job = CompletionJob(
            descriptor=inf.descriptor,
            status=status,
            engine_id=engine_id,
            bytes_done=bytes_done,
            fault_code=fault_code,
            fault_info=fault_info,
            inflight=inf,
        )
        if not self._publish(ctx, job):
            if inf not in ctx.pending_finish:
                ctx.pending_finish.append(inf)

    def _retry_pending(self, ctx: Context) -> None:
        while ctx.pending_records and not ctx.cq_full():
            job = ctx.pending_records.pop(0)
            if not self._publish(ctx, job):
                ctx.pending_records.insert(0, job)
                break
        if not ctx.pending_records and not ctx.cq_full():
            ctx.stalled = False
            ctx.stall_since = None

    def _update_stall(self, ctx: Context) -> None:
        if ctx.pending_records and ctx.cq_full():
            if (
                ctx.timeout_ms > 0
                and ctx.stall_since is not None
                and self.tick_count - ctx.stall_since >= ctx.timeout_ms
            ):
                ctx.stalled = True
                self._set_error(ctx, ERR_STALLED)
        elif not ctx.pending_records:
            ctx.stalled = False
            ctx.stall_since = None

    # -- clock -------------------------------------------------------------

    def step(self, ms: int = 1) -> "NulXe":
        """Advance the model clock by `ms` abstract milliseconds."""
        if ms < 1:
            raise ValueError("step must advance at least one tick")
        self.tick_count += ms
        for ctx in self.contexts:
            self._retry_pending(ctx)
            self._step_graphs(ctx, ms)
            self._check_timeouts(ctx)
            self._dispatch(ctx)
            self._retry_pending(ctx)
            self._update_stall(ctx)
        self._refresh_global_irq()
        return self

    def tick(self, ms: int = 1) -> "NulXe":
        """Explicit virtual-clock alias. SPEC gap GAP-11."""
        return self.step(ms)

    def run_until_idle(self, max_ticks: int = 10000) -> "NulXe":
        for _ in range(max_ticks):
            idle = all(
                not ctx.inflight
                and not ctx.pending_records
                and not ctx.active_graphs
                for ctx in self.contexts
            )
            if idle:
                return self
            self.step(1)
        raise RuntimeError(
            f"NUL-XE did not quiesce within {max_ticks} model ticks "
            f"(tick={self.tick_count})"
        )


def context_register(index: int, offset: int) -> int:
    """Absolute address of a per-context register."""
    return NULXE_BASE + index * CONTEXT_STRIDE + offset


def global_register(offset: int) -> int:
    """Absolute address of a global register."""
    return NULXE_BASE + offset

