"""NUL-D v0.1 guarded dataflow reference model.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).
No performance, power, energy, area, thermal, or security claim is made.
Timing values are relative model ticks, not hardware cycles or nanoseconds.

SPEC: docs/architecture/DATAFLOW_ARCHITECTURE.md §1-§8
SPEC: docs/specifications/MEMORY_SPEC.md §1, §2
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Deque, Dict, List, Optional, Sequence, Tuple

from models.common.nulcommon import (
    BAD_ADDRESS,
    BAD_DEPENDENCY,
    BAD_LENGTH,
    BAD_PERMISSION,
    CANCELED,
    FAULT,
    INTERNAL,
    Memory,
    MemFault,
    NOT_SUPPORTED,
    OK,
    PERM_R,
    PERM_W,
    TOKEN_CONSUMED,
    TOKEN_EMPTY,
    TOKEN_POISON,
    TOKEN_READY,
    Window,
    crc32_ieee,
    status_name,
    window_check,
)

# Graph format constants. SPEC: DATAFLOW_ARCHITECTURE §3
GRAPH_MAGIC = 0x474C554E  # "NULG" little-endian
GRAPH_VERSION = 0x0001
GRAPH_HEADER_SIZE = 96
NODE_RECORD_SIZE = 64
EDGE_RECORD_SIZE = 32
TOKEN_RECORD_SIZE = 32
GRAPH_COMPLETION_SIZE = 32

GRAPH_FLAG_ALLOW_PARTIAL = 1 << 0
GRAPH_FLAG_RESERVED_MASK = 0xFFFF_FFFE

NODE_FLAG_SIDE_EFFECT = 1 << 0
NODE_FLAG_IDEMPOTENT = 1 << 1
NODE_FLAG_NO_CANCEL = 1 << 2
NODE_FLAG_RESERVED_MASK = 0xFFF8

EDGE_FLAG_ORDERED = 1 << 0
EDGE_FLAG_POISON_PROPAGATE = 1 << 1
EDGE_FLAG_RESERVED_MASK = 0xFC

TOKEN_TYPE_NONE = 0
TOKEN_TYPE_SCALAR = 1
TOKEN_TYPE_BUFFER = 2
TOKEN_TYPE_COMPLETION = 3
TOKEN_TYPE_CONTROL = 4

NODE_CONST = 0x0001
NODE_ADD = 0x0002
NODE_MUL = 0x0003
NODE_MAC = 0x0004
NODE_RELU = 0x0005
NODE_COPY = 0x0006
NODE_LOAD = 0x0007
NODE_STORE = 0x0008
NODE_DMA = 0x0009
NODE_BARRIER = 0x000A
NODE_SUBGRAPH = 0x000B
NODE_SINK = 0x000C
NODE_SOURCE = 0x000D
NODE_CONTROL = 0x000E
NODE_FENCE = 0x000F

NODE_NAMES = {
    NODE_CONST: "CONST",
    NODE_ADD: "ADD",
    NODE_MUL: "MUL",
    NODE_MAC: "MAC",
    NODE_RELU: "RELU",
    NODE_COPY: "COPY",
    NODE_LOAD: "LOAD",
    NODE_STORE: "STORE",
    NODE_DMA: "DMA",
    NODE_BARRIER: "BARRIER",
    NODE_SUBGRAPH: "SUBGRAPH",
    NODE_SINK: "SINK",
    NODE_SOURCE: "SOURCE",
    NODE_CONTROL: "CONTROL",
    NODE_FENCE: "FENCE",
}

# NXD-1 implementation subset. SPEC: DATAFLOW_ARCHITECTURE §3.5
# CONST is expressed as SOURCE and is not an implemented NXD-1 node opcode.
NXD1_IMPLEMENTED_OPS = {
    NODE_ADD,
    NODE_MUL,
    NODE_MAC,
    NODE_RELU,
    NODE_COPY,
    NODE_LOAD,
    NODE_STORE,
    NODE_DMA,
    NODE_BARRIER,
    NODE_SINK,
    NODE_SOURCE,
    NODE_FENCE,
}
NXD1_UNSUPPORTED_OPS = {NODE_CONST, NODE_SUBGRAPH, NODE_CONTROL}

NXD1_NODE_LIMIT = 96
NXD1_EDGE_LIMIT = 192
NXD1_TOKEN_LIMIT = 192
NXD1_INPUT_LIMIT = 8
NXD1_OUTPUT_LIMIT = 8

# The DATAFLOW document names INT8 and INT32 but gives no numeric precision
# mapping. The NUL-XE `precision` table has no int32 entry, while its
# `elem_type` table has s8=2 and s32=6. GAP-6 chooses the elem_type values.
PREC_DEFAULT = 0
PREC_INT8 = 2
PREC_INT32 = 6
SUPPORTED_PRECISIONS = {PREC_DEFAULT, PREC_INT8, PREC_INT32}

# Engine classes. SPEC: DATAFLOW_ARCHITECTURE §3.5
ENGINE_CPU_FALLBACK = 0
ENGINE_NUL_E = 1
ENGINE_NUL_D_PE = 2
ENGINE_NUL_V = 3
ENGINE_NUL_N = 4
ENGINE_DMA = 5
ENGINE_CONTROL = 6

# NXD-1 exposes only the NUL-D and DMA engine bits. GAP-23 maps every non-DMA
# node to the NUL-D PE class and every DMA node to the DMA class.
NXD1_SUPPORTED_ENGINES = {ENGINE_NUL_D_PE, ENGINE_DMA}

NODE_STATUS_PENDING = "PENDING"
NODE_STATUS_READY = "READY"
NODE_STATUS_RUNNING = "RUNNING"
NODE_STATUS_DONE = "DONE"
NODE_STATUS_FAULTED = "FAULTED"
NODE_STATUS_CANCELED = "CANCELED"

GRAPH_STATUS_RUNNING = "RUNNING"
GRAPH_STATUS_OK = "OK"
GRAPH_STATUS_FAULT = "FAULT"
GRAPH_STATUS_CANCELED = "CANCELED"

# Model fault detail codes, reported internally and in tests. The 32-byte graph
# completion record has no fault-code field (GAP-22).
FAULT_LOAD_MEMORY = 1
FAULT_STORE_MEMORY = 2
FAULT_DMA_CONFIG = 3
FAULT_DMA_MEMORY = 4
FAULT_WINDOW = 10
FAULT_RANGE_PERMISSION = 12
FAULT_RANGE_BOUNDS = 13
FAULT_POISON_INPUT = 20
FAULT_OUTPUT_FULL = 30


class GraphAdmissionError(Exception):
    """A graph was rejected before any execution."""

    def __init__(self, status: int, message: str):
        self.status = status
        self.message = message
        super().__init__(f"{status_name(status)}: {message}")


# ---------------------------------------------------------------------------
# Binary records
# ---------------------------------------------------------------------------


@dataclass
class GraphHeader:
    magic: int = GRAPH_MAGIC
    version: int = GRAPH_VERSION
    header_size: int = GRAPH_HEADER_SIZE
    flags: int = 0
    node_count: int = 0
    edge_count: int = 0
    token_count: int = 0
    node_table_addr: int = 0
    edge_table_addr: int = 0
    token_pool_addr: int = 0
    completion_addr: int = 0
    graph_id: int = 0
    context_id: int = 0
    reserved_3e: int = 0
    checksum: int = 0
    reserved_tail: bytes = b""


@dataclass
class NodeRecord:
    node_id: int = 0
    opcode: int = 0
    flags: int = 0
    input_count: int = 0
    output_count: int = 0
    engine_class: int = ENGINE_NUL_D_PE
    precision: int = PREC_DEFAULT
    reserved_0e: int = 0
    config_addr: int = 0
    config_size: int = 0
    reserved_1c: int = 0
    input_token_base: int = 0
    output_token_base: int = 0
    input_edge_base: int = 0
    output_edge_base: int = 0
    estimated_cycles: int = 0
    energy_hint_uJ: int = 0
    priority: int = 0
    reserved_37: int = 0
    reserved_tail: int = 0


@dataclass
class EdgeRecord:
    src_node: int = 0
    src_port: int = 0
    dst_port: int = 0
    dst_node: int = 0
    token_type: int = TOKEN_TYPE_SCALAR
    buffer_depth: int = 1
    flags: int = 0
    reserved_0f: int = 0
    token_index_base: int = 0
    reserved_14: int = 0
    reserved_tail: int = 0


@dataclass
class TokenRecord:
    token_id: int = 0
    node_id: int = 0
    port: int = 0
    state: int = TOKEN_EMPTY
    refcount: int = 0
    generation: int = 0
    payload: int = 0
    reserved_tail: int = 0


@dataclass
class GraphCompletion:
    graph_id: int = 0
    status: int = OK
    error_node: int = 0
    completed_nodes: int = 0
    total_nodes: int = 0
    cycles: int = 0
    energy_uJ: int = 0
    reserved: int = 0


def _u16(v: int) -> bytes:
    return int(v & 0xFFFF).to_bytes(2, "little")


def _u32(v: int) -> bytes:
    return int(v & 0xFFFF_FFFF).to_bytes(4, "little")


def _u64(v: int) -> bytes:
    return int(v & 0xFFFF_FFFF_FFFF_FFFF).to_bytes(8, "little")


def serialize_header(h: GraphHeader) -> bytes:
    tail = h.reserved_tail
    if len(tail) != 28:
        tail = tail.ljust(28, b"\x00")[:28]
    return b"".join(
        [
            _u32(h.magic),
            _u16(h.version),
            _u16(h.header_size),
            _u32(h.flags),
            _u32(h.node_count),
            _u32(h.edge_count),
            _u32(h.token_count),
            _u64(h.node_table_addr),
            _u64(h.edge_table_addr),
            _u64(h.token_pool_addr),
            _u64(h.completion_addr),
            _u32(h.graph_id),
            _u16(h.context_id),
            _u16(h.reserved_3e),
            _u32(h.checksum),
            tail,
        ]
    )


def parse_header(mem: Memory, addr: int) -> GraphHeader:
    raw = mem.read(addr, GRAPH_HEADER_SIZE)
    return GraphHeader(
        magic=int.from_bytes(raw[0x00:0x04], "little"),
        version=int.from_bytes(raw[0x04:0x06], "little"),
        header_size=int.from_bytes(raw[0x06:0x08], "little"),
        flags=int.from_bytes(raw[0x08:0x0C], "little"),
        node_count=int.from_bytes(raw[0x0C:0x10], "little"),
        edge_count=int.from_bytes(raw[0x10:0x14], "little"),
        token_count=int.from_bytes(raw[0x14:0x18], "little"),
        node_table_addr=int.from_bytes(raw[0x18:0x20], "little"),
        edge_table_addr=int.from_bytes(raw[0x20:0x28], "little"),
        token_pool_addr=int.from_bytes(raw[0x28:0x30], "little"),
        completion_addr=int.from_bytes(raw[0x30:0x38], "little"),
        graph_id=int.from_bytes(raw[0x38:0x3C], "little"),
        context_id=int.from_bytes(raw[0x3C:0x3E], "little"),
        reserved_3e=int.from_bytes(raw[0x3E:0x40], "little"),
        checksum=int.from_bytes(raw[0x40:0x44], "little"),
        reserved_tail=raw[0x44:0x60],
    )


def serialize_node(n: NodeRecord) -> bytes:
    return b"".join(
        [
            _u32(n.node_id),
            _u16(n.opcode),
            _u16(n.flags),
            _u16(n.input_count),
            _u16(n.output_count),
            bytes([n.engine_class & 0xFF, n.precision & 0xFF]),
            _u16(n.reserved_0e),
            _u64(n.config_addr),
            _u32(n.config_size),
            _u32(n.reserved_1c),
            _u32(n.input_token_base),
            _u32(n.output_token_base),
            _u32(n.input_edge_base),
            _u32(n.output_edge_base),
            _u32(n.estimated_cycles),
            _u16(n.energy_hint_uJ),
            bytes([n.priority & 0xFF, n.reserved_37 & 0xFF]),
            _u64(n.reserved_tail),
        ]
    )


def parse_node(mem: Memory, addr: int) -> NodeRecord:
    raw = mem.read(addr, NODE_RECORD_SIZE)
    return NodeRecord(
        node_id=int.from_bytes(raw[0x00:0x04], "little"),
        opcode=int.from_bytes(raw[0x04:0x06], "little"),
        flags=int.from_bytes(raw[0x06:0x08], "little"),
        input_count=int.from_bytes(raw[0x08:0x0A], "little"),
        output_count=int.from_bytes(raw[0x0A:0x0C], "little"),
        engine_class=raw[0x0C],
        precision=raw[0x0D],
        reserved_0e=int.from_bytes(raw[0x0E:0x10], "little"),
        config_addr=int.from_bytes(raw[0x10:0x18], "little"),
        config_size=int.from_bytes(raw[0x18:0x1C], "little"),
        reserved_1c=int.from_bytes(raw[0x1C:0x20], "little"),
        input_token_base=int.from_bytes(raw[0x20:0x24], "little"),
        output_token_base=int.from_bytes(raw[0x24:0x28], "little"),
        input_edge_base=int.from_bytes(raw[0x28:0x2C], "little"),
        output_edge_base=int.from_bytes(raw[0x2C:0x30], "little"),
        estimated_cycles=int.from_bytes(raw[0x30:0x34], "little"),
        energy_hint_uJ=int.from_bytes(raw[0x34:0x36], "little"),
        priority=raw[0x36],
        reserved_37=raw[0x37],
        reserved_tail=int.from_bytes(raw[0x38:0x40], "little"),
    )


def serialize_edge(e: EdgeRecord) -> bytes:
    return b"".join(
        [
            _u32(e.src_node),
            _u16(e.src_port),
            _u16(e.dst_port),
            _u32(e.dst_node),
            bytes(
                [
                    e.token_type & 0xFF,
                    e.buffer_depth & 0xFF,
                    e.flags & 0xFF,
                    e.reserved_0f & 0xFF,
                ]
            ),
            _u32(e.token_index_base),
            _u32(e.reserved_14),
            _u64(e.reserved_tail),
        ]
    )


def parse_edge(mem: Memory, addr: int) -> EdgeRecord:
    raw = mem.read(addr, EDGE_RECORD_SIZE)
    return EdgeRecord(
        src_node=int.from_bytes(raw[0x00:0x04], "little"),
        src_port=int.from_bytes(raw[0x04:0x06], "little"),
        dst_port=int.from_bytes(raw[0x06:0x08], "little"),
        dst_node=int.from_bytes(raw[0x08:0x0C], "little"),
        token_type=raw[0x0C],
        buffer_depth=raw[0x0D],
        flags=raw[0x0E],
        reserved_0f=raw[0x0F],
        token_index_base=int.from_bytes(raw[0x10:0x14], "little"),
        reserved_14=int.from_bytes(raw[0x14:0x18], "little"),
        reserved_tail=int.from_bytes(raw[0x18:0x20], "little"),
    )


def serialize_token(t: TokenRecord) -> bytes:
    return b"".join(
        [
            _u32(t.token_id),
            _u32(t.node_id),
            _u16(t.port),
            bytes([t.state & 0xFF, t.refcount & 0xFF]),
            _u32(t.generation),
            _u64(t.payload),
            _u64(t.reserved_tail),
        ]
    )


def parse_token(mem: Memory, addr: int) -> TokenRecord:
    raw = mem.read(addr, TOKEN_RECORD_SIZE)
    return TokenRecord(
        token_id=int.from_bytes(raw[0x00:0x04], "little"),
        node_id=int.from_bytes(raw[0x04:0x08], "little"),
        port=int.from_bytes(raw[0x08:0x0A], "little"),
        state=raw[0x0A],
        refcount=raw[0x0B],
        generation=int.from_bytes(raw[0x0C:0x10], "little"),
        payload=int.from_bytes(raw[0x10:0x18], "little"),
        reserved_tail=int.from_bytes(raw[0x18:0x20], "little"),
    )


def serialize_completion(c: GraphCompletion) -> bytes:
    return b"".join(
        [
            _u32(c.graph_id),
            _u16(c.status),
            _u16(c.error_node),
            _u32(c.completed_nodes),
            _u32(c.total_nodes),
            _u64(c.cycles),
            _u32(c.energy_uJ),
            _u32(c.reserved),
        ]
    )


def parse_completion(mem: Memory, addr: int) -> GraphCompletion:
    raw = mem.read(addr, GRAPH_COMPLETION_SIZE)
    return GraphCompletion(
        graph_id=int.from_bytes(raw[0x00:0x04], "little"),
        status=int.from_bytes(raw[0x04:0x06], "little"),
        error_node=int.from_bytes(raw[0x06:0x08], "little"),
        completed_nodes=int.from_bytes(raw[0x08:0x0C], "little"),
        total_nodes=int.from_bytes(raw[0x0C:0x10], "little"),
        cycles=int.from_bytes(raw[0x10:0x18], "little"),
        energy_uJ=int.from_bytes(raw[0x18:0x1C], "little"),
        reserved=int.from_bytes(raw[0x1C:0x20], "little"),
    )


# ---------------------------------------------------------------------------
# Config blocks and graph builder
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Range:
    """A declared memory range. SPEC: DATAFLOW_ARCHITECTURE §5.1."""

    base: int
    length: int
    flags: int  # bit 0 read, bit 1 write, bit 2 exclusive

    def __post_init__(self) -> None:
        if self.length <= 0:
            raise ValueError("range length must be non-zero")
        if self.base < 0 or self.base + self.length > 0x1_0000_0000_0000_0000:
            raise ValueError("range overflow")
        if self.flags & ~0x7:
            raise ValueError("range flags contain reserved bits")

    @property
    def end(self) -> int:
        return self.base + self.length

    def overlaps(self, other: "Range") -> bool:
        return self.base < other.end and other.base < self.end


@dataclass
class NodeSpec:
    opcode: int
    input_count: int
    output_count: int
    flags: int = 0
    engine_class: int = ENGINE_NUL_D_PE
    precision: int = PREC_DEFAULT
    ranges: List[Range] = field(default_factory=list)
    opcode_config: bytes = b""
    estimated_cycles: int = 0
    priority: int = 0
    energy_hint_uJ: int = 0
    node_id: Optional[int] = None


@dataclass
class EdgeSpec:
    src: int
    src_port: int
    dst: int
    dst_port: int
    token_type: int = TOKEN_TYPE_SCALAR
    buffer_depth: int = 1
    flags: int = 0


@dataclass
class BuiltGraph:
    header_addr: int
    header: GraphHeader
    nodes: List[NodeRecord]
    edges: List[EdgeRecord]
    completion_addr: int


def config_block_bytes(ranges: Sequence[Range], opcode_config: bytes) -> bytes:
    """Serialize the 16-byte config header, range table, and opcode config.

    The Phase 1 document does not state where opcode-specific config lives
    relative to the range table; GAP-24 places it directly after the table.
    """
    if not ranges and not opcode_config:
        return b""
    range_off = 16
    opcode_off = range_off + len(ranges) * 16
    header = b"".join(
        [
            _u16(1),
            _u16(len(ranges)),
            _u32(range_off),
            _u32(len(opcode_config)),
            _u32(0),
        ]
    )
    table = b"".join(
        _u64(r.base) + _u32(r.length) + bytes([r.flags, 0, 0, 0]) for r in ranges
    )
    return header + table + opcode_config


def parse_config_block(mem: Memory, addr: int, size: int) -> Tuple[List[Range], bytes]:
    """Parse a config block. Returns (ranges, opcode_config)."""
    if size == 0:
        return [], b""
    if size < 16:
        raise GraphAdmissionError(BAD_LENGTH, "config block smaller than 16 bytes")
    raw = mem.read(addr, size)
    version = int.from_bytes(raw[0:2], "little")
    range_count = int.from_bytes(raw[2:4], "little")
    range_off = int.from_bytes(raw[4:8], "little")
    opcode_size = int.from_bytes(raw[8:12], "little")
    reserved = int.from_bytes(raw[12:16], "little")
    if version != 1 or reserved != 0:
        raise GraphAdmissionError(BAD_LENGTH, "bad config block header")
    if range_off < 16 or range_off + range_count * 16 > size:
        raise GraphAdmissionError(BAD_LENGTH, "range table outside config block")
    ranges: List[Range] = []
    for i in range(range_count):
        off = range_off + i * 16
        base = int.from_bytes(raw[off : off + 8], "little")
        length = int.from_bytes(raw[off + 8 : off + 12], "little")
        flags = raw[off + 12]
        if raw[off + 13 : off + 16] != b"\x00\x00\x00":
            raise GraphAdmissionError(BAD_LENGTH, "range reserved bytes non-zero")
        try:
            ranges.append(Range(base, length, flags))
        except ValueError as exc:
            raise GraphAdmissionError(BAD_LENGTH, str(exc)) from exc
    opcode_off = range_off + range_count * 16
    if opcode_off + opcode_size > size:
        raise GraphAdmissionError(BAD_LENGTH, "opcode config outside config block")
    return ranges, raw[opcode_off : opcode_off + opcode_size]


class GraphBuilder:
    """Software-side helper that lays a graph into Memory.

    SPEC: DATAFLOW_ARCHITECTURE §3
    """

    def __init__(self) -> None:
        self.nodes: List[NodeSpec] = []
        self.edges: List[EdgeSpec] = []
        self._next_id = 0

    def add_node(
        self,
        opcode: int,
        input_count: int,
        output_count: int,
        *,
        flags: int = 0,
        engine_class: int = ENGINE_NUL_D_PE,
        precision: int = PREC_DEFAULT,
        ranges: Optional[Sequence[Range]] = None,
        opcode_config: bytes = b"",
        estimated_cycles: int = 0,
        priority: int = 0,
        energy_hint_uJ: int = 0,
    ) -> int:
        node_id = self._next_id
        self._next_id += 1
        self.nodes.append(
            NodeSpec(
                opcode=opcode,
                input_count=input_count,
                output_count=output_count,
                flags=flags,
                engine_class=engine_class,
                precision=precision,
                ranges=list(ranges or []),
                opcode_config=opcode_config,
                estimated_cycles=estimated_cycles,
                priority=priority,
                energy_hint_uJ=energy_hint_uJ,
                node_id=node_id,
            )
        )
        return node_id

    def add_source(self, value: int, **kwargs) -> int:
        return self.add_node(NODE_SOURCE, 0, 1, opcode_config=_u64(value), **kwargs)

    def add_const(self, value: int, **kwargs) -> int:
        return self.add_node(NODE_CONST, 0, 1, opcode_config=_u64(value), **kwargs)

    def add_add(self, **kwargs) -> int:
        return self.add_node(NODE_ADD, 2, 1, **kwargs)

    def add_mul(self, **kwargs) -> int:
        return self.add_node(NODE_MUL, 2, 1, **kwargs)

    def add_mac(self, **kwargs) -> int:
        return self.add_node(NODE_MAC, 3, 1, **kwargs)

    def add_relu(self, **kwargs) -> int:
        return self.add_node(NODE_RELU, 1, 1, **kwargs)

    def add_copy(self, **kwargs) -> int:
        return self.add_node(NODE_COPY, 1, 1, **kwargs)

    def add_load(self, ranges: Sequence[Range], **kwargs) -> int:
        return self.add_node(NODE_LOAD, 1, 1, ranges=ranges, **kwargs)

    def add_store(self, ranges: Sequence[Range], **kwargs) -> int:
        return self.add_node(NODE_STORE, 2, 0, ranges=ranges, **kwargs)

    def add_dma(
        self, src: int, dst: int, length: int, ranges: Sequence[Range], **kwargs
    ) -> int:
        payload = _u64(src) + _u64(dst) + _u32(length)
        return self.add_node(
            NODE_DMA,
            1,
            1,
            engine_class=ENGINE_DMA,
            ranges=ranges,
            opcode_config=payload,
            **kwargs,
        )

    def add_barrier(self, count: int, **kwargs) -> int:
        return self.add_node(NODE_BARRIER, count, count, **kwargs)

    def add_sink(self, **kwargs) -> int:
        return self.add_node(NODE_SINK, 1, 0, **kwargs)

    def add_fence(self, **kwargs) -> int:
        return self.add_node(NODE_FENCE, 1, 1, **kwargs)

    def add_edge(
        self,
        src: int,
        dst: int,
        src_port: int = 0,
        dst_port: int = 0,
        *,
        token_type: int = TOKEN_TYPE_SCALAR,
        buffer_depth: int = 1,
        flags: int = 0,
    ) -> int:
        self.edges.append(
            EdgeSpec(src, src_port, dst, dst_port, token_type, buffer_depth, flags)
        )
        return len(self.edges) - 1

    def build(
        self,
        mem: Memory,
        base: int,
        *,
        graph_id: int = 1,
        context_id: int = 0,
        flags: int = 0,
        completion_addr: Optional[int] = None,
    ) -> BuiltGraph:
        if base % 64 != 0:
            raise ValueError("graph base must be 64-byte aligned")
        node_table_addr = _align_up(base + GRAPH_HEADER_SIZE, 64)
        edge_table_addr = _align_up(
            node_table_addr + len(self.nodes) * NODE_RECORD_SIZE, 64
        )
        token_bases: List[int] = []
        token_cursor = 0
        for edge in self.edges:
            token_bases.append(token_cursor)
            token_cursor += edge.buffer_depth
        token_count = max(1, token_cursor)
        token_pool_addr = _align_up(
            edge_table_addr + len(self.edges) * EDGE_RECORD_SIZE, 64
        )
        cursor = _align_up(token_pool_addr + token_count * TOKEN_RECORD_SIZE, 64)

        config_addrs: List[int] = []
        config_bytes: List[bytes] = []
        for node in self.nodes:
            blob = config_block_bytes(node.ranges, node.opcode_config)
            config_bytes.append(blob)
            if blob:
                config_addrs.append(cursor)
                cursor = _align_up(cursor + len(blob), 64)
            else:
                config_addrs.append(0)

        if completion_addr is None:
            completion_addr = _align_up(cursor, 32)
        elif completion_addr % 32 != 0:
            raise ValueError("completion address must be 32-byte aligned")

        header = GraphHeader(
            magic=GRAPH_MAGIC,
            version=GRAPH_VERSION,
            header_size=GRAPH_HEADER_SIZE,
            flags=flags,
            node_count=len(self.nodes),
            edge_count=len(self.edges),
            token_count=token_count,
            node_table_addr=node_table_addr,
            edge_table_addr=edge_table_addr,
            token_pool_addr=token_pool_addr,
            completion_addr=completion_addr,
            graph_id=graph_id,
            context_id=context_id,
            checksum=0,
        )
        mem.write(base, GRAPH_HEADER_SIZE, serialize_header(header))
        node_records: List[NodeRecord] = []
        for i, node in enumerate(self.nodes):
            rec = NodeRecord(
                node_id=node.node_id if node.node_id is not None else i,
                opcode=node.opcode,
                flags=node.flags,
                input_count=node.input_count,
                output_count=node.output_count,
                engine_class=node.engine_class,
                precision=node.precision,
                config_addr=config_addrs[i],
                config_size=len(config_bytes[i]),
                estimated_cycles=node.estimated_cycles,
                energy_hint_uJ=node.energy_hint_uJ,
                priority=node.priority,
            )
            node_records.append(rec)
            mem.write(
                node_table_addr + i * NODE_RECORD_SIZE,
                NODE_RECORD_SIZE,
                serialize_node(rec),
            )
        edge_records: List[EdgeRecord] = []
        for i, edge in enumerate(self.edges):
            rec = EdgeRecord(
                src_node=edge.src,
                src_port=edge.src_port,
                dst_port=edge.dst_port,
                dst_node=edge.dst,
                token_type=edge.token_type,
                buffer_depth=edge.buffer_depth,
                flags=edge.flags,
                token_index_base=token_bases[i],
            )
            edge_records.append(rec)
            mem.write(
                edge_table_addr + i * EDGE_RECORD_SIZE,
                EDGE_RECORD_SIZE,
                serialize_edge(rec),
            )
        mem.write(
            token_pool_addr,
            token_count * TOKEN_RECORD_SIZE,
            b"\x00" * (token_count * TOKEN_RECORD_SIZE),
        )
        mem.write(completion_addr, GRAPH_COMPLETION_SIZE, b"\x00" * GRAPH_COMPLETION_SIZE)
        for i, blob in enumerate(config_bytes):
            if blob:
                mem.write(config_addrs[i], len(blob), blob)

        header_bytes = bytearray(serialize_header(header))
        header_bytes[0x40:0x44] = b"\x00\x00\x00\x00"
        node_bytes = mem.read(
            node_table_addr, len(node_records) * NODE_RECORD_SIZE
        )
        edge_bytes = mem.read(
            edge_table_addr, len(edge_records) * EDGE_RECORD_SIZE
        )
        header.checksum = crc32_ieee(bytes(header_bytes) + node_bytes + edge_bytes)
        mem.write(base, GRAPH_HEADER_SIZE, serialize_header(header))
        return BuiltGraph(base, header, node_records, edge_records, completion_addr)


def _align_up(value: int, align: int) -> int:
    return (value + align - 1) & ~(align - 1)


# ---------------------------------------------------------------------------
# Runtime
# ---------------------------------------------------------------------------


@dataclass
class Token:
    payload: int
    state: int = TOKEN_READY
    token_type: int = TOKEN_TYPE_SCALAR
    producer: int = 0
    port: int = 0
    generation: int = 0
    slot: int = 0
    token_id: int = 0


@dataclass
class NodeRuntime:
    record: NodeRecord
    ranges: List[Range] = field(default_factory=list)
    opcode_config: bytes = b""
    status: str = NODE_STATUS_PENDING
    ready_order: int = 0
    start_tick: int = 0
    finish_tick: int = 0
    fault_code: int = 0
    fault_info: int = 0
    consumed: List[Token] = field(default_factory=list)


@dataclass
class EdgeRuntime:
    record: EdgeRecord
    tokens: Deque[Token] = field(default_factory=deque)
    next_slot: int = 0


class Graph:
    """An admitted NUL-D graph and its mutable execution state."""

    def __init__(
        self,
        header: GraphHeader,
        nodes: Dict[int, NodeRuntime],
        edges: List[EdgeRuntime],
        completion_addr: int,
        *,
        admission_seq: int,
        error_abort: bool = False,
    ):
        self.header = header
        self.nodes = nodes
        self.edges = edges
        self.completion_addr = completion_addr
        self.admission_seq = admission_seq
        self.error_abort = error_abort
        self.allow_partial = bool(header.flags & GRAPH_FLAG_ALLOW_PARTIAL) and not error_abort
        self.status = GRAPH_STATUS_RUNNING
        self.cycles = 0
        self.completion: Optional[GraphCompletion] = None
        self.faults: List[Tuple[int, int, int]] = []
        self.cancel_requested = False
        self.finalized = False
        self.fence_active = False
        self.ready_counter = 0
        self.rr_counter = 0
        self._token_seq = 0
        self.input_edges: Dict[int, Dict[int, int]] = {nid: {} for nid in nodes}
        self.output_edges: Dict[int, Dict[int, List[int]]] = {nid: {} for nid in nodes}
        for idx, edge in enumerate(edges):
            self.input_edges[edge.record.dst_node][edge.record.dst_port] = idx
            self.output_edges[edge.record.src_node].setdefault(
                edge.record.src_port, []
            ).append(idx)

    @property
    def done(self) -> bool:
        return self.finalized

    def total_nodes(self) -> int:
        return len(self.nodes)

    def next_token_id(self) -> int:
        self._token_seq += 1
        return self._token_seq


class NulD:
    """NUL-D v0.1 admission and execution model.

    SPEC: DATAFLOW_ARCHITECTURE §4-§6
    """

    def __init__(
        self,
        memory: Memory,
        windows: Optional[Sequence[Window]] = None,
        *,
        pe_count: int = 4,
        dma_engines: int = 1,
        window_checker: Optional[Callable[[int, int, int], bool]] = None,
    ):
        if pe_count < 1 or dma_engines < 1:
            raise ValueError("resource counts must be positive")
        self.memory = memory
        self.windows = list(windows) if windows is not None else None
        self.window_checker = window_checker
        self.engine_capacity = {
            ENGINE_NUL_D_PE: pe_count,
            ENGINE_DMA: dma_engines,
        }
        self.engine_in_use = {k: 0 for k in self.engine_capacity}
        # Keyed by (graph admission sequence, node id). The sequence keeps
        # node ids from different graphs distinct.
        self.memory_inflight: Dict[Tuple[int, int], Tuple[bool, List[Range]]] = {}
        self._admission_seq = 0

    # -- admission ---------------------------------------------------------

    def _check_nxd1_range(self, addr: int, n: int) -> bool:
        if addr < 0 or n < 0:
            return False
        if addr > 0xFFFF_FFFF:
            return False
        if n == 0:
            return True
        return addr + n <= 0x1_0000_0000

    def _check_range(self, addr: int, n: int, perm: int) -> int:
        """Return OK, BAD_ADDRESS, or BAD_PERMISSION."""
        if not self._check_nxd1_range(addr, n):
            return BAD_ADDRESS
        if n == 0:
            return OK
        if self.window_checker is not None:
            return OK if self.window_checker(addr, n, perm) else BAD_ADDRESS
        if self.windows is None:
            return OK
        if window_check(self.windows, addr, n, perm):
            return OK
        for w in self.windows:
            if w.contains(addr, n, 0):
                return BAD_PERMISSION
        return BAD_ADDRESS

    def _metadata_ranges(
        self, header_addr: int, header: GraphHeader
    ) -> List[Tuple[int, int, int]]:
        return [
            (header_addr, GRAPH_HEADER_SIZE, PERM_R),
            (header.node_table_addr, header.node_count * NODE_RECORD_SIZE, PERM_R),
            (header.edge_table_addr, header.edge_count * EDGE_RECORD_SIZE, PERM_R),
            (
                header.token_pool_addr,
                header.token_count * TOKEN_RECORD_SIZE,
                PERM_R | PERM_W,
            ),
            (header.completion_addr, GRAPH_COMPLETION_SIZE, PERM_W),
        ]

    def graph_memory_ranges(self, header_addr: int) -> List[Tuple[int, int, int]]:
        """Return (addr, length, perm) metadata/config/declared ranges.

        NUL-XE uses this to validate a graph before launch. The method parses
        the header and tables but does not admit or execute.
        """
        header = parse_header(self.memory, header_addr)
        nodes = [
            parse_node(self.memory, header.node_table_addr + i * NODE_RECORD_SIZE)
            for i in range(header.node_count)
        ]
        ranges = self._metadata_ranges(header_addr, header)
        for n in nodes:
            if n.config_size:
                declared, _ = parse_config_block(
                    self.memory, n.config_addr, n.config_size
                )
                ranges.append((n.config_addr, n.config_size, PERM_R))
                for r in declared:
                    perm = 0
                    if r.flags & 1:
                        perm |= PERM_R
                    if r.flags & 2:
                        perm |= PERM_W
                    ranges.append((r.base, r.length, perm))
        return ranges

    def admit(
        self,
        header_addr: int,
        *,
        error_abort: bool = False,
        expected_graph_id: Optional[int] = None,
        expected_context_id: Optional[int] = None,
    ) -> Graph:
        """Validate a graph all-or-nothing and return a runnable Graph.

        SPEC: DATAFLOW_ARCHITECTURE §4.1
        """
        if header_addr % 64 != 0:
            raise GraphAdmissionError(
                BAD_ADDRESS, "graph header must be 64-byte aligned"
            )
        try:
            header = parse_header(self.memory, header_addr)
        except MemFault as exc:
            raise GraphAdmissionError(BAD_ADDRESS, f"header unreadable: {exc}") from exc

        if header.magic != GRAPH_MAGIC:
            raise GraphAdmissionError(BAD_LENGTH, "bad graph magic")
        if header.version != GRAPH_VERSION:
            raise GraphAdmissionError(BAD_LENGTH, "unsupported graph version")
        if header.header_size != GRAPH_HEADER_SIZE:
            raise GraphAdmissionError(BAD_LENGTH, "bad graph header size")
        if header.flags & GRAPH_FLAG_RESERVED_MASK:
            raise GraphAdmissionError(BAD_LENGTH, "reserved graph flag set")
        if header.reserved_3e != 0 or header.reserved_tail != b"\x00" * 28:
            raise GraphAdmissionError(BAD_LENGTH, "reserved header bytes non-zero")
        if expected_graph_id is not None and header.graph_id != expected_graph_id:
            raise GraphAdmissionError(BAD_DEPENDENCY, "graph_id mismatch")
        if expected_context_id is not None and header.context_id != expected_context_id:
            raise GraphAdmissionError(BAD_DEPENDENCY, "context_id mismatch")
        if header.node_count > NXD1_NODE_LIMIT:
            raise GraphAdmissionError(BAD_LENGTH, "node limit exceeded")
        if header.edge_count > NXD1_EDGE_LIMIT:
            raise GraphAdmissionError(BAD_LENGTH, "edge limit exceeded")
        if header.token_count > NXD1_TOKEN_LIMIT:
            raise GraphAdmissionError(BAD_LENGTH, "token limit exceeded")
        if header.node_count == 0:
            raise GraphAdmissionError(BAD_LENGTH, "empty graph")

        metadata = self._metadata_ranges(header_addr, header)
        for addr, length, perm in metadata:
            st = self._check_range(addr, length, perm)
            if st != OK:
                raise GraphAdmissionError(
                    st, f"metadata range 0x{addr:x}+0x{length:x} rejected"
                )
        for i in range(len(metadata)):
            for j in range(i + 1, len(metadata)):
                if _overlap(
                    metadata[i][0], metadata[i][1], metadata[j][0], metadata[j][1]
                ):
                    raise GraphAdmissionError(
                        BAD_ADDRESS, "graph metadata ranges overlap"
                    )

        try:
            nodes = [
                parse_node(self.memory, header.node_table_addr + i * NODE_RECORD_SIZE)
                for i in range(header.node_count)
            ]
            edges = [
                parse_edge(self.memory, header.edge_table_addr + i * EDGE_RECORD_SIZE)
                for i in range(header.edge_count)
            ]
        except MemFault as exc:
            raise GraphAdmissionError(BAD_ADDRESS, f"table unreadable: {exc}") from exc

        # Checksum. SPEC: DATAFLOW_ARCHITECTURE §3.1
        try:
            header_bytes = bytearray(self.memory.read(header_addr, GRAPH_HEADER_SIZE))
            header_bytes[0x40:0x44] = b"\x00\x00\x00\x00"
            node_bytes = self.memory.read(
                header.node_table_addr, header.node_count * NODE_RECORD_SIZE
            )
            edge_bytes = self.memory.read(
                header.edge_table_addr, header.edge_count * EDGE_RECORD_SIZE
            )
        except MemFault as exc:
            raise GraphAdmissionError(BAD_ADDRESS, f"checksum read failed: {exc}") from exc
        crc = crc32_ieee(bytes(header_bytes) + node_bytes + edge_bytes)
        if crc != header.checksum:
            raise GraphAdmissionError(BAD_LENGTH, "graph checksum mismatch")

        ids: Dict[int, NodeRecord] = {}
        for n in nodes:
            if n.node_id in ids:
                raise GraphAdmissionError(BAD_DEPENDENCY, "duplicate node id")
            ids[n.node_id] = n
            self._validate_node(n)

        # Edge validation.
        total_capacity = 0
        seen_dst_ports: set[Tuple[int, int]] = set()
        seen_edges: set[Tuple[int, int, int, int]] = set()
        used_token_slots: set[int] = set()
        for e in edges:
            if e.src_node not in ids or e.dst_node not in ids:
                raise GraphAdmissionError(BAD_DEPENDENCY, "edge references missing node")
            src = ids[e.src_node]
            dst = ids[e.dst_node]
            if e.src_port >= src.output_count:
                raise GraphAdmissionError(BAD_LENGTH, "edge source port out of range")
            if e.dst_port >= dst.input_count:
                raise GraphAdmissionError(BAD_LENGTH, "edge destination port out of range")
            if e.token_type > TOKEN_TYPE_CONTROL:
                raise GraphAdmissionError(BAD_LENGTH, "reserved token type")
            if e.buffer_depth < 1:
                raise GraphAdmissionError(BAD_LENGTH, "edge buffer_depth < 1")
            if (
                e.flags & EDGE_FLAG_RESERVED_MASK
                or e.reserved_0f
                or e.reserved_14
                or e.reserved_tail
            ):
                raise GraphAdmissionError(BAD_LENGTH, "reserved edge bits non-zero")
            if e.token_index_base + e.buffer_depth > header.token_count:
                raise GraphAdmissionError(
                    BAD_LENGTH, "edge token index outside token pool"
                )
            for slot in range(e.token_index_base, e.token_index_base + e.buffer_depth):
                if slot in used_token_slots:
                    raise GraphAdmissionError(
                        BAD_LENGTH, "edge token index ranges overlap"
                    )
                used_token_slots.add(slot)
            key = (e.src_node, e.src_port, e.dst_node, e.dst_port)
            if key in seen_edges:
                raise GraphAdmissionError(BAD_LENGTH, "duplicate edge")
            seen_edges.add(key)
            dst_key = (e.dst_node, e.dst_port)
            if dst_key in seen_dst_ports:
                raise GraphAdmissionError(
                    BAD_LENGTH, "multiple edges into one input port"
                )
            seen_dst_ports.add(dst_key)
            total_capacity += e.buffer_depth
        if total_capacity > header.token_count:
            raise GraphAdmissionError(BAD_LENGTH, "edge capacity exceeds token_count")

        # Every input port must be connected exactly once.
        for n in nodes:
            for port in range(n.input_count):
                if (n.node_id, port) not in seen_dst_ports:
                    raise GraphAdmissionError(BAD_LENGTH, "unconnected input port")

        if not any(n.opcode == NODE_SOURCE for n in nodes):
            raise GraphAdmissionError(BAD_LENGTH, "graph has no source node")

        # Cycle detection. SPEC: DATAFLOW_ARCHITECTURE §1
        if _has_cycle(nodes, edges):
            raise GraphAdmissionError(BAD_DEPENDENCY, "graph contains a cycle")

        # Config blocks and declared ranges.
        config_ranges: List[Tuple[int, int, int]] = []
        node_configs: Dict[int, Tuple[List[Range], bytes]] = {}
        for n in nodes:
            if n.config_size == 0:
                node_configs[n.node_id] = ([], b"")
                self._validate_node_config(n, [], b"")
                continue
            st = self._check_range(n.config_addr, n.config_size, PERM_R)
            if st != OK:
                raise GraphAdmissionError(
                    st, f"config block for node {n.node_id} rejected"
                )
            for m_addr, m_len, _ in metadata:
                if _overlap(n.config_addr, n.config_size, m_addr, m_len):
                    raise GraphAdmissionError(
                        BAD_ADDRESS,
                        f"config block for node {n.node_id} overlaps graph metadata",
                    )
            for c_addr, c_len, c_node in config_ranges:
                if _overlap(n.config_addr, n.config_size, c_addr, c_len):
                    raise GraphAdmissionError(
                        BAD_ADDRESS,
                        f"config block for node {n.node_id} overlaps node {c_node}",
                    )
            config_ranges.append((n.config_addr, n.config_size, n.node_id))
            try:
                declared, opcode_config = parse_config_block(
                    self.memory, n.config_addr, n.config_size
                )
            except MemFault as exc:
                raise GraphAdmissionError(
                    BAD_ADDRESS, f"config unreadable: {exc}"
                ) from exc
            self._validate_node_config(n, declared, opcode_config)
            for r in declared:
                if not self._check_nxd1_range(r.base, r.length):
                    raise GraphAdmissionError(
                        BAD_ADDRESS,
                        f"declared range for node {n.node_id} exceeds NXD-1",
                    )
                perm = 0
                if r.flags & 1:
                    perm |= PERM_R
                if r.flags & 2:
                    perm |= PERM_W
                st = self._check_range(r.base, r.length, perm)
                if st != OK:
                    raise GraphAdmissionError(
                        st, f"declared range for node {n.node_id} rejected"
                    )
                for m_addr, m_len, _ in metadata:
                    if _overlap(r.base, r.length, m_addr, m_len):
                        raise GraphAdmissionError(
                            BAD_ADDRESS,
                            f"declared range for node {n.node_id} overlaps graph metadata",
                        )
                for c_addr, c_len, c_node in config_ranges:
                    if _overlap(r.base, r.length, c_addr, c_len):
                        raise GraphAdmissionError(
                            BAD_ADDRESS,
                            f"declared range for node {n.node_id} overlaps config of node {c_node}",
                        )
            node_configs[n.node_id] = (declared, opcode_config)

        # A declared range must not overlap any config block, including config
        # blocks parsed after the declaring node.
        for n in nodes:
            declared, _ = node_configs[n.node_id]
            for r in declared:
                for c_addr, c_len, c_node in config_ranges:
                    if _overlap(r.base, r.length, c_addr, c_len):
                        raise GraphAdmissionError(
                            BAD_ADDRESS,
                            f"declared range for node {n.node_id} overlaps config of node {c_node}",
                        )

        # Exclusive ranges cannot overlap another node's range.
        for n in nodes:
            declared, _ = node_configs[n.node_id]
            for r in declared:
                if not (r.flags & 4):
                    continue
                for m in nodes:
                    if m.node_id == n.node_id:
                        continue
                    other_ranges, _ = node_configs[m.node_id]
                    for other in other_ranges:
                        if r.overlaps(other):
                            raise GraphAdmissionError(
                                BAD_DEPENDENCY,
                                f"exclusive range of node {n.node_id} overlaps node {m.node_id}",
                            )

        runtime_nodes: Dict[int, NodeRuntime] = {}
        for n in nodes:
            declared, opcode_config = node_configs[n.node_id]
            runtime_nodes[n.node_id] = NodeRuntime(
                n, ranges=list(declared), opcode_config=opcode_config
            )
        runtime_edges = [EdgeRuntime(e) for e in edges]
        self._admission_seq += 1
        return Graph(
            header,
            runtime_nodes,
            runtime_edges,
            header.completion_addr,
            admission_seq=self._admission_seq,
            error_abort=error_abort,
        )

    def _validate_node(self, n: NodeRecord) -> None:
        if n.opcode in NXD1_UNSUPPORTED_OPS:
            raise GraphAdmissionError(
                NOT_SUPPORTED, f"opcode {NODE_NAMES[n.opcode]} not supported"
            )
        if n.opcode not in NXD1_IMPLEMENTED_OPS:
            raise GraphAdmissionError(
                NOT_SUPPORTED, f"unknown opcode 0x{n.opcode:04x}"
            )
        if n.engine_class not in NXD1_SUPPORTED_ENGINES:
            raise GraphAdmissionError(NOT_SUPPORTED, "unsupported engine class")
        if n.opcode == NODE_DMA:
            if n.engine_class != ENGINE_DMA:
                raise GraphAdmissionError(
                    NOT_SUPPORTED, "DMA node must use the DMA engine"
                )
        elif n.engine_class != ENGINE_NUL_D_PE:
            raise GraphAdmissionError(
                NOT_SUPPORTED, "non-DMA node must use the NUL-D PE engine"
            )
        if n.precision not in SUPPORTED_PRECISIONS:
            raise GraphAdmissionError(NOT_SUPPORTED, "unsupported precision")
        if n.input_count > NXD1_INPUT_LIMIT or n.output_count > NXD1_OUTPUT_LIMIT:
            raise GraphAdmissionError(BAD_LENGTH, "node port limit exceeded")
        if n.flags & NODE_FLAG_RESERVED_MASK:
            raise GraphAdmissionError(BAD_LENGTH, "reserved node flag set")
        if n.reserved_0e or n.reserved_1c or n.reserved_37 or n.reserved_tail:
            raise GraphAdmissionError(BAD_LENGTH, "reserved node bytes non-zero")
        if n.flags & NODE_FLAG_SIDE_EFFECT:
            if not (n.flags & NODE_FLAG_NO_CANCEL) or (
                n.flags & NODE_FLAG_IDEMPOTENT
            ):
                raise GraphAdmissionError(
                    BAD_LENGTH,
                    "SIDE_EFFECT requires NO_CANCEL and forbids IDEMPOTENT",
                )
        arity: Dict[int, Tuple[int, int]] = {
            NODE_CONST: (0, 1),
            NODE_SOURCE: (0, 1),
            NODE_ADD: (2, 1),
            NODE_MUL: (2, 1),
            NODE_MAC: (3, 1),
            NODE_RELU: (1, 1),
            NODE_COPY: (1, 1),
            NODE_LOAD: (1, 1),
            NODE_STORE: (2, 0),
            NODE_DMA: (1, 1),
            NODE_SINK: (1, 0),
            NODE_FENCE: (1, 1),
        }
        if n.opcode == NODE_BARRIER:
            if n.input_count != n.output_count:
                raise GraphAdmissionError(
                    BAD_LENGTH, "BARRIER input/output counts differ"
                )
            if n.input_count < 1:
                raise GraphAdmissionError(BAD_LENGTH, "BARRIER needs at least one port")
        else:
            expected = arity[n.opcode]
            if (n.input_count, n.output_count) != expected:
                raise GraphAdmissionError(BAD_LENGTH, "node arity mismatch")

    def _validate_node_config(
        self, n: NodeRecord, ranges: Sequence[Range], opcode_config: bytes
    ) -> None:
        if n.opcode == NODE_SOURCE and n.config_size:
            if len(opcode_config) < 8:
                raise GraphAdmissionError(BAD_LENGTH, "SOURCE config too small")
        if n.opcode == NODE_DMA:
            if len(opcode_config) < 20:
                raise GraphAdmissionError(BAD_LENGTH, "DMA config too small")
            src = int.from_bytes(opcode_config[0:8], "little")
            dst = int.from_bytes(opcode_config[8:16], "little")
            length = int.from_bytes(opcode_config[16:20], "little")
            if length == 0:
                raise GraphAdmissionError(BAD_LENGTH, "DMA length is zero")
            st = self._check_range(src, length, PERM_R)
            if st != OK:
                raise GraphAdmissionError(st, "DMA source range rejected")
            st = self._check_range(dst, length, PERM_W)
            if st != OK:
                raise GraphAdmissionError(st, "DMA destination range rejected")
        # A compute node may declare ranges for scheduling. A memory node with
        # no ranges is admitted but serialized (GAP-25).

    # -- execution ---------------------------------------------------------

    def start(self, graph: Graph) -> Graph:
        if graph.finalized:
            return graph
        graph.status = GRAPH_STATUS_RUNNING
        return graph

    def cancel(self, graph: Graph) -> None:
        """Request cooperative cancellation. Idempotent. SPEC: §6.3."""
        if graph.finalized:
            return
        graph.cancel_requested = True
        for node in graph.nodes.values():
            if node.status in (NODE_STATUS_PENDING, NODE_STATUS_READY):
                node.status = NODE_STATUS_CANCELED
        if not any(n.status == NODE_STATUS_RUNNING for n in graph.nodes.values()):
            self._finalize(graph, CANCELED)

    def run(self, graph: Graph, max_cycles: int = 100000) -> Graph:
        self.start(graph)
        while not graph.finalized:
            self.step(graph, 1)
            if graph.cycles > max_cycles:
                raise RuntimeError(
                    f"graph {graph.header.graph_id} exceeded {max_cycles} model ticks"
                )
        return graph

    def step(self, graph: Graph, n: int = 1) -> Graph:
        if graph.finalized:
            return graph
        for _ in range(n):
            if graph.finalized:
                break
            self._complete_due(graph)
            if graph.cancel_requested:
                for node in graph.nodes.values():
                    if node.status in (NODE_STATUS_PENDING, NODE_STATUS_READY):
                        node.status = NODE_STATUS_CANCELED
            else:
                self._handle_poison_inputs(graph)
                if not graph.cancel_requested:
                    self._dispatch(graph)
            graph.cycles += 1
            if self._is_finished(graph):
                self._finalize_from_state(graph)
        return graph

    def _is_finished(self, graph: Graph) -> bool:
        if any(n.status == NODE_STATUS_RUNNING for n in graph.nodes.values()):
            return False
        if graph.cancel_requested:
            return True
        return not any(
            n.status in (NODE_STATUS_PENDING, NODE_STATUS_READY)
            for n in graph.nodes.values()
        )

    def _finalize_from_state(self, graph: Graph) -> None:
        if graph.faults:
            self._finalize(graph, FAULT)
        elif graph.cancel_requested:
            self._finalize(graph, CANCELED)
        else:
            self._finalize(graph, OK)

    def _finalize(self, graph: Graph, status: int) -> None:
        if graph.finalized:
            return
        graph.finalized = True
        graph.status = {
            OK: GRAPH_STATUS_OK,
            FAULT: GRAPH_STATUS_FAULT,
            CANCELED: GRAPH_STATUS_CANCELED,
        }.get(status, GRAPH_STATUS_FAULT)
        completed = sum(
            1 for n in graph.nodes.values() if n.status == NODE_STATUS_DONE
        )
        error_node = graph.faults[0][0] if graph.faults else 0
        completion = GraphCompletion(
            graph_id=graph.header.graph_id,
            status=status,
            error_node=error_node,
            completed_nodes=completed,
            total_nodes=len(graph.nodes),
            cycles=graph.cycles,
            energy_uJ=0,
            reserved=0,
        )
        graph.completion = completion
        try:
            self.memory.write(
                graph.completion_addr,
                GRAPH_COMPLETION_SIZE,
                serialize_completion(completion),
            )
        except MemFault:
            # Admission validated this range; a failure here is an internal
            # consistency error. Keep the in-memory record visible.
            graph.status = GRAPH_STATUS_FAULT
            graph.completion.status = INTERNAL

    def _write_token_record(self, graph: Graph, edge: EdgeRuntime, token: Token) -> None:
        index = edge.record.token_index_base + token.slot
        addr = graph.header.token_pool_addr + index * TOKEN_RECORD_SIZE
        record = TokenRecord(
            token_id=token.token_id,
            node_id=token.producer,
            port=token.port,
            state=token.state,
            refcount=1 if token.state == TOKEN_READY else 0,
            generation=token.generation,
            payload=token.payload & 0xFFFF_FFFF_FFFF_FFFF,
        )
        self.memory.write(addr, TOKEN_RECORD_SIZE, serialize_token(record))

    def _append_token(self, graph: Graph, edge: EdgeRuntime, token: Token) -> bool:
        if len(edge.tokens) >= edge.record.buffer_depth:
            return False
        token.slot = edge.next_slot % edge.record.buffer_depth
        edge.next_slot += 1
        token.token_id = graph.next_token_id()
        edge.tokens.append(token)
        self._write_token_record(graph, edge, token)
        return True

    def _complete_due(self, graph: Graph) -> None:
        due = [
            (nid, node)
            for nid, node in graph.nodes.items()
            if node.status == NODE_STATUS_RUNNING and node.finish_tick <= graph.cycles
        ]
        for nid, node in sorted(due):
            self.engine_in_use[node.record.engine_class] -= 1
            self.memory_inflight.pop((graph.admission_seq, nid), None)
            if node.record.opcode == NODE_FENCE:
                graph.fence_active = False
            try:
                outputs = self._execute_node(graph, node)
            except _NodeFault as exc:
                node.status = NODE_STATUS_FAULTED
                node.fault_code = exc.code
                self._record_fault(graph, node, FAULT, exc.code)
                continue
            failed = False
            for port, token in outputs:
                for edge_idx in graph.output_edges[nid].get(port, []):
                    edge = graph.edges[edge_idx]
                    produced = Token(
                        payload=token.payload,
                        state=token.state,
                        token_type=token.token_type,
                        producer=nid,
                        port=port,
                        generation=graph.cycles,
                    )
                    if not self._append_token(graph, edge, produced):
                        node.status = NODE_STATUS_FAULTED
                        node.fault_code = FAULT_OUTPUT_FULL
                        self._record_fault(
                            graph, node, INTERNAL, FAULT_OUTPUT_FULL
                        )
                        failed = True
                        break
                if failed:
                    break
            if not failed and node.status == NODE_STATUS_RUNNING:
                node.status = NODE_STATUS_DONE

    def _handle_poison_inputs(self, graph: Graph) -> None:
        for nid, node in graph.nodes.items():
            if node.status != NODE_STATUS_PENDING:
                continue
            for port in range(node.record.input_count):
                edge = graph.edges[graph.input_edges[nid][port]]
                if edge.tokens and edge.tokens[0].state == TOKEN_POISON:
                    node.status = NODE_STATUS_FAULTED
                    node.fault_code = FAULT_POISON_INPUT
                    self._record_fault(
                        graph, node, FAULT, FAULT_POISON_INPUT
                    )
                    break

    def _record_fault(self, graph: Graph, node: NodeRuntime, status: int, code: int) -> None:
        node.fault_code = code
        graph.faults.append((node.record.node_id, status, code))
        for port, edge_list in graph.output_edges[node.record.node_id].items():
            for edge_idx in edge_list:
                edge = graph.edges[edge_idx]
                if edge.record.flags & EDGE_FLAG_POISON_PROPAGATE:
                    self._append_token(
                        graph,
                        edge,
                        Token(
                            0,
                            TOKEN_POISON,
                            TOKEN_TYPE_NONE,
                            node.record.node_id,
                            port,
                            graph.cycles,
                        ),
                    )
                else:
                    consumer = graph.nodes.get(edge.record.dst_node)
                    if consumer and consumer.status in (
                        NODE_STATUS_PENDING,
                        NODE_STATUS_READY,
                    ):
                        consumer.status = NODE_STATUS_CANCELED
        if not graph.allow_partial:
            for other in graph.nodes.values():
                if other.status in (NODE_STATUS_PENDING, NODE_STATUS_READY):
                    other.status = NODE_STATUS_CANCELED
        else:
            self._cancel_dependents(graph, node.record.node_id)

    def _cancel_dependents(self, graph: Graph, node_id: int) -> None:
        stack = [node_id]
        seen = {node_id}
        while stack:
            cur = stack.pop()
            for edge_list in graph.output_edges[cur].values():
                for edge_idx in edge_list:
                    dst = graph.edges[edge_idx].record.dst_node
                    if dst not in seen:
                        seen.add(dst)
                        stack.append(dst)
                        other = graph.nodes[dst]
                        if other.status in (
                            NODE_STATUS_PENDING,
                            NODE_STATUS_READY,
                        ):
                            other.status = NODE_STATUS_CANCELED

    def _dispatch(self, graph: Graph) -> None:
        if graph.faults and not graph.allow_partial:
            return
        candidates: List[Tuple[Tuple[int, int, int], int, NodeRuntime]] = []
        node_count = max(1, len(graph.nodes))
        for nid, node in graph.nodes.items():
            if node.status != NODE_STATUS_PENDING:
                continue
            if not self._inputs_ready(graph, node):
                continue
            if not self._outputs_have_space(graph, node):
                continue
            if node.ready_order == 0:
                graph.ready_counter += 1
                node.ready_order = graph.ready_counter
            if (
                self.engine_in_use[node.record.engine_class]
                >= self.engine_capacity[node.record.engine_class]
            ):
                continue
            if not self._memory_hazard_ok(graph, node):
                continue
            key = (
                -node.record.priority,
                node.ready_order,
                (nid - graph.rr_counter) % node_count,
            )
            candidates.append((key, nid, node))
        candidates.sort(key=lambda x: x[0])
        for _, nid, node in candidates:
            if node.status != NODE_STATUS_PENDING:
                continue
            if (
                self.engine_in_use[node.record.engine_class]
                >= self.engine_capacity[node.record.engine_class]
            ):
                continue
            if not self._memory_hazard_ok(graph, node):
                continue
            self._dispatch_one(graph, nid, node)

    def _dispatch_one(self, graph: Graph, nid: int, node: NodeRuntime) -> None:
        consumed: List[Token] = []
        for port in range(node.record.input_count):
            edge_idx = graph.input_edges[nid][port]
            edge = graph.edges[edge_idx]
            token = edge.tokens.popleft()
            token.state = TOKEN_CONSUMED
            self._write_token_record(graph, edge, token)
            consumed.append(token)
        node.consumed = consumed
        node.status = NODE_STATUS_RUNNING
        node.start_tick = graph.cycles
        duration = (
            node.record.estimated_cycles
            if node.record.estimated_cycles
            else (2 if node.record.opcode in (NODE_LOAD, NODE_STORE, NODE_DMA) else 1)
        )
        node.finish_tick = graph.cycles + max(1, duration)
        self.engine_in_use[node.record.engine_class] += 1
        if node.record.opcode == NODE_FENCE:
            graph.fence_active = True
        if node.record.opcode in (NODE_LOAD, NODE_STORE, NODE_DMA) or node.ranges:
            unknown = node.record.opcode in (NODE_LOAD, NODE_STORE, NODE_DMA) and not node.ranges
            self.memory_inflight[(graph.admission_seq, nid)] = (unknown, node.ranges)
        graph.rr_counter += 1

    def _inputs_ready(self, graph: Graph, node: NodeRuntime) -> bool:
        for port in range(node.record.input_count):
            edge = graph.edges[graph.input_edges[node.record.node_id][port]]
            if not edge.tokens:
                return False
            if edge.tokens[0].state == TOKEN_POISON:
                return False
        return True

    def _outputs_have_space(self, graph: Graph, node: NodeRuntime) -> bool:
        for port in range(node.record.output_count):
            for edge_idx in graph.output_edges[node.record.node_id].get(port, []):
                edge = graph.edges[edge_idx]
                if len(edge.tokens) >= edge.record.buffer_depth:
                    return False
        return True

    def _memory_hazard_ok(self, graph: Graph, node: NodeRuntime) -> bool:
        ranges = node.ranges
        is_memory = node.record.opcode in (NODE_LOAD, NODE_STORE, NODE_DMA)
        if node.record.opcode == NODE_FENCE:
            if graph.fence_active:
                return False
            for seq, _ in self.memory_inflight:
                if seq == graph.admission_seq:
                    return False
            return True
        if not is_memory and not ranges:
            return True
        if graph.fence_active:
            return False
        unknown = is_memory and not ranges
        for (seq, _), (other_unknown, other_ranges) in self.memory_inflight.items():
            if unknown or other_unknown:
                return False
            for a in ranges:
                for b in other_ranges:
                    if a.overlaps(b) and ((a.flags & 2) or (b.flags & 2)):
                        return False
        return True

    def _execute_node(self, graph: Graph, node: NodeRuntime) -> List[Tuple[int, Token]]:
        consumed = node.consumed
        op = node.record.opcode
        width = 1 if node.record.precision == PREC_INT8 else 4
        if op == NODE_SOURCE:
            value = 0
            if len(node.opcode_config) >= 8:
                value = int.from_bytes(node.opcode_config[:8], "little")
            return [(0, Token(_wrap(value, width, True), TOKEN_READY, TOKEN_TYPE_SCALAR))]
        if op == NODE_ADD:
            return [
                (
                    0,
                    Token(
                        _wrap(
                            consumed[0].payload + consumed[1].payload, width, True
                        )
                    ),
                )
            ]
        if op == NODE_MUL:
            return [
                (
                    0,
                    Token(
                        _wrap(
                            consumed[0].payload * consumed[1].payload, width, True
                        )
                    ),
                )
            ]
        if op == NODE_MAC:
            # NXD-1 is 8-bit multiply with 32-bit accumulate. An INT8 MAC
            # therefore accumulates in 32 bits, not 8. GAP-27.
            acc_width = 4 if node.record.precision == PREC_INT8 else width
            return [
                (
                    0,
                    Token(
                        _wrap(
                            consumed[0].payload * consumed[1].payload
                            + consumed[2].payload,
                            acc_width,
                            True,
                        )
                    ),
                )
            ]
        if op == NODE_RELU:
            return [(0, Token(_wrap(max(0, consumed[0].payload), width, True)))]
        if op == NODE_COPY:
            return [
                (
                    0,
                    Token(
                        consumed[0].payload,
                        TOKEN_READY,
                        consumed[0].token_type,
                    ),
                )
            ]
        if op == NODE_LOAD:
            addr = consumed[0].payload
            self._check_access(graph, node, addr, width, write=False)
            try:
                raw = self.memory.read(addr, width)
            except MemFault as exc:
                raise _NodeFault(FAULT_LOAD_MEMORY) from exc
            value = int.from_bytes(raw, "little", signed=True)
            return [(0, Token(_wrap(value, width, True)))]
        if op == NODE_STORE:
            addr = consumed[0].payload
            value = consumed[1].payload
            self._check_access(graph, node, addr, width, write=True)
            try:
                self.memory.write(
                    addr,
                    width,
                    int(value & ((1 << (width * 8)) - 1)).to_bytes(width, "little"),
                )
            except MemFault as exc:
                raise _NodeFault(FAULT_STORE_MEMORY) from exc
            return []
        if op == NODE_DMA:
            if len(node.opcode_config) < 20:
                raise _NodeFault(FAULT_DMA_CONFIG)
            src = int.from_bytes(node.opcode_config[0:8], "little")
            dst = int.from_bytes(node.opcode_config[8:16], "little")
            length = int.from_bytes(node.opcode_config[16:20], "little")
            self._check_access(graph, node, src, length, write=False)
            self._check_access(graph, node, dst, length, write=True)
            try:
                data = self.memory.read(src, length)
                self.memory.write(dst, length, data)
            except MemFault as exc:
                raise _NodeFault(FAULT_DMA_MEMORY) from exc
            return [(0, Token(length, TOKEN_READY, TOKEN_TYPE_COMPLETION))]
        if op == NODE_BARRIER:
            return [
                (i, Token(consumed[i].payload)) for i in range(node.record.output_count)
            ]
        if op == NODE_FENCE:
            return [(0, Token(consumed[0].payload))]
        if op == NODE_SINK:
            return []
        raise _NodeFault(99)

    def _check_access(
        self, graph: Graph, node: NodeRuntime, addr: int, length: int, write: bool
    ) -> None:
        perm = PERM_W if write else PERM_R
        if self.window_checker is not None:
            if not self.window_checker(addr, length, perm):
                raise _NodeFault(FAULT_WINDOW)
        elif self.windows is not None:
            if not window_check(self.windows, addr, length, perm):
                raise _NodeFault(FAULT_WINDOW)
        if not node.ranges:
            return
        for r in node.ranges:
            if r.base <= addr and addr + length <= r.base + r.length:
                need = 2 if write else 1
                if not (r.flags & need):
                    raise _NodeFault(FAULT_RANGE_PERMISSION)
                return
        raise _NodeFault(FAULT_RANGE_BOUNDS)


class _NodeFault(Exception):
    def __init__(self, code: int):
        self.code = code
        super().__init__(f"node fault {code}")


def _wrap(value: int, width: int, signed: bool) -> int:
    bits = width * 8
    value &= (1 << bits) - 1
    if signed and value & (1 << (bits - 1)):
        value -= 1 << bits
    return value


def _overlap(a_base: int, a_len: int, b_base: int, b_len: int) -> bool:
    return a_base < b_base + b_len and b_base < a_base + a_len


def _has_cycle(nodes: Sequence[NodeRecord], edges: Sequence[EdgeRecord]) -> bool:
    ids = {n.node_id for n in nodes}
    indeg = {nid: 0 for nid in ids}
    adj: Dict[int, List[int]] = {nid: [] for nid in ids}
    for e in edges:
        if e.src_node in ids and e.dst_node in ids:
            adj[e.src_node].append(e.dst_node)
            indeg[e.dst_node] += 1
    q = deque(sorted(nid for nid, d in indeg.items() if d == 0))
    seen = 0
    while q:
        cur = q.popleft()
        seen += 1
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                q.append(nxt)
    return seen != len(ids)
