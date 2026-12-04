"""Tests for the NUL-D v0.1 reference model.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).

SPEC: docs/architecture/DATAFLOW_ARCHITECTURE.md §3-§6
"""

import unittest

from models.common.nulcommon import (
    BAD_ADDRESS,
    BAD_DEPENDENCY,
    BAD_LENGTH,
    BAD_PERMISSION,
    CANCELED,
    FAULT,
    Memory,
    NOT_SUPPORTED,
    OK,
    PERM_R,
    PERM_W,
    TOKEN_CONSUMED,
    TOKEN_POISON,
    TOKEN_TYPE_COMPLETION,
    TOKEN_TYPE_SCALAR,
    Window,
    crc32_ieee,
)
from models.nuld.nuld_model import (
    EDGE_RECORD_SIZE,
    GRAPH_COMPLETION_SIZE,
    GRAPH_FLAG_ALLOW_PARTIAL,
    GRAPH_HEADER_SIZE,
    GRAPH_STATUS_CANCELED,
    GRAPH_STATUS_FAULT,
    GRAPH_STATUS_OK,
    NODE_ADD,
    NODE_BARRIER,
    NODE_CONST,
    NODE_CONTROL,
    NODE_COPY,
    NODE_DMA,
    NODE_FENCE,
    NODE_LOAD,
    NODE_SOURCE,
    NODE_STORE,
    NODE_SUBGRAPH,
    NODE_RECORD_SIZE,
    NODE_STATUS_CANCELED,
    NODE_STATUS_DONE,
    NODE_STATUS_FAULTED,
    PREC_DEFAULT,
    PREC_INT8,
    PREC_INT32,
    GraphAdmissionError,
    GraphBuilder,
    NulD,
    Range,
    Token,
    parse_completion,
    parse_edge,
    parse_header,
    parse_node,
    parse_token,
    serialize_completion,
    serialize_edge,
    serialize_header,
    serialize_node,
    serialize_token,
    GraphCompletion,
    GraphHeader,
    NodeRecord,
    EdgeRecord,
    TokenRecord,
)

BASE = 0x0002_0000
SCRATCH = 0x0003_0000


def default_windows():
    return [Window(0x0002_0000, 0x0003_8000, PERM_R | PERM_W)]


def new_mem():
    return Memory()


def recompute_checksum(mem, built):
    header = parse_header(mem, built.header_addr)
    raw = bytearray(mem.read(built.header_addr, GRAPH_HEADER_SIZE))
    raw[0x40:0x44] = b"\x00\x00\x00\x00"
    node_bytes = mem.read(
        header.node_table_addr, header.node_count * NODE_RECORD_SIZE
    )
    edge_bytes = mem.read(
        header.edge_table_addr, header.edge_count * EDGE_RECORD_SIZE
    )
    crc = crc32_ieee(bytes(raw) + node_bytes + edge_bytes)
    mem.write_u32(built.header_addr + 0x40, crc)
    built.header.checksum = crc
    return crc


def patch_header(mem, built, *, checksum=True, **fields):
    header = parse_header(mem, built.header_addr)
    for key, value in fields.items():
        setattr(header, key, value)
    mem.write(built.header_addr, GRAPH_HEADER_SIZE, serialize_header(header))
    if checksum:
        recompute_checksum(mem, built)


def patch_node(mem, built, index, *, checksum=True, **fields):
    addr = built.header.node_table_addr + index * NODE_RECORD_SIZE
    node = parse_node(mem, addr)
    for key, value in fields.items():
        setattr(node, key, value)
    mem.write(addr, NODE_RECORD_SIZE, serialize_node(node))
    if checksum:
        recompute_checksum(mem, built)


def patch_edge(mem, built, index, *, checksum=True, **fields):
    addr = built.header.edge_table_addr + index * EDGE_RECORD_SIZE
    edge = parse_edge(mem, addr)
    for key, value in fields.items():
        setattr(edge, key, value)
    mem.write(addr, EDGE_RECORD_SIZE, serialize_edge(edge))
    if checksum:
        recompute_checksum(mem, built)


def simple_add(
    mem,
    *,
    flags=0,
    graph_id=1,
    context_id=0,
    precision=PREC_INT32,
    priority=0,
    a=10,
    b=20,
):
    builder = GraphBuilder()
    src_a = builder.add_source(a, precision=precision)
    src_b = builder.add_source(b, precision=precision)
    add = builder.add_add(precision=precision, priority=priority)
    sink = builder.add_sink()
    builder.add_edge(src_a, add, 0, 0)
    builder.add_edge(src_b, add, 0, 1)
    builder.add_edge(add, sink, 0, 0)
    built = builder.build(
        mem, BASE, graph_id=graph_id, context_id=context_id, flags=flags
    )
    return builder, built, src_a, src_b, add, sink


def two_chain(mem, *, flags=0):
    builder = GraphBuilder()
    src_a = builder.add_source(1, priority=10)
    sink_a = builder.add_sink()
    builder.add_edge(src_a, sink_a, 0, 0)
    src_b = builder.add_source(2, priority=0)
    sink_b = builder.add_sink()
    builder.add_edge(src_b, sink_b, 0, 0)
    built = builder.build(mem, BASE, flags=flags)
    return builder, built, src_a, sink_a, src_b, sink_b


class FormatTests(unittest.TestCase):
    def test_header_round_trip(self):
        header = GraphHeader(
            flags=GRAPH_FLAG_ALLOW_PARTIAL,
            node_count=3,
            edge_count=2,
            token_count=2,
            node_table_addr=0x20080,
            edge_table_addr=0x20100,
            token_pool_addr=0x20200,
            completion_addr=0x20300,
            graph_id=7,
            context_id=2,
            checksum=0xDEADBEEF,
            reserved_tail=b"\x00" * 28,
        )
        raw = serialize_header(header)
        self.assertEqual(len(raw), GRAPH_HEADER_SIZE)
        mem = new_mem()
        mem.write(BASE, len(raw), raw)
        self.assertEqual(parse_header(mem, BASE), header)

    def test_node_round_trip(self):
        node = NodeRecord(
            node_id=5,
            opcode=NODE_ADD,
            flags=0,
            input_count=2,
            output_count=1,
            engine_class=2,
            precision=PREC_INT8,
            config_addr=0x30000,
            config_size=32,
            estimated_cycles=4,
            energy_hint_uJ=9,
            priority=3,
        )
        raw = serialize_node(node)
        self.assertEqual(len(raw), NODE_RECORD_SIZE)
        mem = new_mem()
        mem.write(SCRATCH, len(raw), raw)
        self.assertEqual(parse_node(mem, SCRATCH), node)

    def test_edge_round_trip(self):
        edge = EdgeRecord(
            src_node=1,
            src_port=0,
            dst_port=1,
            dst_node=2,
            token_type=2,
            buffer_depth=3,
            flags=1,
            token_index_base=4,
        )
        raw = serialize_edge(edge)
        self.assertEqual(len(raw), EDGE_RECORD_SIZE)
        mem = new_mem()
        mem.write(SCRATCH, len(raw), raw)
        self.assertEqual(parse_edge(mem, SCRATCH), edge)

    def test_token_round_trip(self):
        token = TokenRecord(
            token_id=1,
            node_id=2,
            port=3,
            state=TOKEN_CONSUMED,
            refcount=1,
            generation=9,
            payload=0x1122_3344,
        )
        raw = serialize_token(token)
        mem = new_mem()
        mem.write(SCRATCH, len(raw), raw)
        self.assertEqual(parse_token(mem, SCRATCH), token)

    def test_completion_round_trip(self):
        completion = GraphCompletion(
            graph_id=4,
            status=OK,
            error_node=0,
            completed_nodes=3,
            total_nodes=3,
            cycles=9,
            energy_uJ=0,
        )
        raw = serialize_completion(completion)
        self.assertEqual(len(raw), GRAPH_COMPLETION_SIZE)
        mem = new_mem()
        mem.write(SCRATCH, len(raw), raw)
        self.assertEqual(parse_completion(mem, SCRATCH), completion)

    def test_builder_token_slots_are_disjoint(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(1)
        copy = builder.add_copy()
        sink = builder.add_sink()
        builder.add_edge(src, copy, 0, 0, buffer_depth=2)
        builder.add_edge(copy, sink, 0, 0, buffer_depth=3)
        built = builder.build(mem, BASE)
        self.assertEqual(built.edges[0].token_index_base, 0)
        self.assertEqual(built.edges[1].token_index_base, 2)
        self.assertEqual(built.header.token_count, 5)
        d = NulD(mem, default_windows())
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(graph.status, GRAPH_STATUS_OK)

    def test_builder_checksum_matches(self):
        mem = new_mem()
        _, built, *_ = simple_add(mem)
        header = parse_header(mem, built.header_addr)
        raw = bytearray(mem.read(built.header_addr, GRAPH_HEADER_SIZE))
        raw[0x40:0x44] = b"\x00\x00\x00\x00"
        nodes = mem.read(
            header.node_table_addr, header.node_count * NODE_RECORD_SIZE
        )
        edges = mem.read(
            header.edge_table_addr, header.edge_count * EDGE_RECORD_SIZE
        )
        self.assertEqual(
            header.checksum, crc32_ieee(bytes(raw) + nodes + edges)
        )

    def test_graph_memory_ranges_include_metadata_and_data(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(SCRATCH)
        load = builder.add_load([Range(SCRATCH, 4, 1)])
        sink = builder.add_sink()
        builder.add_edge(src, load, 0, 0)
        builder.add_edge(load, sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows())
        ranges = d.graph_memory_ranges(built.header_addr)
        self.assertIn((built.header_addr, GRAPH_HEADER_SIZE, PERM_R), ranges)
        self.assertIn((SCRATCH, 4, PERM_R), ranges)
        self.assertIn(
            (built.completion_addr, GRAPH_COMPLETION_SIZE, PERM_W), ranges
        )


class AdmissionHeaderTests(unittest.TestCase):
    def setUp(self):
        self.mem = new_mem()
        self.builder, self.built, *self.ids = simple_add(self.mem)
        self.d = NulD(self.mem, default_windows())

    def test_valid_graph_admits(self):
        graph = self.d.admit(self.built.header_addr)
        self.assertEqual(graph.status, "RUNNING")
        self.assertFalse(graph.done)

    def test_bad_magic(self):
        patch_header(self.mem, self.built, magic=0x12345678)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_bad_version(self):
        patch_header(self.mem, self.built, version=2)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_bad_header_size(self):
        patch_header(self.mem, self.built, header_size=64)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_reserved_graph_flag(self):
        patch_header(self.mem, self.built, flags=2)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_reserved_header_word(self):
        patch_header(self.mem, self.built, reserved_3e=1)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_reserved_header_tail(self):
        patch_header(self.mem, self.built, reserved_tail=b"\x01" + b"\x00" * 27)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_checksum_mismatch(self):
        addr = self.built.header.node_table_addr
        self.mem.write_u8(addr + 0x0C, 9)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_node_limit(self):
        patch_header(self.mem, self.built, checksum=False, node_count=97)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_edge_limit(self):
        patch_header(self.mem, self.built, checksum=False, edge_count=193)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_token_limit(self):
        patch_header(self.mem, self.built, checksum=False, token_count=193)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_empty_graph(self):
        mem = new_mem()
        builder = GraphBuilder()
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_misaligned_header(self):
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr + 1)
        self.assertEqual(ctx.exception.status, BAD_ADDRESS)

    def test_upper_address_bits_rejected(self):
        patch_header(
            self.mem, self.built, checksum=False, node_table_addr=0x1_0000_0000
        )
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_ADDRESS)

    def test_graph_id_mismatch(self):
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr, expected_graph_id=99)
        self.assertEqual(ctx.exception.status, BAD_DEPENDENCY)

    def test_context_id_mismatch(self):
        with self.assertRaises(GraphAdmissionError) as ctx:
            self.d.admit(self.built.header_addr, expected_context_id=2)
        self.assertEqual(ctx.exception.status, BAD_DEPENDENCY)


class AdmissionGraphTests(unittest.TestCase):
    def setUp(self):
        self.mem = new_mem()

    def _admit(self, builder, windows=None):
        built = builder.build(self.mem, BASE)
        d = NulD(self.mem, windows if windows is not None else default_windows())
        return d.admit(built.header_addr)

    def test_duplicate_node_id(self):
        builder, built, *_ = simple_add(self.mem)
        patch_node(self.mem, built, 1, node_id=0)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_DEPENDENCY)

    def test_edge_missing_node(self):
        builder, built, *_ = simple_add(self.mem)
        patch_edge(self.mem, built, 0, src_node=99)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_DEPENDENCY)

    def test_source_port_out_of_range(self):
        builder, built, *_ = simple_add(self.mem)
        patch_edge(self.mem, built, 0, src_port=1)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_destination_port_out_of_range(self):
        builder, built, *_ = simple_add(self.mem)
        patch_edge(self.mem, built, 0, dst_port=2)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_reserved_token_type(self):
        builder, built, *_ = simple_add(self.mem)
        patch_edge(self.mem, built, 0, token_type=5)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_zero_buffer_depth(self):
        builder, built, *_ = simple_add(self.mem)
        patch_edge(self.mem, built, 0, buffer_depth=0)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_reserved_edge_flag(self):
        builder, built, *_ = simple_add(self.mem)
        patch_edge(self.mem, built, 0, flags=4)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_overlapping_token_slots(self):
        builder, built, *_ = simple_add(self.mem)
        patch_edge(self.mem, built, 1, token_index_base=0)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_duplicate_edge(self):
        builder = GraphBuilder()
        src = builder.add_source(1)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        builder.add_edge(src, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_two_edges_into_one_input(self):
        builder = GraphBuilder()
        src_a = builder.add_source(1)
        src_b = builder.add_source(2)
        sink = builder.add_sink()
        builder.add_edge(src_a, sink, 0, 0)
        builder.add_edge(src_b, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_unconnected_input(self):
        builder = GraphBuilder()
        src = builder.add_source(1)
        add = builder.add_add()
        sink = builder.add_sink()
        builder.add_edge(src, add, 0, 0)
        builder.add_edge(add, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_cycle_rejected(self):
        builder = GraphBuilder()
        src = builder.add_source(1)
        add = builder.add_add()
        copy = builder.add_copy()
        sink = builder.add_sink()
        builder.add_edge(src, add, 0, 0)
        builder.add_edge(copy, add, 0, 1)
        builder.add_edge(add, copy, 0, 0)
        builder.add_edge(copy, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_DEPENDENCY)

    def test_no_source(self):
        builder = GraphBuilder()
        copy_a = builder.add_copy()
        copy_b = builder.add_copy()
        builder.add_edge(copy_a, copy_b, 0, 0)
        builder.add_edge(copy_b, copy_a, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_const_not_supported(self):
        builder = GraphBuilder()
        const = builder.add_const(5)
        sink = builder.add_sink()
        builder.add_edge(const, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_subgraph_not_supported(self):
        builder = GraphBuilder()
        src = builder.add_source(1)
        sub = builder.add_node(NODE_SUBGRAPH, 1, 1)
        sink = builder.add_sink()
        builder.add_edge(src, sub, 0, 0)
        builder.add_edge(sub, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_control_not_supported(self):
        builder = GraphBuilder()
        src = builder.add_source(1)
        ctrl = builder.add_node(NODE_CONTROL, 1, 1)
        sink = builder.add_sink()
        builder.add_edge(src, ctrl, 0, 0)
        builder.add_edge(ctrl, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_unknown_opcode(self):
        builder = GraphBuilder()
        src = builder.add_source(1)
        bad = builder.add_node(0x99, 1, 1)
        sink = builder.add_sink()
        builder.add_edge(src, bad, 0, 0)
        builder.add_edge(bad, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_fp32_precision_not_supported(self):
        builder = GraphBuilder()
        src = builder.add_source(1, precision=4)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_unsupported_engine(self):
        builder = GraphBuilder()
        src = builder.add_source(1, engine_class=3)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_node_port_limit(self):
        builder = GraphBuilder()
        builder.add_node(NODE_BARRIER, 9, 9)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_reserved_node_flag(self):
        builder = GraphBuilder()
        src = builder.add_source(1, flags=0x10)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_side_effect_requires_no_cancel(self):
        builder = GraphBuilder()
        src = builder.add_source(1, flags=1)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_side_effect_forbids_idempotent(self):
        builder = GraphBuilder()
        src = builder.add_source(1, flags=1 | 2 | 4)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_arity_mismatch(self):
        builder = GraphBuilder()
        builder.add_node(NODE_ADD, 1, 1)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_dma_wrong_engine(self):
        builder = GraphBuilder()
        src = builder.add_source(0)
        dma = builder.add_node(
            NODE_DMA,
            1,
            1,
            engine_class=2,
            opcode_config=b"\x00" * 20,
        )
        sink = builder.add_sink()
        builder.add_edge(src, dma, 0, 0)
        builder.add_edge(dma, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_dma_config_too_small(self):
        builder = GraphBuilder()
        src = builder.add_source(0)
        dma = builder.add_node(
            NODE_DMA, 1, 1, engine_class=5, opcode_config=b"\x00" * 8
        )
        sink = builder.add_sink()
        builder.add_edge(src, dma, 0, 0)
        builder.add_edge(dma, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_dma_source_range_rejected(self):
        builder = GraphBuilder()
        src = builder.add_source(0)
        dma = builder.add_dma(0x5000_0000, SCRATCH, 4, [])
        sink = builder.add_sink()
        builder.add_edge(src, dma, 0, 0)
        builder.add_edge(dma, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_ADDRESS)

    def test_config_too_small(self):
        builder, built, *_ = simple_add(self.mem)
        patch_node(self.mem, built, 0, config_size=8)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_config_range_table_out_of_bounds(self):
        builder, built, *_ = simple_add(self.mem)
        source_node = parse_node(self.mem, built.header.node_table_addr)
        self.mem.write_u32(source_node.config_addr + 4, 0x1000)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_config_reserved_nonzero(self):
        builder, built, *_ = simple_add(self.mem)
        source_node = parse_node(self.mem, built.header.node_table_addr)
        self.mem.write_u32(source_node.config_addr + 12, 1)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_declared_range_zero_length(self):
        builder = GraphBuilder()
        src = builder.add_source(SCRATCH)
        load = builder.add_load([Range(SCRATCH, 4, 1)])
        sink = builder.add_sink()
        builder.add_edge(src, load, 0, 0)
        builder.add_edge(load, sink, 0, 0)
        built = builder.build(self.mem, BASE)
        load_node = parse_node(
            self.mem, built.header.node_table_addr + 1 * NODE_RECORD_SIZE
        )
        self.mem.write_u32(load_node.config_addr + 16 + 8, 0)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_declared_range_overflow(self):
        builder = GraphBuilder()
        src = builder.add_source(SCRATCH)
        load = builder.add_load([Range(0xFFFF_F000, 0x2000, 1)])
        sink = builder.add_sink()
        builder.add_edge(src, load, 0, 0)
        builder.add_edge(load, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_ADDRESS)

    def test_declared_range_outside_window(self):
        builder = GraphBuilder()
        src = builder.add_source(SCRATCH)
        load = builder.add_load([Range(0x5000_0000, 4, 1)])
        sink = builder.add_sink()
        builder.add_edge(src, load, 0, 0)
        builder.add_edge(load, sink, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_ADDRESS)

    def test_declared_range_missing_permission(self):
        builder = GraphBuilder()
        src = builder.add_source(SCRATCH)
        store = builder.add_store([Range(SCRATCH, 4, 2)])
        val = builder.add_source(1)
        builder.add_edge(src, store, 0, 0)
        builder.add_edge(val, store, 0, 1)
        windows = [
            Window(0x0002_0000, 0x0003_0000, PERM_R | PERM_W),
            Window(SCRATCH, SCRATCH + 0x8000, PERM_R),
        ]
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder, windows)
        self.assertEqual(ctx.exception.status, BAD_PERMISSION)

    def test_config_overlaps_metadata(self):
        builder, built, *_ = simple_add(self.mem)
        patch_node(self.mem, built, 0, config_addr=built.header_addr)
        d = NulD(self.mem, default_windows())
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_ADDRESS)

    def test_exclusive_range_overlap(self):
        builder = GraphBuilder()
        src_a = builder.add_source(1, ranges=[Range(SCRATCH, 4, 1 | 4)])
        src_b = builder.add_source(2, ranges=[Range(SCRATCH, 4, 1)])
        sink_a = builder.add_sink()
        sink_b = builder.add_sink()
        builder.add_edge(src_a, sink_a, 0, 0)
        builder.add_edge(src_b, sink_b, 0, 0)
        with self.assertRaises(GraphAdmissionError) as ctx:
            self._admit(builder)
        self.assertEqual(ctx.exception.status, BAD_DEPENDENCY)

    def test_completion_read_only_window(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(1)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        built = builder.build(mem, BASE, completion_addr=SCRATCH + 0x1000)
        windows = [
            Window(0x0002_0000, 0x0003_0000, PERM_R | PERM_W),
            Window(SCRATCH, SCRATCH + 0x8000, PERM_R),
        ]
        d = NulD(mem, windows)
        with self.assertRaises(GraphAdmissionError) as ctx:
            d.admit(built.header_addr)
        self.assertEqual(ctx.exception.status, BAD_PERMISSION)


class ExecutionTests(unittest.TestCase):
    def _run(self, mem, builder, *, windows=None, **kwargs):
        built = builder.build(mem, BASE, **kwargs)
        d = NulD(mem, windows if windows is not None else default_windows())
        graph = d.admit(built.header_addr)
        d.run(graph)
        return d, graph, built

    def test_add_executes(self):
        mem = new_mem()
        builder, built, src_a, src_b, add, sink = simple_add(mem)
        d, graph, _ = self._run(mem, builder)
        self.assertEqual(graph.status, GRAPH_STATUS_OK)
        self.assertEqual(graph.completion.status, OK)
        self.assertEqual(graph.completion.completed_nodes, 4)
        self.assertEqual(graph.nodes[sink].consumed[0].payload, 30)
        self.assertEqual(graph.nodes[add].consumed[0].state, TOKEN_CONSUMED)

    def test_mac_executes(self):
        mem = new_mem()
        builder = GraphBuilder()
        s0 = builder.add_source(2, precision=PREC_INT32)
        s1 = builder.add_source(3, precision=PREC_INT32)
        s2 = builder.add_source(4, precision=PREC_INT32)
        mac = builder.add_mac(precision=PREC_INT32)
        sink = builder.add_sink()
        builder.add_edge(s0, mac, 0, 0)
        builder.add_edge(s1, mac, 0, 1)
        builder.add_edge(s2, mac, 0, 2)
        builder.add_edge(mac, sink, 0, 0)
        d, graph, _ = self._run(mem, builder)
        self.assertEqual(graph.nodes[sink].consumed[0].payload, 10)

    def test_relu_clamps_negative(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(-5, precision=PREC_INT32)
        relu = builder.add_relu(precision=PREC_INT32)
        sink = builder.add_sink()
        builder.add_edge(src, relu, 0, 0)
        builder.add_edge(relu, sink, 0, 0)
        d, graph, _ = self._run(mem, builder)
        self.assertEqual(graph.nodes[sink].consumed[0].payload, 0)

    def test_int8_wraps(self):
        mem = new_mem()
        builder = GraphBuilder()
        src_a = builder.add_source(100, precision=PREC_INT8)
        src_b = builder.add_source(100, precision=PREC_INT8)
        add = builder.add_add(precision=PREC_INT8)
        sink = builder.add_sink()
        builder.add_edge(src_a, add, 0, 0)
        builder.add_edge(src_b, add, 0, 1)
        builder.add_edge(add, sink, 0, 0)
        d, graph, _ = self._run(mem, builder)
        self.assertEqual(graph.nodes[sink].consumed[0].payload, -56)

    def test_store_then_load(self):
        mem = new_mem()
        builder = GraphBuilder()
        addr_store = builder.add_source(SCRATCH, precision=PREC_INT32)
        value = builder.add_source(0x1234, precision=PREC_INT32)
        store = builder.add_store([Range(SCRATCH, 4, 2)], precision=PREC_INT32)
        addr_load = builder.add_source(SCRATCH, precision=PREC_INT32)
        load = builder.add_load([Range(SCRATCH, 4, 1)], precision=PREC_INT32)
        sink = builder.add_sink()
        builder.add_edge(addr_store, store, 0, 0)
        builder.add_edge(value, store, 0, 1)
        builder.add_edge(addr_load, load, 0, 0)
        builder.add_edge(load, sink, 0, 0)
        d, graph, _ = self._run(mem, builder)
        self.assertEqual(graph.status, GRAPH_STATUS_OK)
        self.assertEqual(mem.read_u32(SCRATCH), 0x1234)
        self.assertEqual(graph.nodes[sink].consumed[0].payload, 0x1234)

    def test_dma_copies_and_reports_completion(self):
        mem = new_mem()
        mem.write(SCRATCH, 8, b"ABCDEFGH")
        builder = GraphBuilder()
        src = builder.add_source(0, precision=PREC_INT32)
        dma = builder.add_dma(
            SCRATCH,
            SCRATCH + 0x100,
            8,
            [Range(SCRATCH, 8, 1), Range(SCRATCH + 0x100, 8, 2)],
            precision=PREC_INT32,
        )
        sink = builder.add_sink()
        builder.add_edge(src, dma, 0, 0)
        builder.add_edge(dma, sink, 0, 0)
        d, graph, _ = self._run(mem, builder)
        self.assertEqual(mem.read(SCRATCH + 0x100, 8), b"ABCDEFGH")
        token = graph.nodes[sink].consumed[0]
        self.assertEqual(token.payload, 8)
        self.assertEqual(token.token_type, TOKEN_TYPE_COMPLETION)

    def test_barrier_releases_all_outputs(self):
        mem = new_mem()
        builder = GraphBuilder()
        s0 = builder.add_source(11, precision=PREC_INT32)
        s1 = builder.add_source(22, precision=PREC_INT32)
        barrier = builder.add_barrier(2)
        sink0 = builder.add_sink()
        sink1 = builder.add_sink()
        builder.add_edge(s0, barrier, 0, 0)
        builder.add_edge(s1, barrier, 0, 1)
        builder.add_edge(barrier, sink0, 0, 0)
        builder.add_edge(barrier, sink1, 1, 0)
        d, graph, _ = self._run(mem, builder)
        self.assertEqual(graph.nodes[sink0].consumed[0].payload, 11)
        self.assertEqual(graph.nodes[sink1].consumed[0].payload, 22)

    def test_fanout_copies_token(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(7)
        sink_a = builder.add_sink()
        sink_b = builder.add_sink()
        builder.add_edge(src, sink_a, 0, 0)
        builder.add_edge(src, sink_b, 0, 0)
        d, graph, _ = self._run(mem, builder)
        self.assertEqual(graph.nodes[sink_a].consumed[0].payload, 7)
        self.assertEqual(graph.nodes[sink_b].consumed[0].payload, 7)

    def test_completion_record_written(self):
        mem = new_mem()
        builder, built, *_ = simple_add(mem)
        d, graph, _ = self._run(mem, builder)
        record = parse_completion(mem, built.completion_addr)
        self.assertEqual(record, graph.completion)
        self.assertEqual(record.status, OK)
        self.assertEqual(record.energy_uJ, 0)
        self.assertEqual(record.total_nodes, 4)
        self.assertEqual(record.cycles, graph.cycles)

    def test_priority_dispatch(self):
        mem = new_mem()
        builder = GraphBuilder()
        low = builder.add_source(1, priority=0)
        sink_low = builder.add_sink()
        builder.add_edge(low, sink_low, 0, 0)
        high = builder.add_source(2, priority=10)
        sink_high = builder.add_sink()
        builder.add_edge(high, sink_high, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows(), pe_count=1)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(graph.nodes[high].start_tick, 0)
        self.assertEqual(graph.nodes[low].start_tick, 1)

    def test_engine_capacity_queues(self):
        mem = new_mem()
        builder = GraphBuilder()
        sources = []
        for i in range(5):
            src = builder.add_source(i)
            sink = builder.add_sink()
            builder.add_edge(src, sink, 0, 0)
            sources.append(src)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows(), pe_count=4)
        graph = d.admit(built.header_addr)
        d.run(graph)
        starts = sorted(graph.nodes[s].start_tick for s in sources)
        self.assertEqual(starts, [0, 0, 0, 0, 1])

    def test_overlapping_write_ranges_serialize(self):
        mem = new_mem()
        builder = GraphBuilder()
        a1 = builder.add_source(SCRATCH)
        d1 = builder.add_source(1)
        st1 = builder.add_store([Range(SCRATCH, 4, 2)])
        a2 = builder.add_source(SCRATCH)
        d2 = builder.add_source(2)
        st2 = builder.add_store([Range(SCRATCH, 4, 2)])
        builder.add_edge(a1, st1, 0, 0)
        builder.add_edge(d1, st1, 0, 1)
        builder.add_edge(a2, st2, 0, 0)
        builder.add_edge(d2, st2, 0, 1)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows(), pe_count=4)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertLessEqual(graph.nodes[st1].finish_tick, graph.nodes[st2].start_tick)

    def test_disjoint_write_ranges_run_concurrently(self):
        mem = new_mem()
        builder = GraphBuilder()
        a1 = builder.add_source(SCRATCH)
        d1 = builder.add_source(1)
        st1 = builder.add_store([Range(SCRATCH, 4, 2)])
        a2 = builder.add_source(SCRATCH + 0x100)
        d2 = builder.add_source(2)
        st2 = builder.add_store([Range(SCRATCH + 0x100, 4, 2)])
        builder.add_edge(a1, st1, 0, 0)
        builder.add_edge(d1, st1, 0, 1)
        builder.add_edge(a2, st2, 0, 0)
        builder.add_edge(d2, st2, 0, 1)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows(), pe_count=4)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(
            graph.nodes[st1].start_tick, graph.nodes[st2].start_tick
        )

    def test_fence_waits_for_inflight_memory(self):
        mem = new_mem()
        builder = GraphBuilder()
        a1 = builder.add_source(SCRATCH)
        d1 = builder.add_source(1)
        store = builder.add_store([Range(SCRATCH, 4, 2)], priority=10)
        fence_src = builder.add_source(0)
        fence = builder.add_fence()
        sink = builder.add_sink()
        builder.add_edge(a1, store, 0, 0)
        builder.add_edge(d1, store, 0, 1)
        builder.add_edge(fence_src, fence, 0, 0)
        builder.add_edge(fence, sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows(), pe_count=4)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertLessEqual(graph.nodes[store].finish_tick, graph.nodes[fence].start_tick)

    def test_fence_orders_store_before_load(self):
        mem = new_mem()
        builder = GraphBuilder()
        addr = builder.add_source(SCRATCH, precision=PREC_INT32)
        value = builder.add_source(0x55AA, precision=PREC_INT32)
        store = builder.add_store(
            [Range(SCRATCH, 4, 2)], precision=PREC_INT32, priority=10
        )
        fence_src = builder.add_source(SCRATCH, precision=PREC_INT32)
        fence = builder.add_fence()
        load = builder.add_load(
            [Range(SCRATCH, 4, 1)], precision=PREC_INT32
        )
        sink = builder.add_sink()
        builder.add_edge(addr, store, 0, 0)
        builder.add_edge(value, store, 0, 1)
        builder.add_edge(fence_src, fence, 0, 0)
        builder.add_edge(fence, load, 0, 0)
        builder.add_edge(load, sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows(), pe_count=4)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(graph.nodes[sink].consumed[0].payload, 0x55AA)

    def test_fences_serialize(self):
        mem = new_mem()
        builder = GraphBuilder()
        src_a = builder.add_source(1)
        fence_a = builder.add_fence(priority=10)
        sink_a = builder.add_sink()
        builder.add_edge(src_a, fence_a, 0, 0)
        builder.add_edge(fence_a, sink_a, 0, 0)
        src_b = builder.add_source(2)
        fence_b = builder.add_fence(priority=0)
        sink_b = builder.add_sink()
        builder.add_edge(src_b, fence_b, 0, 0)
        builder.add_edge(fence_b, sink_b, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows(), pe_count=4)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertLessEqual(
            graph.nodes[fence_a].finish_tick, graph.nodes[fence_b].start_tick
        )

    def test_load_unmapped_faults(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(0x5000_0000, precision=PREC_INT32)
        load = builder.add_load([], precision=PREC_INT32)
        sink = builder.add_sink()
        builder.add_edge(src, load, 0, 0)
        builder.add_edge(load, sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(graph.status, GRAPH_STATUS_FAULT)
        self.assertEqual(graph.completion.status, FAULT)
        self.assertEqual(graph.completion.error_node, load)
        self.assertEqual(graph.nodes[load].status, NODE_STATUS_FAULTED)

    def test_store_window_permission_faults_at_runtime(self):
        mem = new_mem()
        builder = GraphBuilder()
        addr = builder.add_source(SCRATCH, precision=PREC_INT32)
        value = builder.add_source(1, precision=PREC_INT32)
        store = builder.add_store([], precision=PREC_INT32)
        builder.add_edge(addr, store, 0, 0)
        builder.add_edge(value, store, 0, 1)
        built = builder.build(mem, BASE)
        windows = [
            Window(0x0002_0000, 0x0003_0000, PERM_R | PERM_W),
            Window(SCRATCH, SCRATCH + 0x8000, PERM_R),
        ]
        d = NulD(mem, windows)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(graph.status, GRAPH_STATUS_FAULT)
        self.assertEqual(graph.nodes[store].fault_code, 10)

    def test_store_outside_declared_range_faults(self):
        mem = new_mem()
        builder = GraphBuilder()
        addr = builder.add_source(SCRATCH + 0x10, precision=PREC_INT32)
        value = builder.add_source(1, precision=PREC_INT32)
        store = builder.add_store([Range(SCRATCH, 4, 2)], precision=PREC_INT32)
        builder.add_edge(addr, store, 0, 0)
        builder.add_edge(value, store, 0, 1)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows())
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(graph.status, GRAPH_STATUS_FAULT)
        self.assertEqual(graph.nodes[store].fault_code, 13)

    def test_fault_cancels_whole_graph_by_default(self):
        mem = new_mem()
        builder = GraphBuilder()
        bad_src = builder.add_source(0x5000_0000, precision=PREC_INT32, priority=10)
        bad_load = builder.add_load([], precision=PREC_INT32)
        bad_sink = builder.add_sink()
        builder.add_edge(bad_src, bad_load, 0, 0)
        builder.add_edge(bad_load, bad_sink, 0, 0)
        good_src = builder.add_source(1, priority=0)
        good_sink = builder.add_sink()
        builder.add_edge(good_src, good_sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, pe_count=1)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(graph.status, GRAPH_STATUS_FAULT)
        self.assertEqual(graph.nodes[good_sink].status, NODE_STATUS_CANCELED)
        self.assertLess(graph.completion.completed_nodes, graph.completion.total_nodes)

    def test_allow_partial_completes_independent_subgraph(self):
        mem = new_mem()
        builder = GraphBuilder()
        bad_src = builder.add_source(0x5000_0000, precision=PREC_INT32, priority=10)
        bad_load = builder.add_load([], precision=PREC_INT32)
        bad_sink = builder.add_sink()
        builder.add_edge(bad_src, bad_load, 0, 0)
        builder.add_edge(bad_load, bad_sink, 0, 0)
        good_src = builder.add_source(1, priority=0)
        good_sink = builder.add_sink()
        builder.add_edge(good_src, good_sink, 0, 0)
        built = builder.build(mem, BASE, flags=GRAPH_FLAG_ALLOW_PARTIAL)
        d = NulD(mem, pe_count=1)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(graph.status, GRAPH_STATUS_FAULT)
        self.assertEqual(graph.nodes[good_sink].status, NODE_STATUS_DONE)
        self.assertEqual(graph.nodes[bad_sink].status, NODE_STATUS_CANCELED)

    def test_error_abort_overrides_allow_partial(self):
        mem = new_mem()
        builder = GraphBuilder()
        bad_src = builder.add_source(0x5000_0000, precision=PREC_INT32, priority=10)
        bad_load = builder.add_load([], precision=PREC_INT32)
        bad_sink = builder.add_sink()
        builder.add_edge(bad_src, bad_load, 0, 0)
        builder.add_edge(bad_load, bad_sink, 0, 0)
        good_src = builder.add_source(1, priority=0)
        good_sink = builder.add_sink()
        builder.add_edge(good_src, good_sink, 0, 0)
        built = builder.build(mem, BASE, flags=GRAPH_FLAG_ALLOW_PARTIAL)
        d = NulD(mem, pe_count=1)
        graph = d.admit(built.header_addr, error_abort=True)
        d.run(graph)
        self.assertEqual(graph.nodes[good_sink].status, NODE_STATUS_CANCELED)

    def test_cancel_is_idempotent_and_waits_for_running(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(1, estimated_cycles=10)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, pe_count=1)
        graph = d.admit(built.header_addr)
        d.step(graph, 2)
        self.assertEqual(graph.nodes[src].status, "RUNNING")
        d.cancel(graph)
        d.cancel(graph)
        self.assertFalse(graph.finalized)
        d.run(graph)
        self.assertEqual(graph.status, GRAPH_STATUS_CANCELED)
        self.assertEqual(graph.completion.status, CANCELED)
        self.assertEqual(graph.nodes[src].status, NODE_STATUS_DONE)
        self.assertEqual(graph.nodes[sink].status, NODE_STATUS_CANCELED)

    def test_poison_input_faults_consumer(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(1)
        copy = builder.add_copy()
        sink = builder.add_sink()
        edge = builder.add_edge(src, copy, 0, 0)
        builder.add_edge(copy, sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows())
        graph = d.admit(built.header_addr)
        graph.edges[edge].tokens.append(
            Token(0, TOKEN_POISON, TOKEN_TYPE_SCALAR, 0, 0)
        )
        d.run(graph)
        self.assertEqual(graph.status, GRAPH_STATUS_FAULT)
        self.assertEqual(graph.nodes[copy].status, NODE_STATUS_FAULTED)
        self.assertEqual(graph.nodes[copy].fault_code, 20)

    def test_poison_propagates_on_flagged_edge(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(0x5000_0000, precision=PREC_INT32, priority=10)
        load = builder.add_load([], precision=PREC_INT32)
        copy = builder.add_copy()
        sink = builder.add_sink()
        builder.add_edge(src, load, 0, 0)
        edge = builder.add_edge(load, copy, 0, 0, flags=2)
        builder.add_edge(copy, sink, 0, 0)
        built = builder.build(mem, BASE, flags=GRAPH_FLAG_ALLOW_PARTIAL)
        d = NulD(mem)
        graph = d.admit(built.header_addr)
        d.run(graph)
        self.assertEqual(graph.status, GRAPH_STATUS_FAULT)
        self.assertEqual(len(graph.edges[edge].tokens), 1)
        self.assertEqual(graph.edges[edge].tokens[0].state, TOKEN_POISON)

    def test_max_cycles_guard(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(1, estimated_cycles=100)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, pe_count=1)
        graph = d.admit(built.header_addr)
        with self.assertRaises(RuntimeError):
            d.run(graph, max_cycles=5)

    def test_completion_written_once(self):
        mem = new_mem()
        builder, built, *_ = simple_add(mem)
        d, graph, _ = self._run(mem, builder)
        first = mem.read(built.completion_addr, GRAPH_COMPLETION_SIZE)
        d.run(graph)
        d.step(graph, 5)
        self.assertEqual(mem.read(built.completion_addr, GRAPH_COMPLETION_SIZE), first)

    def test_token_pool_records_track_lifecycle(self):
        mem = new_mem()
        builder = GraphBuilder()
        src_a = builder.add_source(0x1234)
        src_b = builder.add_source(1, estimated_cycles=5)
        add = builder.add_add()
        sink = builder.add_sink()
        source_edge = builder.add_edge(src_a, add, 0, 0)
        builder.add_edge(src_b, add, 0, 1)
        builder.add_edge(add, sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows())
        graph = d.admit(built.header_addr)
        d.step(graph, 2)
        # src_a has produced a READY token; ADD is still waiting on src_b.
        ready = graph.edges[source_edge].tokens[0]
        ready_addr = (
            built.header.token_pool_addr
            + (built.edges[source_edge].token_index_base + ready.slot) * 32
        )
        ready_record = parse_token(mem, ready_addr)
        self.assertEqual(ready_record.state, 1)
        self.assertEqual(ready_record.payload, 0x1234)
        d.run(graph)
        consumed = graph.nodes[add].consumed[0]
        consumed_addr = (
            built.header.token_pool_addr
            + (built.edges[source_edge].token_index_base + consumed.slot) * 32
        )
        self.assertEqual(parse_token(mem, consumed_addr).state, TOKEN_CONSUMED)
        self.assertEqual(graph.status, GRAPH_STATUS_OK)

    def test_int8_mac_accumulates_in_32_bits(self):
        mem = new_mem()
        builder = GraphBuilder()
        s0 = builder.add_source(100, precision=PREC_INT8)
        s1 = builder.add_source(100, precision=PREC_INT8)
        s2 = builder.add_source(0, precision=PREC_INT8)
        mac = builder.add_mac(precision=PREC_INT8)
        sink = builder.add_sink()
        builder.add_edge(s0, mac, 0, 0)
        builder.add_edge(s1, mac, 0, 1)
        builder.add_edge(s2, mac, 0, 2)
        builder.add_edge(mac, sink, 0, 0)
        d, graph, _ = self._run(mem, builder)
        self.assertEqual(graph.nodes[sink].consumed[0].payload, 10000)

    def test_buffer_token_payload_is_opaque(self):
        mem = new_mem()
        builder = GraphBuilder()
        src = builder.add_source(1)
        copy = builder.add_copy()
        sink = builder.add_sink()
        edge = builder.add_edge(src, copy, 0, 0)
        builder.add_edge(copy, sink, 0, 0)
        built = builder.build(mem, BASE)
        d = NulD(mem, default_windows())
        graph = d.admit(built.header_addr)
        payload = (SCRATCH & 0xFFFF_FFFF) | (16 << 32)
        graph.edges[edge].tokens.append(
            Token(payload, 1, 2, 0, 0)  # READY, BUFFER
        )
        d.run(graph)
        self.assertEqual(graph.nodes[sink].consumed[0].token_type, 2)
        self.assertEqual(graph.nodes[sink].consumed[0].payload, payload)


if __name__ == "__main__":
    unittest.main()
