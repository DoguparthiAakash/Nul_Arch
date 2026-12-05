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
    FLAG_NO_COMPLETION,
    INTERNAL,
    Memory,
    NO_RESOURCE,
    NOT_SUPPORTED,
    NXD1_ENGINE_MASK,
    OK,
    TIMEOUT,
    window_check,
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
    CQ_ENTRY_SIZE,
    DESCRIPTOR_SIZE,
    INFLIGHT_COUNT,
    Completion,
    Descriptor,
    NDB_MARKER,
    NDB_TIMESTAMP,
    NDP_CANCEL,
    NDP_LAUNCH,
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
    context_register,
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

# Stage 9 budget. Keep the total at 20,000 so the suite remains a fixed,
# reproducible gate. Each count is the number of generated cases.
FUZZ_ITERATIONS = {
    "descriptor_round_trip": 2_000,
    "completion_round_trip": 2_000,
    "mutated_descriptor": 2_000,
    "mutated_graph_header": 2_000,
    "supported_descriptor": 3_000,
    "dag_oracle": 2_000,
    "dag_determinism": 1_000,
    "queue_sequence": 2_000,
    "memory_window": 1_500,
    "cq_overwrite": 1_000,
    "completion_once": 1_000,
    "queue_wrap": 500,
}
TOTAL_FUZZ_ITERATIONS = sum(FUZZ_ITERATIONS.values())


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


class FuzzBudgetTests(unittest.TestCase):
    def test_total_iteration_budget(self):
        self.assertEqual(TOTAL_FUZZ_ITERATIONS, 20_000)
        print(f"fuzz iterations={TOTAL_FUZZ_ITERATIONS}")


class DescriptorRoundTripFuzzTests(unittest.TestCase):
    SEED = 0x5EED_0001

    def test_random_descriptors_round_trip(self):
        rng = random.Random(self.SEED)
        for iteration in range(FUZZ_ITERATIONS["descriptor_round_trip"]):
            with self.subTest(seed=self.SEED, iteration=iteration):
                desc = random_descriptor(rng)
                raw = desc.serialize()
                self.assertEqual(len(raw), DESCRIPTOR_SIZE)
                self.assertEqual(Descriptor.parse_bytes(raw), desc)

    def test_random_completions_round_trip(self):
        rng = random.Random(self.SEED + 1)
        mem = Memory()
        for iteration in range(FUZZ_ITERATIONS["completion_round_trip"]):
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

    def test_mutated_descriptors_never_crash_the_model(self):
        rng = random.Random(self.SEED)
        iterations = FUZZ_ITERATIONS["mutated_descriptor"]
        for iteration in range(iterations):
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
        iterations = FUZZ_ITERATIONS["mutated_graph_header"]
        for iteration in range(iterations):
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
            op = rng.choice([NDP_QUERY, NDP_CANCEL])
            kwargs["graph_id"] = rng.randrange(1, 8)
            if op in (NDP_QUERY, NDP_CANCEL):
                kwargs["engine_mask"] = ENGINE_NUL_D
            return cls, op, kwargs
        if cls == CLASS_NMT:
            op = rng.choice([NMT_COPY, NMT_FILL, NMT_FENCE])
            kwargs["engine_mask"] = ENGINE_DMA
            if op == NMT_COPY:
                kwargs["src0_addr"] = src
                kwargs["dst0_addr"] = dst
                kwargs["dim0"] = rng.randrange(1, 17)
            elif op == NMT_FILL:
                kwargs["src0_addr"] = rng.getrandbits(64)
                kwargs["dst0_addr"] = dst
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
        iterations = FUZZ_ITERATIONS["supported_descriptor"]
        for iteration in range(iterations):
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
        iterations = FUZZ_ITERATIONS["dag_oracle"]
        for iteration in range(iterations):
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
        iterations = FUZZ_ITERATIONS["dag_determinism"]
        for iteration in range(iterations):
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

    def test_random_submit_step_drain_sequences(self):
        rng = random.Random(self.SEED)
        s = System()
        iterations = FUZZ_ITERATIONS["queue_sequence"]
        for iteration in range(iterations):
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


class MemoryWindowFuzzTests(unittest.TestCase):
    """Every model access must stay inside the issuing context's windows.

    SPEC: docs/specifications/NUL_XE_SPEC.md §7.1
    SPEC: docs/specifications/MEMORY_SPEC.md §6
    """

    SEED = 0x5EED_0050

    def random_operation(self, s, rng):
        dst = DATA1 + 0x100 + 8 * rng.randrange(0, 0x1E0)
        src = DATA1 + 0x100 + 8 * rng.randrange(0, 0x1E0)
        kind = rng.randrange(7)
        if kind == 0:
            return s.desc(1, CLASS_NDB, NDB_TIMESTAMP, dst0_addr=dst)
        if kind == 1:
            return s.desc(
                1,
                CLASS_NDB,
                NDB_MARKER,
                src0_addr=src,
                dim0=rng.randrange(1, 9),
            )
        if kind == 2:
            return s.desc(
                1,
                CLASS_NMT,
                NMT_COPY,
                src0_addr=src,
                dst0_addr=dst,
                dim0=rng.randrange(1, 17),
                engine_mask=ENGINE_DMA,
            )
        if kind == 3:
            return s.desc(
                1,
                CLASS_NMT,
                NMT_FILL,
                dst0_addr=dst,
                dim0=rng.randrange(1, 17),
                engine_mask=ENGINE_DMA,
            )
        if kind == 4:
            return s.desc(
                1,
                CLASS_NSY,
                NSY_EVENT_SIGNAL,
                src0_addr=src,
                dim0=rng.getrandbits(32),
            )
        if kind == 5:
            return s.desc(
                1, CLASS_NDP, NDP_QUERY, dst0_addr=dst, graph_id=1
            )
        _, built, _ = s.build_add_graph(base=DATA1 + 0x800)
        return s.launch(1, built)

    def test_all_model_accesses_stay_in_context_windows(self):
        rng = random.Random(self.SEED)
        iterations = FUZZ_ITERATIONS["memory_window"]
        for iteration in range(iterations):
            with self.subTest(seed=self.SEED, iteration=iteration):
                s = System()
                ctx = s.xe.contexts[1]
                windows = ctx.windows()
                desc = self.random_operation(s, rng)

                def guard(op, addr, n, agent):
                    if not window_check(windows, addr, n, 0):
                        raise AssertionError(
                            f"seed={self.SEED} iteration={iteration} "
                            f"{op} 0x{addr:x}+0x{n:x} outside context windows"
                        )

                s.mem.access_observer = guard
                s.submit(1, desc)
                s.xe.run_until_idle()
                records = s.drain(1)
                self.assertEqual(
                    len(records),
                    1,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    records[0].descriptor_id,
                    desc.descriptor_id,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    s.xe.read(context_register(1, INFLIGHT_COUNT)),
                    0,
                    f"seed={self.SEED} iteration={iteration}",
                )


class CqOverwriteFuzzTests(unittest.TestCase):
    """Completion writes use only the next free CQ slot and never overwrite.

    SPEC: docs/specifications/NUL_XE_SPEC.md §5.6
    """

    SEED = 0x5EED_0060

    def test_completion_writes_only_next_free_cq_slot(self):
        rng = random.Random(self.SEED)
        s = System()
        ctx = s.xe.contexts[1]
        cq_bytes = ctx.cq_size * CQ_ENTRY_SIZE
        observed = []

        def guard(op, addr, n, agent):
            if op != "write":
                return
            overlaps = addr < ctx.cq_base + cq_bytes and ctx.cq_base < addr + n
            if not overlaps:
                return
            expected = (
                ctx.cq_base + (ctx.cq_tail % ctx.cq_size) * CQ_ENTRY_SIZE
            )
            if addr != expected or n != CQ_ENTRY_SIZE:
                raise AssertionError(
                    f"CQ write 0x{addr:x}+0x{n:x} expected "
                    f"0x{expected:x}+0x{CQ_ENTRY_SIZE:x}"
                )
            if ctx.cq_occupancy() >= ctx.cq_size:
                raise AssertionError(
                    f"CQ overwrite at occupancy {ctx.cq_occupancy()}/"
                    f"{ctx.cq_size}"
                )
            observed.append(addr)

        s.mem.access_observer = guard
        iterations = FUZZ_ITERATIONS["cq_overwrite"]
        for iteration in range(iterations):
            with self.subTest(seed=self.SEED, iteration=iteration):
                observed.clear()
                count = rng.randrange(1, 5)
                descriptors = [
                    s.desc(1, dst0_addr=DATA1 + 0x100 + 8 * i)
                    for i in range(count)
                ]
                expected = [
                    ctx.cq_base
                    + ((ctx.cq_tail + i) % ctx.cq_size) * CQ_ENTRY_SIZE
                    for i in range(count)
                ]
                s.submit(1, *descriptors)
                s.xe.run_until_idle()
                self.assertEqual(
                    observed,
                    expected,
                    f"seed={self.SEED} iteration={iteration}",
                )
                records = s.drain(1)
                self.assertEqual(
                    len(records),
                    count,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    ctx.cq_occupancy(),
                    0,
                    f"seed={self.SEED} iteration={iteration}",
                )


class CompletionInvariantFuzzTests(unittest.TestCase):
    """Exactly one completion per accepted non-suppressed descriptor.

    SPEC: docs/specifications/NUL_XE_SPEC.md §4.3, §6
    """

    SEED = 0x5EED_0070

    def test_one_completion_and_inflight_returns_to_zero(self):
        rng = random.Random(self.SEED)
        iterations = FUZZ_ITERATIONS["completion_once"]
        for iteration in range(iterations):
            with self.subTest(seed=self.SEED, iteration=iteration):
                s = System()
                count = rng.randrange(1, 5)
                descriptors = []
                expected = []
                for i in range(count):
                    no_completion = bool(rng.getrandbits(1))
                    desc = s.desc(
                        1,
                        dst0_addr=DATA1 + 0x100 + 8 * i,
                        flags=FLAG_NO_COMPLETION if no_completion else 0,
                    )
                    descriptors.append(desc)
                    if not no_completion:
                        expected.append(desc.descriptor_id)
                s.submit(1, *descriptors)
                s.xe.run_until_idle()
                records = s.drain(1)
                self.assertEqual(
                    [record.descriptor_id for record in records],
                    expected,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    [record.status for record in records],
                    [OK] * len(expected),
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    s.xe.read(context_register(1, INFLIGHT_COUNT)),
                    0,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    s.xe.contexts[1].inflight_count,
                    0,
                    f"seed={self.SEED} iteration={iteration}",
                )


class QueueWrapFuzzTests(unittest.TestCase):
    """Sequence and ring indices remain consistent across the 2^32 wrap.

    SPEC: docs/specifications/NUL_XE_SPEC.md §5.3, §5.5
    """

    SEED = 0x5EED_0080
    MASK = 0xFFFF_FFFF
    START = 0xFFFF_FFFC

    def test_sequence_and_ring_indices_wrap(self):
        rng = random.Random(self.SEED)
        s = System()
        ctx = s.xe.contexts[1]
        iterations = FUZZ_ITERATIONS["queue_wrap"]
        for iteration in range(iterations):
            with self.subTest(seed=self.SEED, iteration=iteration):
                count = rng.randrange(4, 9)
                ctx.sq_head = self.START
                ctx.sq_tail = self.START
                ctx.cq_head = self.START
                ctx.cq_tail = self.START
                ctx.sequence = 0xFFFF_FFFE
                s.next_seq[1] = 0xFFFF_FFFF
                descriptors = [
                    s.desc(1, dst0_addr=DATA1 + 0x100 + 8 * i)
                    for i in range(count)
                ]
                s.submit(1, *descriptors)
                s.xe.run_until_idle()
                records = s.drain(1)
                end = (self.START + count) & self.MASK
                self.assertEqual(
                    [record.sequence for record in records],
                    [(0xFFFF_FFFF + i) & self.MASK for i in range(count)],
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    ctx.sq_head,
                    end,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    ctx.cq_head,
                    end,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    s.xe.read(context_register(1, INFLIGHT_COUNT)),
                    0,
                    f"seed={self.SEED} iteration={iteration}",
                )
                self.assertEqual(
                    ctx.cq_occupancy() & self.MASK,
                    0,
                    f"seed={self.SEED} iteration={iteration}",
                )


if __name__ == "__main__":
    unittest.main()
