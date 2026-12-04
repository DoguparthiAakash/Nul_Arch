"""Seeded fuzz tests for the Phase 2a models.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).

Every test uses an explicit seed. A failure reports the seed and iteration so
the exact case can be reproduced. These tests check robustness and determinism;
they are not performance, power, area, thermal, or security evidence.

SPEC: docs/specifications/NUL_XE_SPEC.md §4, §6, §12
SPEC: docs/architecture/DATAFLOW_ARCHITECTURE.md §3-§6
"""

import random
import unittest

from models.common.nulcommon import (
    BAD_ADDRESS,
    BAD_CLASS,
    BAD_DEPENDENCY,
    BAD_LENGTH,
    BAD_OPCODE,
    BAD_PERMISSION,
    BAD_VERSION,
    CANCELED,
    CLASS_NDB,
    CLASS_NDP,
    CLASS_NMT,
    CLASS_NPR,
    CLASS_NSY,
    ENGINE_DMA,
    ENGINE_NUL_D,
    FAULT,
    FLAG_COMPLETION_IRQ,
    INTERNAL,
    Memory,
    NO_RESOURCE,
    NOT_SUPPORTED,
    NXD1_ENGINE_MASK,
    OK,
    TIMEOUT,
)
from models.nuld.nuld_model import (
    GRAPH_STATUS_OK,
    PREC_INT32,
    GraphBuilder,
    NulD,
    parse_completion as parse_graph_completion,
)
from models.nulxe.nulxe_model import (
    COMPLETION_SIZE,
    DESCRIPTOR_SIZE,
    Completion,
    Descriptor,
    NDB_MARKER,
    NDB_TIMESTAMP,
    NDP_CANCEL,
    NDP_QUERY,
    NDP_SIGNAL,
    NMT_COPY,
    NMT_FENCE,
    NMT_FILL,
    NMT_PREFETCH,
    NPR_QUERY_ENERGY,
    NSY_BARRIER,
    NSY_EVENT_SIGNAL,
    NSY_FENCE,
    parse_completion as parse_xe_completion,
)
from models.tests.test_integration import DATA1, System

KNOWN_STATUSES = {
    OK,
    BAD_VERSION,
    BAD_CLASS,
    BAD_OPCODE,
    BAD_LENGTH,
    BAD_ADDRESS,
    BAD_PERMISSION,
    BAD_DEPENDENCY,
    NO_RESOURCE,
    TIMEOUT,
    CANCELED,
    FAULT,
    NOT_SUPPORTED,
    INTERNAL,
}


def wrap32(value):
    return ((value + 0x8000_0000) & 0xFFFF_FFFF) - 0x8000_0000


def random_descriptor(rng):
    return Descriptor(
        version_major=rng.getrandbits(8),
        version_minor=rng.getrandbits(8),
        class_id=rng.getrandbits(8),
        opcode=rng.getrandbits(8),
        flags=rng.getrandbits(16),
        descriptor_len=rng.getrandbits(16),
        descriptor_id=rng.getrandbits(64),
        context_id=rng.getrandbits(16),
        graph_id=rng.getrandbits(32),
        stream_id=rng.getrandbits(16),
        priority=rng.getrandbits(8),
        qos=rng.getrandbits(8),
        sequence=rng.getrandbits(32),
        completion_slot=rng.getrandbits(16),
        src0_addr=rng.getrandbits(64),
        src1_addr=rng.getrandbits(64),
        dst0_addr=rng.getrandbits(64),
        dst1_addr=rng.getrandbits(64),
        dim0=rng.getrandbits(32),
        dim1=rng.getrandbits(32),
        dim2=rng.getrandbits(32),
        dim3=rng.getrandbits(32),
        stride0=rng.getrandbits(32),
        stride1=rng.getrandbits(32),
        stride2=rng.getrandbits(32),
        stride3=rng.getrandbits(32),
        elem_type=rng.getrandbits(8),
        precision=rng.getrandbits(8),
        layout=rng.getrandbits(8),
        rank=rng.getrandbits(8),
        reduction=rng.getrandbits(8),
        activation=rng.getrandbits(8),
        reserved_66=rng.getrandbits(16),
        dep_list_addr=rng.getrandbits(64),
        dep_count=rng.getrandbits(16),
        engine_mask=rng.getrandbits(32),
        fence_flags=rng.getrandbits(8),
        security_domain=rng.getrandbits(8),
        energy_budget_uJ=rng.getrandbits(16),
        deadline_ms=rng.getrandbits(16),
        power_hint=rng.getrandbits(8),
        dvfs_class=rng.getrandbits(8),
        privilege=rng.getrandbits(8),
        reserved_7f=rng.getrandbits(8),
    )


def random_completion(rng):
    return Completion(
        descriptor_id=rng.getrandbits(64),
        sequence=rng.getrandbits(32),
        status=rng.getrandbits(16),
        engine_id=rng.getrandbits(8),
        flags=rng.getrandbits(8),
        timestamp=rng.getrandbits(64),
        fault_code=rng.getrandbits(16),
        fault_info=rng.getrandbits(16),
        bytes_done=rng.getrandbits(32),
    )


class DescriptorRoundTripFuzzTests(unittest.TestCase):
    SEED = 0x5EED_0001

    def test_random_descriptors_round_trip(self):
        rng = random.Random(self.SEED)
        for iteration in range(200):
            with self.subTest(seed=self.SEED, iteration=iteration):
                desc = random_descriptor(rng)
                raw = desc.serialize()
                self.assertEqual(len(raw), DESCRIPTOR_SIZE)
                self.assertEqual(Descriptor.parse_bytes(raw), desc)

    def test_random_completions_round_trip(self):
        rng = random.Random(self.SEED + 1)
        mem = Memory()
        for iteration in range(200):
            with self.subTest(seed=self.SEED + 1, iteration=iteration):
                record = random_completion(rng)
                raw = record.serialize()
                self.assertEqual(len(raw), COMPLETION_SIZE)
                mem.write(DATA1 + 0x1000, COMPLETION_SIZE, raw)
                self.assertEqual(
                    parse_xe_completion(mem, DATA1 + 0x1000), record
                )


class DescriptorMutationFuzzTests(unittest.TestCase):
    SEED = 0x5EED_0010
    ITERATIONS = 120

    def test_mutated_descriptors_never_crash_the_model(self):
        rng = random.Random(self.SEED)
        for iteration in range(self.ITERATIONS):
            with self.subTest(seed=self.SEED, iteration=iteration):
                s = System()
                desc = s.desc(1, dst0_addr=DATA1 + 0x100)
                raw = bytearray(desc.serialize())
                for _ in range(rng.randrange(1, 5)):
                    index = rng.randrange(DESCRIPTOR_SIZE)
                    raw[index] ^= 1 << rng.randrange(8)
                mutated = Descriptor.parse_bytes(bytes(raw))
                s.submit(1, mutated)
                for _ in range(8):
                    s.xe.step()
                records = s.drain(1)
                self.assertLessEqual(
                    len(records),
                    1,
                    f"seed={self.SEED} iteration={iteration}",
                )
                for record in records:
                    self.assertIn(
                        record.status,
                        KNOWN_STATUSES,
                        f"seed={self.SEED} iteration={iteration}",
                    )

    def test_mutated_graph_header_never_crashes_the_model(self):
        rng = random.Random(self.SEED + 1)
        for iteration in range(40):
            with self.subTest(seed=self.SEED + 1, iteration=iteration):
                s = System()
                _, built, _ = s.build_add_graph()
                raw = bytearray(s.mem.read(built.header_addr, 96))
                for _ in range(rng.randrange(1, 4)):
                    raw[rng.randrange(96)] ^= 1 << rng.randrange(8)
                s.mem.write(built.header_addr, 96, bytes(raw))
                s.submit(1, s.launch(1, built))
                s.xe.step()
                records = s.drain(1)
                self.assertLessEqual(
                    len(records),
                    1,
                    f"seed={self.SEED + 1} iteration={iteration}",
                )
                for record in records:
                    self.assertIn(
                        record.status,
                        KNOWN_STATUSES,
                        f"seed={self.SEED + 1} iteration={iteration}",
                    )


class RandomDescriptorSequenceFuzzTests(unittest.TestCase):
    SEED = 0x5EED_0020
    ITERATIONS = 150

    def random_supported(self, s, rng):
        cls = rng.choice(
            [CLASS_NDB, CLASS_NDP, CLASS_NMT, CLASS_NPR, CLASS_NSY]
        )
        dst = DATA1 + 0x100 + 8 * rng.randrange(0, 0x1E0)
        src = DATA1 + 0x100 + 8 * rng.randrange(0, 0x1E0)
        flags = rng.choice([0, 0, FLAG_COMPLETION_IRQ])
        kwargs = dict(flags=flags, dst0_addr=dst)
        if cls == CLASS_NDB:
            op = rng.choice([NDB_TIMESTAMP, NDB_MARKER])
            if op == NDB_MARKER:
                kwargs["src0_addr"] = src
                kwargs["dim0"] = rng.randrange(1, 9)
            return cls, op, kwargs
        if cls == CLASS_NDP:
            op = rng.choice([NDP_QUERY, NDP_CANCEL, NDP_SIGNAL])
            kwargs["graph_id"] = rng.randrange(1, 8)
            if op == NDP_SIGNAL:
                kwargs["stream_id"] = rng.randrange(0, 4)
                kwargs["dim0"] = rng.getrandbits(32)
            if op in (NDP_QUERY, NDP_CANCEL):
                kwargs["engine_mask"] = ENGINE_NUL_D
            return cls, op, kwargs
        if cls == CLASS_NMT:
            op = rng.choice(
                [NMT_COPY, NMT_FILL, NMT_PREFETCH, NMT_FENCE]
            )
            kwargs["engine_mask"] = ENGINE_DMA
            if op == NMT_COPY:
                kwargs["src0_addr"] = src
                kwargs["dst0_addr"] = dst
                kwargs["dim0"] = rng.randrange(1, 17)
            elif op == NMT_FILL:
                kwargs["src0_addr"] = rng.getrandbits(64)
                kwargs["dst0_addr"] = dst
                kwargs["dim0"] = rng.randrange(1, 17)
            elif op == NMT_PREFETCH:
                kwargs["src0_addr"] = src
                kwargs["dim0"] = rng.randrange(1, 17)
            return cls, op, kwargs
        if cls == CLASS_NPR:
            return cls, NPR_QUERY_ENERGY, kwargs
        op = rng.choice([NSY_FENCE, NSY_BARRIER, NSY_EVENT_SIGNAL])
        if op == NSY_BARRIER:
            kwargs["dim0"] = rng.randrange(1, 5)
            kwargs["dim1"] = 1
        elif op == NSY_EVENT_SIGNAL:
            kwargs["src0_addr"] = src
            kwargs["dim0"] = rng.getrandbits(32)
        return cls, op, kwargs

    def test_random_supported_descriptors_complete(self):
        rng = random.Random(self.SEED)
        for iteration in range(self.ITERATIONS):
            with self.subTest(seed=self.SEED, iteration=iteration):
                s = System()
                cls, op, kwargs = self.random_supported(s, rng)
                desc = s.desc(1, cls, op, **kwargs)
                s.submit(1, desc)
                for _ in range(200):
                    if (
                        not s.xe.contexts[1].inflight
                        and not s.xe.contexts[1].active_graphs
                        and not s.xe.contexts[1].pending_records
                    ):
                        break
                    s.xe.step()
                records = s.drain(1)
                self.assertEqual(
                    len(records),
                    1,
                    f"seed={self.SEED} iteration={iteration} "
                    f"class={cls} opcode={op}",
                )
                self.assertEqual(
                    records[0].descriptor_id,
                    desc.descriptor_id,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertIn(
                    records[0].status,
                    KNOWN_STATUSES,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    s.xe.contexts[1].inflight_count,
                    0,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    s.xe.contexts[1].active_graph_count,
                    0,
                    f"seed={self.SEED} iteration={iteration}",
                )


class GraphDagFuzzTests(unittest.TestCase):
    SEED = 0x5EED_0030
    ITERATIONS = 80

    def build_and_run(self, rng):
        mem = Memory()
        builder = GraphBuilder()
        values = {}
        producers = []
        for _ in range(rng.randrange(2, 5)):
            value = rng.randrange(0, 1 << 31)
            node = builder.add_source(value, precision=PREC_INT32)
            values[node] = wrap32(value)
            producers.append(node)
        for _ in range(rng.randrange(4, 13)):
            op = rng.choice(["add", "add", "mul", "relu", "copy"])
            if op in ("add", "mul"):
                a = rng.choice(producers)
                b = rng.choice(producers)
                node = (
                    builder.add_add(precision=PREC_INT32)
                    if op == "add"
                    else builder.add_mul(precision=PREC_INT32)
                )
                builder.add_edge(a, node, 0, 0)
                builder.add_edge(b, node, 0, 1)
                if op == "add":
                    values[node] = wrap32(values[a] + values[b])
                else:
                    values[node] = wrap32(values[a] * values[b])
            elif op == "relu":
                a = rng.choice(producers)
                node = builder.add_relu(precision=PREC_INT32)
                builder.add_edge(a, node, 0, 0)
                values[node] = wrap32(max(0, values[a]))
            else:
                a = rng.choice(producers)
                node = builder.add_copy(precision=PREC_INT32)
                builder.add_edge(a, node, 0, 0)
                values[node] = values[a]
            producers.append(node)
        sink = builder.add_sink()
        builder.add_edge(producers[-1], sink, 0, 0)
        values[sink] = values[producers[-1]]
        built = builder.build(mem, DATA1 + 0x1000, graph_id=1, context_id=0)
        engine = NulD(mem)
        graph = engine.admit(built.header_addr)
        engine.run(graph, max_cycles=2000)
        return graph, sink, values[sink], built, mem

    def test_random_dags_match_python_oracle(self):
        rng = random.Random(self.SEED)
        for iteration in range(self.ITERATIONS):
            with self.subTest(seed=self.SEED, iteration=iteration):
                graph, sink, expected, built, mem = self.build_and_run(rng)
                self.assertTrue(
                    graph.finalized,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    graph.status,
                    GRAPH_STATUS_OK,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    graph.nodes[sink].consumed[0].payload,
                    expected,
                    f"seed={self.SEED} iteration={iteration}",
                )
                completion = parse_graph_completion(
                    mem, built.completion_addr
                )
                self.assertEqual(
                    completion.status,
                    OK,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    completion.completed_nodes,
                    len(graph.nodes),
                    f"seed={self.SEED} iteration={iteration}",
                )

    def test_random_dags_are_deterministic(self):
        rng_a = random.Random(self.SEED + 1)
        rng_b = random.Random(self.SEED + 1)
        for iteration in range(30):
            with self.subTest(seed=self.SEED + 1, iteration=iteration):
                graph_a, sink_a, value_a, built_a, mem_a = (
                    self.build_and_run(rng_a)
                )
                graph_b, sink_b, value_b, built_b, mem_b = (
                    self.build_and_run(rng_b)
                )
                self.assertEqual(value_a, value_b)
                self.assertEqual(graph_a.status, graph_b.status)
                self.assertEqual(
                    parse_graph_completion(mem_a, built_a.completion_addr),
                    parse_graph_completion(mem_b, built_b.completion_addr),
                )


class QueueFuzzTests(unittest.TestCase):
    SEED = 0x5EED_0040
    ITERATIONS = 120

    def test_random_submit_step_drain_sequences(self):
        rng = random.Random(self.SEED)
        s = System()
        for iteration in range(self.ITERATIONS):
            with self.subTest(seed=self.SEED, iteration=iteration):
                count = rng.randrange(1, 5)
                descriptors = [
                    s.desc(1, dst0_addr=DATA1 + 0x100 + 8 * i)
                    for i in range(count)
                ]
                s.submit(1, *descriptors)
                for _ in range(rng.randrange(1, 4)):
                    s.xe.step()
                records = s.drain(1)
                self.assertEqual(
                    len(records),
                    count,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    [r.descriptor_id for r in records],
                    [d.descriptor_id for d in descriptors],
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    [r.status for r in records],
                    [OK] * count,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    s.xe.contexts[1].cq_head,
                    s.xe.contexts[1].cq_tail,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    s.xe.contexts[1].inflight_count,
                    0,
                    f"seed={self.SEED} iteration={iteration}",
                )


if __name__ == "__main__":
    unittest.main()
