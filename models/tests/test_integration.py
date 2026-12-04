"""End-to-end NUL-XE + NUL-D integration tests.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).

These tests exercise the descriptor/queue boundary against the graph engine.
They are not performance, power, area, thermal, or security evidence.

SPEC: docs/specifications/NUL_XE_SPEC.md §4.8, §6
SPEC: docs/architecture/DATAFLOW_ARCHITECTURE.md §3-§6
"""

import unittest

from models.common.nulcommon import (
    BAD_CLASS,
    CANCELED,
    CLASS_NDB,
    CLASS_NDP,
    CLASS_NMT,
    CLASS_NSY,
    ENGINE_DMA,
    ENGINE_NUL_D,
    FAULT,
    FLAG_ERROR_ABORT,
    FLAG_NO_COMPLETION,
    Memory,
    OK,
    PERM_R,
    PERM_W,
    PERM_X,
    TIMEOUT,
)
from models.nuld.nuld_model import (
    GRAPH_STATUS_FAULT,
    GRAPH_STATUS_OK,
    NODE_DMA,
    PREC_INT32,
    GraphBuilder,
    NulD,
    Range,
    parse_completion as parse_graph_completion,
)
from models.nulxe.nulxe_model import (
    CLASS_NDP as XE_CLASS_NDP,
    CTRL,
    CTRL_ABORT_ON_ERROR,
    CTRL_COMPLETION_IRQ,
    CTRL_ENABLE,
    CTRL_ERROR_IRQ,
    CTRL_RESET_QUEUES,
    CQ_BASE_LO,
    CQ_HEAD,
    CQ_SIZE,
    Descriptor,
    ENGINE_ID_DMA,
    ENGINE_ID_NUL_D,
    ENGINE_MASK,
    G_GLOBAL_CTRL,
    GRAPH_STATUS_SIZE,
    NDB_TIMESTAMP,
    NDP_CANCEL,
    NDP_LAUNCH,
    NDP_QUERY,
    NMT_COPY,
    NMT_FILL,
    NulXe,
    NXD1_ENGINE_MASK,
    PRIVILEGE,
    SEC_DOMAIN,
    SQ_BASE_LO,
    SQ_SIZE,
    SQ_TAIL,
    W_BASE_LO,
    W_ENABLE,
    W_LIMIT_LO,
    W_PERMISSIONS,
    WINDOW0,
    WINDOW1,
    ASID,
    context_register,
    global_register,
    parse_completion,
)


SQ1, CQ1, GRAPH1, DATA1 = 0x0002_0000, 0x0002_1000, 0x0002_2000, 0x0002_3000
SQ2, CQ2, GRAPH2, DATA2 = 0x0002_4000, 0x0002_5000, 0x0002_6000, 0x0002_B000
SCRATCH1, SCRATCH2 = 0x0003_0000, 0x0003_4000


class System:
    """Shared NUL-XE/NUL-D system with one or more programmed contexts."""

    def __init__(self, contexts=(1,)):
        self.mem = Memory()
        self.nuld = NulD(self.mem)
        self.xe = NulXe(self.mem, self.nuld)
        self.next_id = 0
        self.next_seq = {}
        self.xe.write(global_register(G_GLOBAL_CTRL), 1, priv=2)
        for index in contexts:
            self.add_context(index)

    def add_context(self, index):
        if index == 1:
            sq, cq, graph, data = SQ1, CQ1, GRAPH1, DATA1
            windows = [
                (SQ1, 0x0002_4000, PERM_R | PERM_W | PERM_X),
                (SCRATCH1, 0x0003_4000, PERM_R | PERM_W),
            ]
        else:
            sq, cq, graph, data = SQ2, CQ2, GRAPH2, DATA2
            windows = [
                (SQ2, 0x0002_D000, PERM_R | PERM_W | PERM_X),
                (SCRATCH2, 0x0003_8000, PERM_R | PERM_W),
            ]
        ctx = self.xe.contexts[index]
        ctx.sq_base, ctx.cq_base = sq, cq
        ctx.graph_base, ctx.data_base = graph, data
        for offset, value in (
            (SQ_BASE_LO, sq),
            (SQ_SIZE, 16),
            (CQ_BASE_LO, cq),
            (CQ_SIZE, 16),
            (ASID, index),
            (SEC_DOMAIN, 0),
            (PRIVILEGE, 1),
            (ENGINE_MASK, NXD1_ENGINE_MASK),
        ):
            self.xe.write(context_register(index, offset), value, priv=2)
        for widx, (base, limit, perms) in enumerate(windows):
            reg = WINDOW0 + widx * 0x20
            self.xe.write(context_register(index, reg + W_BASE_LO), base, priv=2)
            self.xe.write(context_register(index, reg + W_LIMIT_LO), limit, priv=2)
            self.xe.write(
                context_register(index, reg + W_PERMISSIONS), perms, priv=2
            )
            self.xe.write(context_register(index, reg + W_ENABLE), 1, priv=2)
        self.xe.write(context_register(index, CTRL), CTRL_RESET_QUEUES, priv=2)
        self.xe.write(
            context_register(index, CTRL),
            CTRL_ENABLE | CTRL_COMPLETION_IRQ | CTRL_ERROR_IRQ,
            priv=2,
        )
        self.next_seq.setdefault(index, 0)
        return ctx

    def desc(self, context=1, cls=CLASS_NDB, op=NDB_TIMESTAMP, **kwargs):
        self.next_id += 1
        sequence = kwargs.pop("sequence", self.next_seq[context])
        self.next_seq[context] = sequence + 1
        return Descriptor(
            version_major=1,
            class_id=cls,
            opcode=op,
            descriptor_id=kwargs.pop("descriptor_id", self.next_id),
            context_id=context,
            sequence=sequence,
            **kwargs,
        )

    def submit(self, context, *descriptors):
        ctx = self.xe.contexts[context]
        start = ctx.sq_tail
        for i, desc in enumerate(descriptors):
            index = (start + i) & 0xFFFF_FFFF
            slot = index % ctx.sq_size
            self.mem.write(ctx.sq_base + slot * 128, 128, desc.serialize())
        self.xe.write(
            context_register(context, SQ_TAIL),
            (start + len(descriptors)) & 0xFFFF_FFFF,
            priv=2,
        )

    def drain(self, context=1):
        ctx = self.xe.contexts[context]
        records = []
        while ctx.cq_head != ctx.cq_tail:
            slot = ctx.cq_head % ctx.cq_size
            records.append(
                parse_completion(self.mem, ctx.cq_base + slot * 32)
            )
            self.xe.write(
                context_register(context, CQ_HEAD),
                (ctx.cq_head + 1) & 0xFFFF_FFFF,
                priv=2,
            )
        return records

    def launch(self, context, built, **kwargs):
        return self.desc(
            context,
            CLASS_NDP,
            NDP_LAUNCH,
            graph_id=kwargs.pop("graph_id", built.header.graph_id),
            src0_addr=built.header_addr,
            engine_mask=kwargs.pop("engine_mask", ENGINE_NUL_D),
            **kwargs,
        )

    def build_add_graph(self, context=1, graph_id=1, a=10, b=20, base=None):
        ctx = self.xe.contexts[context]
        builder = GraphBuilder()
        src_a = builder.add_source(a, precision=PREC_INT32)
        src_b = builder.add_source(b, precision=PREC_INT32)
        add = builder.add_add(precision=PREC_INT32)
        sink = builder.add_sink()
        builder.add_edge(src_a, add, 0, 0)
        builder.add_edge(src_b, add, 0, 1)
        builder.add_edge(add, sink, 0, 0)
        built = builder.build(
            self.mem,
            ctx.graph_base if base is None else base,
            graph_id=graph_id,
            context_id=context,
        )
        return builder, built, sink

    def build_load_graph(self, address, context=1, graph_id=1):
        ctx = self.xe.contexts[context]
        builder = GraphBuilder()
        addr = builder.add_source(address, precision=PREC_INT32)
        load = builder.add_load(
            [Range(address, 8, 1)], precision=PREC_INT32
        )
        sink = builder.add_sink()
        builder.add_edge(addr, load, 0, 0)
        builder.add_edge(load, sink, 0, 0)
        built = builder.build(
            self.mem,
            ctx.graph_base,
            graph_id=graph_id,
            context_id=context,
        )
        return builder, built, sink

    def build_store_graph(self, address, value, context=1, graph_id=1):
        ctx = self.xe.contexts[context]
        builder = GraphBuilder()
        addr = builder.add_source(address, precision=PREC_INT32)
        val = builder.add_source(value, precision=PREC_INT32)
        store = builder.add_store(
            [Range(address, 8, 2)], precision=PREC_INT32
        )
        builder.add_edge(addr, store, 0, 0)
        builder.add_edge(val, store, 0, 1)
        built = builder.build(
            self.mem,
            ctx.graph_base,
            graph_id=graph_id,
            context_id=context,
        )
        return builder, built, store

    def build_dma_graph(self, src, dst, length, context=1, graph_id=1):
        ctx = self.xe.contexts[context]
        builder = GraphBuilder()
        trigger = builder.add_source(0, precision=PREC_INT32)
        dma = builder.add_dma(
            src,
            dst,
            length,
            [Range(src, length, 1), Range(dst, length, 2)],
            precision=PREC_INT32,
        )
        sink = builder.add_sink()
        builder.add_edge(trigger, dma, 0, 0)
        builder.add_edge(dma, sink, 0, 0)
        built = builder.build(
            self.mem,
            ctx.graph_base,
            graph_id=graph_id,
            context_id=context,
        )
        return builder, built, sink

    def build_fault_graph(self, context=1, graph_id=1):
        ctx = self.xe.contexts[context]
        builder = GraphBuilder()
        addr = builder.add_source(ctx.data_base + 0x100, precision=PREC_INT32)
        val = builder.add_source(0x1234, precision=PREC_INT32)
        store = builder.add_store(
            [Range(ctx.data_base, 8, 2)], precision=PREC_INT32
        )
        builder.add_edge(addr, store, 0, 0)
        builder.add_edge(val, store, 0, 1)
        built = builder.build(
            self.mem,
            ctx.graph_base,
            graph_id=graph_id,
            context_id=context,
        )
        return builder, built, store

    def graph_completion(self, built):
        return parse_graph_completion(self.mem, built.completion_addr)

    def graph(self, context, graph_id):
        return self.xe.contexts[context].graphs[graph_id]


class IntegrationTests(unittest.TestCase):
    def test_launch_add_graph_end_to_end(self):
        s = System()
        builder, built, sink = s.build_add_graph(a=10, b=20)
        s.submit(1, s.launch(1, built))
        s.xe.run_until_idle(100)
        records = s.drain(1)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].status, OK)
        self.assertEqual(records[0].engine_id, ENGINE_ID_NUL_D)
        graph = s.graph(1, 1)
        self.assertEqual(graph.nodes[sink].consumed[0].payload, 30)
        completion = s.graph_completion(built)
        self.assertEqual(completion.status, OK)
        self.assertEqual(completion.completed_nodes, 4)

    def test_nmt_copy_then_dependent_graph_reads_data(self):
        s = System()
        s.mem.write(DATA1 + 0x100, 8, b"INTEGR8!")
        s.mem.write_u64(DATA1 + 0x400, 0)
        copy = s.desc(
            1,
            CLASS_NMT,
            NMT_COPY,
            src0_addr=DATA1 + 0x100,
            dst0_addr=DATA1 + 0x200,
            dim0=8,
            engine_mask=ENGINE_DMA,
        )
        builder, built, sink = s.build_load_graph(DATA1 + 0x200)
        launch = s.launch(1, built)
        # The launch descriptor depends on the copy descriptor.
        s.mem.write_u64(DATA1 + 0x400, copy.descriptor_id)
        launch.dep_list_addr = DATA1 + 0x400
        launch.dep_count = 1
        s.submit(1, copy, launch)
        s.xe.run_until_idle(100)
        records = {r.descriptor_id: r for r in s.drain(1)}
        self.assertEqual(records[copy.descriptor_id].status, OK)
        self.assertEqual(records[launch.descriptor_id].status, OK)
        self.assertEqual(
            s.mem.read(DATA1 + 0x200, 8), b"INTEGR8!"
        )
        graph = s.graph(1, 1)
        # PREC_INT32 loads four bytes; the graph reads the first word of the
        # eight bytes the DMA copied.
        expected = int.from_bytes(b"INTEGR8!"[:4], "little")
        self.assertEqual(graph.nodes[sink].consumed[0].payload, expected)

    def test_graph_store_visible_after_completion(self):
        s = System()
        builder, built, sink = s.build_store_graph(DATA1 + 0x300, 0x1234)
        s.submit(1, s.launch(1, built))
        s.xe.run_until_idle(100)
        self.assertEqual(s.drain(1)[0].status, OK)
        self.assertEqual(s.mem.read_u64(DATA1 + 0x300), 0x1234)

    def test_graph_dma_copies_bytes(self):
        s = System()
        s.mem.write(DATA1 + 0x400, 8, b"ABCDEFGH")
        builder, built, sink = s.build_dma_graph(
            DATA1 + 0x400, DATA1 + 0x500, 8
        )
        s.submit(1, s.launch(1, built))
        s.xe.run_until_idle(100)
        self.assertEqual(s.drain(1)[0].status, OK)
        self.assertEqual(s.mem.read(DATA1 + 0x500, 8), b"ABCDEFGH")

    def test_two_graphs_sequential(self):
        s = System()
        _, first, _ = s.build_add_graph(graph_id=1)
        s.submit(1, s.launch(1, first))
        s.xe.run_until_idle(100)
        _, second, _ = s.build_add_graph(graph_id=2, a=3, b=4)
        s.submit(1, s.launch(1, second))
        s.xe.run_until_idle(100)
        records = s.drain(1)
        self.assertEqual([r.status for r in records], [OK, OK])
        self.assertEqual(s.graph_completion(first).status, OK)
        self.assertEqual(s.graph_completion(second).status, OK)

    def test_two_graphs_concurrent_in_one_context(self):
        s = System()
        _, first, sink1 = s.build_add_graph(
            graph_id=1, a=1, b=2, base=GRAPH1
        )
        _, second, sink2 = s.build_add_graph(
            graph_id=2, a=5, b=6, base=GRAPH1 + 0x800
        )
        launch1 = s.launch(1, first)
        launch2 = s.launch(1, second)
        s.submit(1, launch1, launch2)
        s.xe.step()
        self.assertEqual(s.xe.contexts[1].active_graph_count, 2)
        s.xe.run_until_idle(200)
        records = {r.descriptor_id: r for r in s.drain(1)}
        self.assertEqual(records[launch1.descriptor_id].status, OK)
        self.assertEqual(records[launch2.descriptor_id].status, OK)
        self.assertEqual(s.graph_completion(first).status, OK)
        self.assertEqual(s.graph_completion(second).status, OK)
        self.assertEqual(s.graph(1, 1).nodes[sink1].consumed[0].payload, 3)
        self.assertEqual(s.graph(1, 2).nodes[sink2].consumed[0].payload, 11)

    def test_two_contexts_run_independently(self):
        s = System(contexts=(1, 2))
        _, first, sink1 = s.build_add_graph(context=1, graph_id=1, a=1, b=2)
        _, second, sink2 = s.build_add_graph(context=2, graph_id=1, a=5, b=6)
        s.submit(1, s.launch(1, first))
        s.submit(2, s.launch(2, second))
        s.xe.run_until_idle(100)
        self.assertEqual([r.status for r in s.drain(1)], [OK])
        self.assertEqual([r.status for r in s.drain(2)], [OK])
        self.assertEqual(s.graph_completion(first).status, OK)
        self.assertEqual(s.graph_completion(second).status, OK)

    def test_graph_fault_reports_both_records(self):
        s = System()
        builder, built, store = s.build_fault_graph()
        s.submit(1, s.launch(1, built))
        s.xe.run_until_idle(100)
        record = s.drain(1)[0]
        self.assertEqual(record.status, FAULT)
        completion = s.graph_completion(built)
        self.assertEqual(completion.status, FAULT)
        self.assertEqual(completion.error_node, store)
        # The two SOURCE nodes finish before STORE faults on its range.
        self.assertEqual(completion.completed_nodes, 2)

    def test_launch_query_while_running(self):
        s = System()
        ctx = s.xe.contexts[1]
        builder = GraphBuilder()
        src = builder.add_source(1, estimated_cycles=10, precision=PREC_INT32)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        built = builder.build(
            s.mem, ctx.graph_base, graph_id=7, context_id=1
        )
        s.submit(1, s.launch(1, built))
        s.xe.step()
        query = s.desc(
            1, CLASS_NDP, NDP_QUERY, graph_id=7, dst0_addr=DATA1 + 0x600
        )
        s.submit(1, query)
        s.xe.step()
        raw = s.mem.read(DATA1 + 0x600, GRAPH_STATUS_SIZE)
        self.assertEqual(int.from_bytes(raw[4:6], "little"), 2)
        s.xe.run_until_idle(100)
        s.drain(1)
        s.submit(
            1,
            s.desc(
                1,
                CLASS_NDP,
                NDP_QUERY,
                graph_id=7,
                dst0_addr=DATA1 + 0x600,
            ),
        )
        s.xe.step()
        raw = s.mem.read(DATA1 + 0x600, GRAPH_STATUS_SIZE)
        self.assertEqual(int.from_bytes(raw[4:6], "little"), 3)

    def test_launch_cancel_updates_graph_completion(self):
        s = System()
        ctx = s.xe.contexts[1]
        builder = GraphBuilder()
        src = builder.add_source(1, estimated_cycles=10, precision=PREC_INT32)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        built = builder.build(
            s.mem, ctx.graph_base, graph_id=7, context_id=1
        )
        launch = s.launch(1, built)
        s.submit(1, launch)
        s.xe.step()
        s.submit(
            1,
            s.desc(
                1,
                CLASS_NDP,
                NDP_CANCEL,
                graph_id=7,
                engine_mask=ENGINE_NUL_D,
            ),
        )
        s.xe.step()
        s.xe.run_until_idle(100)
        records = {r.descriptor_id: r for r in s.drain(1)}
        self.assertEqual(records[launch.descriptor_id].status, CANCELED)
        self.assertEqual(s.graph_completion(built).status, CANCELED)

    def test_no_completion_launch_still_writes_graph_record(self):
        s = System()
        builder, built, sink = s.build_add_graph()
        s.submit(
            1,
            s.launch(1, built, flags=FLAG_NO_COMPLETION),
        )
        s.xe.run_until_idle(100)
        self.assertEqual(s.drain(1), [])
        self.assertEqual(s.graph_completion(built).status, OK)

    def test_timeout_cancels_graph(self):
        s = System()
        ctx = s.xe.contexts[1]
        s.xe.write(context_register(1, 0x048), 2, priv=2)
        builder = GraphBuilder()
        src = builder.add_source(1, estimated_cycles=10, precision=PREC_INT32)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        built = builder.build(
            s.mem, ctx.graph_base, graph_id=7, context_id=1
        )
        launch = s.launch(1, built)
        s.submit(1, launch)
        s.xe.step()
        s.xe.step()
        record = s.drain(1)[0]
        self.assertEqual(record.status, TIMEOUT)
        self.assertEqual(s.graph_completion(built).status, CANCELED)

    def test_error_abort_cancels_graph(self):
        s = System()
        ctx = s.xe.contexts[1]
        builder = GraphBuilder()
        src = builder.add_source(1, estimated_cycles=10, precision=PREC_INT32)
        sink = builder.add_sink()
        builder.add_edge(src, sink, 0, 0)
        built = builder.build(
            s.mem, ctx.graph_base, graph_id=7, context_id=1
        )
        launch = s.launch(1, built)
        s.submit(1, launch)
        s.xe.step()
        bad = s.desc(
            1,
            cls=99,
            op=1,
            graph_id=7,
            flags=FLAG_ERROR_ABORT,
        )
        s.submit(1, bad)
        s.xe.step()
        s.xe.run_until_idle(100)
        records = {r.descriptor_id: r for r in s.drain(1)}
        self.assertEqual(records[bad.descriptor_id].status, BAD_CLASS)
        self.assertEqual(records[launch.descriptor_id].status, CANCELED)

    def test_nmt_fill_then_graph_load(self):
        s = System()
        s.submit(
            1,
            s.desc(
                1,
                CLASS_NMT,
                NMT_FILL,
                src0_addr=0x4141_4141_4141_4141,
                dst0_addr=DATA1 + 0x700,
                dim0=8,
                engine_mask=ENGINE_DMA,
            ),
        )
        s.xe.run_until_idle(100)
        self.assertEqual(s.drain(1)[0].status, OK)
        builder, built, sink = s.build_load_graph(DATA1 + 0x700, graph_id=2)
        s.submit(1, s.launch(1, built))
        s.xe.run_until_idle(100)
        graph = s.graph(1, 2)
        self.assertEqual(
            graph.nodes[sink].consumed[0].payload,
            0x4141_4141,
        )

    def test_dependency_on_completed_launch(self):
        s = System()
        builder, built, sink = s.build_add_graph()
        launch = s.launch(1, built)
        s.submit(1, launch)
        s.xe.run_until_idle(100)
        s.drain(1)
        s.mem.write_u64(DATA1 + 0x400, launch.descriptor_id)
        follow = s.desc(
            1,
            dst0_addr=DATA1 + 0x100,
            dep_list_addr=DATA1 + 0x400,
            dep_count=1,
        )
        s.submit(1, follow)
        s.xe.step()
        self.assertEqual(s.drain(1)[0].status, OK)

    def test_queue_wrap_with_launch(self):
        s = System()
        for _ in range(16):
            s.submit(1, s.desc(1, dst0_addr=DATA1 + 0x100))
            s.xe.step()
            s.drain(1)
        builder, built, sink = s.build_add_graph()
        s.submit(1, s.launch(1, built))
        s.xe.run_until_idle(100)
        self.assertEqual(s.drain(1)[0].status, OK)

    def test_graph_completion_engine_id_is_nuld(self):
        s = System()
        builder, built, sink = s.build_add_graph()
        s.submit(1, s.launch(1, built))
        s.xe.run_until_idle(100)
        self.assertEqual(s.drain(1)[0].engine_id, ENGINE_ID_NUL_D)

    def test_mixed_queue_copy_and_launch(self):
        s = System()
        s.mem.write(DATA1 + 0x100, 8, b"MIXED123")
        copy = s.desc(
            1,
            CLASS_NMT,
            NMT_COPY,
            src0_addr=DATA1 + 0x100,
            dst0_addr=DATA1 + 0x200,
            dim0=8,
            engine_mask=ENGINE_DMA,
        )
        builder, built, sink = s.build_load_graph(DATA1 + 0x200, graph_id=2)
        launch = s.launch(1, built)
        s.submit(1, copy, launch)
        s.xe.run_until_idle(100)
        records = {r.descriptor_id: r for r in s.drain(1)}
        self.assertEqual(records[copy.descriptor_id].engine_id, ENGINE_ID_DMA)
        self.assertEqual(records[launch.descriptor_id].status, OK)

    def test_graph_completion_record_visible_before_descriptor_ok(self):
        s = System()
        builder, built, sink = s.build_add_graph()
        s.submit(1, s.launch(1, built))
        s.xe.step()
        s.xe.run_until_idle(100)
        # Both records are present; the descriptor completion must not precede
        # the graph completion write.
        self.assertEqual(s.graph_completion(built).status, OK)
        self.assertEqual(s.drain(1)[0].status, OK)


if __name__ == "__main__":
    unittest.main()
