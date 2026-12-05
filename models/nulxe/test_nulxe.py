"""Tests for the NUL-XE 1.0 command-processor model.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).

SPEC: docs/specifications/NUL_XE_SPEC.md
SPEC: docs/architecture/NXD1_SPEC.md §8
"""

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
    CLASS_NGR,
    CLASS_NMT,
    CLASS_NMX,
    CLASS_NPR,
    CLASS_NSY,
    CLASS_NVX,
    ENGINE_DMA,
    ENGINE_NUL_D,
    FAULT,
    FLAG_COMPLETION_IRQ,
    FLAG_ERROR_ABORT,
    FLAG_NO_COMPLETION,
    FLAG_ORDERED,
    FLAG_PRIVILEGED,
    FLAG_SECURE,
    Memory,
    MemFault,
    NO_RESOURCE,
    NOT_SUPPORTED,
    NXD1_ENGINE_MASK,
    OK,
    PERM_R,
    PERM_W,
    PERM_X,
    TIMEOUT,
)
from models.nuld.nuld_model import GraphBuilder, NulD
from models.nulxe.nulxe_model import (
    COMPLETION_SIZE,
    CONTEXT_STRIDE,
    CTRL_ABORT_ON_ERROR,
    CTRL_COMPLETION_IRQ,
    CTRL_ENABLE,
    CTRL_ERROR_IRQ,
    CTRL_RESET_QUEUES,
    CQ_BASE_HI,
    CQ_BASE_LO,
    CQ_CTRL,
    CQ_HEAD,
    CQ_SIZE,
    CQ_TAIL,
    Descriptor,
    DESCRIPTOR_SIZE,
    ENERGY_SNAPSHOT_SIZE,
    ENGINE_ID_DMA,
    ENGINE_ID_NUL_D,
    ENGINE_MASK,
    ERR_BAD_CONFIG,
    ERR_BAD_DESCRIPTOR,
    ERR_DEPENDENCY,
    ERR_QUEUE_FULL,
    ERR_STALLED,
    ERR_TIMEOUT,
    G_CAPABILITIES0,
    G_CONTEXT_COUNT,
    G_COUNTER_CONTROL,
    G_DESCRIPTOR_COUNT_LO,
    G_GLOBAL_CTRL,
    G_GLOBAL_IRQ_ENABLE,
    G_GLOBAL_IRQ_STATUS,
    G_GLOBAL_STATUS,
    G_QUEUE_MAX_ENTRIES,
    G_VERSION,
    GRAPH_STATUS_SIZE,
    INFLIGHT_COUNT,
    IRQ_COMPLETION,
    IRQ_ENABLE,
    IRQ_ERROR,
    IRQ_STATUS,
    IRQ_THRESHOLD,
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
    NulXe,
    NXD1_CAPABILITIES2,
    NXD1_CLASS_MASK,
    NXD1_VERSION,
    PRIVILEGE,
    SEC_DOMAIN,
    SEQUENCE,
    SQ_BASE_HI,
    SQ_BASE_LO,
    SQ_HEAD,
    SQ_SIZE,
    SQ_TAIL,
    STATE_BUSY,
    STATE_DISABLED,
    STATE_FAULT,
    STATE_IDLE,
    STATE_STALLED,
    STATUS,
    TIMEOUT_MS,
    W_BASE_HI,
    W_BASE_LO,
    W_ENABLE,
    W_LIMIT_LO,
    W_PERMISSIONS,
    WINDOW0,
    WINDOW1,
    ASID,
    CAPABILITIES,
    CONTEXT_ID,
    CTRL,
    ERROR_INFO,
    ERROR_STATUS,
    ACTIVE_GRAPH_COUNT,
    context_register,
    global_register,
    graph_status_bytes,
    parse_completion,
)
from models.nuld.nuld_model import GraphBuilder


SQ1 = 0x0002_0000
CQ1 = 0x0002_1000
GRAPH1 = 0x0002_2000
DATA1 = 0x0002_3000
SQ2 = 0x0002_4000
CQ2 = 0x0002_5000
GRAPH2 = 0x0002_6000
DATA2 = 0x0002_B000
SCRATCH1 = 0x0003_0000
SCRATCH2 = 0x0003_4000


class Harness:
    """Fresh NUL-XE with context 1 (or 2) fully programmed."""

    def __init__(
        self,
        *,
        with_nuld=True,
        context=1,
        enable=True,
        windows=None,
        privilege=1,
        engine_mask=NXD1_ENGINE_MASK,
        sec_domain=0,
        program=True,
    ):
        self.mem = Memory()
        self.nuld = NulD(self.mem) if with_nuld else None
        self.xe = NulXe(self.mem, self.nuld)
        self.index = context
        self.ctx = self.xe.contexts[context]
        self.next_id = 0
        self.next_seq = 0
        if context == 1:
            self.sq_base, self.cq_base = SQ1, CQ1
            self.graph_base, self.data_base = GRAPH1, DATA1
            default_windows = [
                (SQ1, 0x0002_4000, PERM_R | PERM_W | PERM_X),
                (SCRATCH1, 0x0003_4000, PERM_R | PERM_W),
            ]
        else:
            self.sq_base, self.cq_base = SQ2, CQ2
            self.graph_base, self.data_base = GRAPH2, DATA2
            default_windows = [
                (SQ2, 0x0002_D000, PERM_R | PERM_W | PERM_X),
                (SCRATCH2, 0x0003_8000, PERM_R | PERM_W),
            ]
        self.windows = default_windows if windows is None else windows
        self.privilege = privilege
        self.engine_mask = engine_mask
        self.sec_domain = sec_domain
        self.xe.write(global_register(G_GLOBAL_CTRL), 1, priv=2)
        if program:
            self.program_context()
        if enable:
            self.enable()

    def reg(self, offset):
        return context_register(self.index, offset)

    def program_context(self):
        for offset, value in (
            (SQ_BASE_LO, self.sq_base),
            (SQ_BASE_HI, 0),
            (SQ_SIZE, 16),
            (CQ_BASE_LO, self.cq_base),
            (CQ_BASE_HI, 0),
            (CQ_SIZE, 16),
            (ASID, self.index),
            (SEC_DOMAIN, self.sec_domain),
            (PRIVILEGE, self.privilege),
            (ENGINE_MASK, self.engine_mask),
        ):
            self.xe.write(self.reg(offset), value, priv=2)
        for index, (base, limit, perms) in enumerate(self.windows):
            base_reg = WINDOW0 + index * 0x20
            self.xe.write(self.reg(base_reg + W_BASE_LO), base, priv=2)
            self.xe.write(self.reg(base_reg + W_BASE_HI), 0, priv=2)
            self.xe.write(self.reg(base_reg + W_LIMIT_LO), limit, priv=2)
            self.xe.write(self.reg(base_reg + W_PERMISSIONS), perms, priv=2)
            self.xe.write(self.reg(base_reg + W_ENABLE), 1, priv=2)

    def enable(self):
        self.xe.write(self.reg(CTRL), CTRL_RESET_QUEUES, priv=2)
        self.xe.write(
            self.reg(CTRL),
            CTRL_ENABLE | CTRL_COMPLETION_IRQ | CTRL_ERROR_IRQ,
            priv=2,
        )

    def desc(self, cls=CLASS_NDB, op=NDB_TIMESTAMP, **kwargs):
        descriptor_id = kwargs.pop("descriptor_id", None)
        sequence = kwargs.pop("sequence", None)
        version_major = kwargs.pop("version_major", 1)
        context_id = kwargs.pop("context_id", self.index)
        if descriptor_id is None:
            self.next_id += 1
            descriptor_id = self.next_id
        if sequence is None:
            sequence = self.next_seq
            self.next_seq += 1
        else:
            self.next_seq = sequence + 1
        return Descriptor(
            version_major=version_major,
            class_id=cls,
            opcode=op,
            descriptor_id=descriptor_id,
            context_id=context_id,
            sequence=sequence,
            **kwargs,
        )

    def submit(self, *descriptors):
        start = self.ctx.sq_tail
        for i, desc in enumerate(descriptors):
            index = (start + i) & 0xFFFF_FFFF
            slot = index % self.ctx.sq_size
            self.mem.write(
                self.ctx.sq_base + slot * 128, 128, desc.serialize()
            )
        self.xe.write(
            self.reg(SQ_TAIL), (start + len(descriptors)) & 0xFFFF_FFFF, priv=2
        )

    def submit_bytes(self, data):
        start = self.ctx.sq_tail
        slot = start % self.ctx.sq_size
        self.mem.write(self.ctx.sq_base + slot * 128, 128, data)
        self.xe.write(
            self.reg(SQ_TAIL), (start + 1) & 0xFFFF_FFFF, priv=2
        )

    def drain(self):
        records = []
        while self.ctx.cq_head != self.ctx.cq_tail:
            slot = self.ctx.cq_head % self.ctx.cq_size
            addr = self.ctx.cq_base + slot * 32
            records.append(parse_completion(self.mem, addr))
            self.xe.write(
                self.reg(CQ_HEAD),
                (self.ctx.cq_head + 1) & 0xFFFF_FFFF,
                priv=2,
            )
        return records

    def status(self):
        return self.xe.read(self.reg(STATUS), priv=2)

    def state(self):
        return self.status() >> 5

    def build_graph(
        self, graph_id=1, context_id=None, estimated_cycles=0, base=None
    ):
        builder = GraphBuilder()
        source = builder.add_source(1, estimated_cycles=estimated_cycles)
        sink = builder.add_sink()
        builder.add_edge(source, sink, 0, 0)
        return builder.build(
            self.mem,
            self.graph_base if base is None else base,
            graph_id=graph_id,
            context_id=self.index if context_id is None else context_id,
        )

    def launch_desc(self, built, **kwargs):
        graph_id = kwargs.pop("graph_id", built.header.graph_id)
        src0_addr = kwargs.pop("src0_addr", built.header_addr)
        return self.desc(
            CLASS_NDP,
            NDP_LAUNCH,
            graph_id=graph_id,
            src0_addr=src0_addr,
            engine_mask=kwargs.pop("engine_mask", ENGINE_NUL_D),
            **kwargs,
        )


# Import NulD lazily under a name that makes the harness readable.
from models.nuld.nuld_model import NulD as NulDForHarness


class DescriptorTests(unittest.TestCase):
    def test_descriptor_is_128_bytes(self):
        self.assertEqual(len(Descriptor().serialize()), DESCRIPTOR_SIZE)

    def test_descriptor_roundtrip_all_fields(self):
        desc = Descriptor(
            version_major=1,
            version_minor=0,
            class_id=CLASS_NMT,
            opcode=NMT_COPY,
            flags=FLAG_ORDERED,
            descriptor_len=128,
            descriptor_id=0x1122_3344_5566_7788,
            context_id=3,
            graph_id=0xAABB_CCDD,
            stream_id=7,
            priority=9,
            qos=2,
            sequence=0xDEAD_BEEF,
            completion_slot=0,
            src0_addr=0x1234_5000,
            dst0_addr=0x1234_6000,
            dim0=4096,
            stride0=64,
            elem_type=1,
            dep_list_addr=0x1234_7000,
            dep_count=3,
            engine_mask=ENGINE_DMA,
            fence_flags=3,
            security_domain=2,
            energy_budget_uJ=100,
            deadline_ms=50,
            power_hint=1,
            dvfs_class=2,
            privilege=1,
        )
        parsed = Descriptor.parse_bytes(desc.serialize())
        self.assertEqual(parsed, desc)

    def test_descriptor_reserved_bytes_roundtrip(self):
        desc = Descriptor(reserved_66=0x1234, reserved_7f=0xAB)
        parsed = Descriptor.parse_bytes(desc.serialize())
        self.assertEqual(parsed.reserved_66, 0x1234)
        self.assertEqual(parsed.reserved_7f, 0xAB)

    def test_descriptor_parse_rejects_wrong_length(self):
        with self.assertRaises(ValueError):
            Descriptor.parse_bytes(b"\x00" * 127)
        with self.assertRaises(ValueError):
            Descriptor.parse_bytes(b"\x00" * 129)

    def test_completion_record_is_32_bytes(self):
        from models.nulxe.nulxe_model import Completion

        self.assertEqual(len(Completion().serialize()), COMPLETION_SIZE)

    def test_graph_status_record_is_32_bytes(self):
        self.assertEqual(len(graph_status_bytes(1, 2, 3, 4, 5)), GRAPH_STATUS_SIZE)

    def test_energy_snapshot_is_32_bytes_and_zero_energy(self):
        from models.nulxe.nulxe_model import energy_snapshot_bytes

        raw = energy_snapshot_bytes(123, 456)
        self.assertEqual(len(raw), ENERGY_SNAPSHOT_SIZE)
        self.assertEqual(int.from_bytes(raw[0:4], "little"), 0)
        self.assertEqual(int.from_bytes(raw[4:8], "little"), 0)
        self.assertEqual(int.from_bytes(raw[8:16], "little"), 123)
        self.assertEqual(int.from_bytes(raw[16:24], "little"), 456)


class GlobalRegisterTests(unittest.TestCase):
    def test_identity_registers(self):
        h = Harness()
        self.assertEqual(h.xe.read(global_register(G_VERSION), priv=2), NXD1_VERSION)
        self.assertEqual(
            h.xe.read(global_register(G_CAPABILITIES0), priv=2), NXD1_CLASS_MASK
        )
        self.assertEqual(
            h.xe.read(global_register(G_CONTEXT_COUNT), priv=2), 4
        )
        self.assertEqual(
            h.xe.read(global_register(G_QUEUE_MAX_ENTRIES), priv=2), 16
        )

    def test_global_status_initially_enabled(self):
        h = Harness()
        value = h.xe.read(global_register(G_GLOBAL_STATUS), priv=2)
        self.assertEqual(value & 1, 1)
        self.assertEqual(value & 6, 0)

    def test_global_registers_require_m_mode(self):
        h = Harness()
        with self.assertRaises(Exception):
            h.xe.read(global_register(G_VERSION), priv=1)

    def test_global_read_only_registers_reject_writes(self):
        h = Harness()
        for offset in (G_VERSION, G_CAPABILITIES0, G_CONTEXT_COUNT):
            with self.assertRaises(Exception):
                h.xe.write(global_register(offset), 0, priv=2)

    def test_global_ctrl_masks_reserved_bits(self):
        h = Harness()
        h.xe.write(global_register(G_GLOBAL_CTRL), 0xFFFF_FFFF, priv=2)
        self.assertEqual(h.xe.read(global_register(G_GLOBAL_CTRL), priv=2), 0x3)

    def test_global_debug_write_is_rejected(self):
        h = Harness()
        with self.assertRaises(Exception):
            h.xe.write(global_register(G_GLOBAL_CTRL), 0, priv=2, debug=True)

    def test_counters_count_and_reset(self):
        h = Harness()
        h.xe.write(global_register(G_COUNTER_CONTROL), 1, priv=2)
        h.submit(h.desc(dst0_addr=h.data_base))
        h.xe.step()
        h.drain()
        self.assertEqual(
            h.xe.read(global_register(G_DESCRIPTOR_COUNT_LO), priv=2), 1
        )
        h.xe.write(global_register(G_COUNTER_CONTROL), 3, priv=2)
        self.assertEqual(
            h.xe.read(global_register(G_DESCRIPTOR_COUNT_LO), priv=2), 0
        )

    def test_register_outside_block_raises(self):
        h = Harness()
        with self.assertRaises(Exception):
            h.xe.read(0x1002_FFFF, priv=2)
        with self.assertRaises(Exception):
            h.xe.write(0x1001_0000, 0, priv=2)

    def test_reserved_context_offset_raises(self):
        h = Harness()
        with self.assertRaises(Exception):
            h.xe.read(h.reg(0x54), priv=2)


class ContextRegisterTests(unittest.TestCase):
    def test_context_reset_values(self):
        h = Harness(enable=False)
        self.assertEqual(h.xe.read(h.reg(CTRL), priv=2), 0)
        self.assertEqual(h.xe.read(h.reg(SEQUENCE), priv=2), 0xFFFF_FFFF)
        self.assertEqual(h.xe.read(h.reg(CONTEXT_ID), priv=2), 1)
        self.assertEqual(h.xe.read(h.reg(INFLIGHT_COUNT), priv=2), 0)
        self.assertEqual(h.xe.read(h.reg(ACTIVE_GRAPH_COUNT), priv=2), 0)
        self.assertEqual(h.xe.read(h.reg(CAPABILITIES), priv=2), NXD1_CLASS_MASK)

    def test_context_zero_is_firmware_only(self):
        h = Harness()
        with self.assertRaises(Exception):
            h.xe.read(context_register(0, STATUS), priv=1)
        self.assertEqual(h.xe.read(context_register(0, STATUS), priv=2), 0)

    def test_user_mode_may_only_write_sq_tail(self):
        h = Harness()
        h.xe.write(h.reg(SQ_TAIL), h.ctx.sq_tail, priv=0)
        with self.assertRaises(Exception):
            h.xe.read(h.reg(SQ_TAIL), priv=0)
        with self.assertRaises(Exception):
            h.xe.write(h.reg(CQ_HEAD), 0, priv=0)

    def test_debug_agent_is_read_only(self):
        h = Harness()
        self.assertEqual(h.xe.read(h.reg(STATUS), priv=2, debug=True) >> 5, STATE_IDLE)
        with self.assertRaises(Exception):
            h.xe.write(h.reg(SQ_TAIL), 0, priv=2, debug=True)

    def test_secure_context_requires_m_mode(self):
        h = Harness(enable=False, sec_domain=1)
        with self.assertRaises(Exception):
            h.xe.read(h.reg(STATUS), priv=1)
        self.assertIsNotNone(h.xe.read(h.reg(STATUS), priv=2))

    def test_read_only_register_writes_raise(self):
        h = Harness()
        for offset in (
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
            with self.assertRaises(Exception):
                h.xe.write(h.reg(offset), 0, priv=2)

    def test_window_registers_roundtrip(self):
        h = Harness(enable=False)
        self.assertEqual(
            h.xe.read(h.reg(WINDOW0 + W_BASE_LO), priv=2), h.sq_base
        )
        self.assertEqual(
            h.xe.read(h.reg(WINDOW0 + W_LIMIT_LO), priv=2), 0x0002_4000
        )
        self.assertEqual(
            h.xe.read(h.reg(WINDOW0 + W_PERMISSIONS), priv=2),
            PERM_R | PERM_W | PERM_X,
        )

    def test_window_base_must_be_page_aligned(self):
        h = Harness(enable=False)
        h.xe.write(h.reg(WINDOW0 + W_BASE_LO), 0x0002_0123, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )

    def test_window_limit_must_exceed_base(self):
        h = Harness(enable=False)
        h.xe.write(h.reg(WINDOW0 + W_LIMIT_LO), 0x0002_0000, priv=2)
        h.xe.write(h.reg(WINDOW0 + W_ENABLE), 1, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )

    def test_window_permissions_reject_reserved_bits(self):
        h = Harness(enable=False)
        h.xe.write(h.reg(WINDOW0 + W_PERMISSIONS), 0x80, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )

    def test_window_registers_frozen_while_enabled(self):
        h = Harness()
        h.xe.write(h.reg(WINDOW0 + W_PERMISSIONS), 0, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )
        self.assertEqual(
            h.xe.read(h.reg(WINDOW0 + W_PERMISSIONS), priv=2),
            PERM_R | PERM_W | PERM_X,
        )

    def test_enable_without_queues_fails(self):
        h = Harness(enable=False, program=False)
        h.xe.write(h.reg(CTRL), CTRL_ENABLE, priv=2)
        self.assertFalse(h.ctx.enabled)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )

    def test_enable_without_window_coverage_fails(self):
        h = Harness(enable=False, windows=[])
        h.xe.write(h.reg(CTRL), CTRL_ENABLE, priv=2)
        self.assertFalse(h.ctx.enabled)

    def test_ring_overlap_rejected(self):
        h = Harness(enable=False)
        h.xe.write(h.reg(CQ_BASE_LO), 0x0002_0400, priv=2)
        h.xe.write(h.reg(CTRL), CTRL_ENABLE, priv=2)
        self.assertFalse(h.ctx.enabled)

    def test_queue_size_must_be_power_of_two(self):
        h = Harness(enable=False)
        h.xe.write(h.reg(SQ_SIZE), 24, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )

    def test_queue_size_must_be_at_least_16(self):
        h = Harness(enable=False)
        h.xe.write(h.reg(SQ_SIZE), 8, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )

    def test_queue_registers_frozen_while_enabled(self):
        h = Harness()
        h.xe.write(h.reg(SQ_SIZE), 32, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )
        self.assertEqual(h.xe.read(h.reg(SQ_SIZE), priv=2), 16)

    def test_ctrl_bits_frozen_while_enabled(self):
        h = Harness()
        h.xe.write(h.reg(CTRL), 0, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )
        self.assertTrue(h.ctx.ctrl & CTRL_COMPLETION_IRQ)

    def test_reset_queues_rejected_while_enabled(self):
        h = Harness()
        h.xe.write(h.reg(CTRL), CTRL_RESET_QUEUES, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )
        self.assertTrue(h.ctx.enabled)

    def test_error_status_write_to_clear(self):
        h = Harness()
        h.ctx.error_status = ERR_BAD_CONFIG
        h.xe.write(h.reg(ERROR_STATUS), ERR_BAD_CONFIG, priv=2)
        self.assertEqual(h.xe.read(h.reg(ERROR_STATUS), priv=2), 0)

    def test_invalid_cq_head_rejected(self):
        h = Harness()
        h.xe.write(h.reg(CQ_HEAD), 17, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )

    def test_status_encoding_idle(self):
        h = Harness()
        self.assertEqual(h.status() >> 5, STATE_IDLE)
        self.assertTrue(h.status() & 1)
        self.assertTrue(h.status() & 4)

    def test_status_encoding_disabled(self):
        h = Harness(enable=False)
        self.assertEqual(h.status() >> 5, STATE_DISABLED)
        self.assertEqual(h.status(), 0)


class QueueTests(unittest.TestCase):
    def test_idempotent_doorbell(self):
        h = Harness()
        tail = h.ctx.sq_tail
        h.xe.write(h.reg(SQ_TAIL), tail, priv=2)
        self.assertEqual(h.ctx.sq_tail, tail)
        self.assertEqual(h.drain(), [])

    def test_doorbell_beyond_ring_reports_queue_full(self):
        h = Harness()
        h.xe.write(h.reg(SQ_TAIL), 17, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_QUEUE_FULL
        )
        self.assertEqual(h.ctx.sq_tail, 0)

    def test_sq_head_tracks_consumption(self):
        h = Harness()
        h.submit(h.desc(dst0_addr=h.data_base))
        self.assertEqual(h.ctx.sq_head, 1)
        self.assertEqual(h.ctx.sq_tail, 1)

    def test_ring_wraps_after_sixteen_descriptors(self):
        h = Harness()
        for _ in range(16):
            h.submit(h.desc(dst0_addr=h.data_base))
            h.xe.step()
            h.drain()
        self.assertEqual(h.ctx.sq_tail, 16)
        h.submit(h.desc(dst0_addr=h.data_base))
        self.assertEqual(h.ctx.sq_tail, 17)
        h.xe.step()
        records = h.drain()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].status, OK)

    def test_doorbell_while_disabled_errors(self):
        h = Harness(enable=False)
        h.xe.write(h.reg(SQ_TAIL), 1, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )

    def test_doorbell_while_global_disabled_errors(self):
        h = Harness()
        h.xe.write(global_register(G_GLOBAL_CTRL), 0, priv=2)
        h.xe.write(h.reg(SQ_TAIL), 1, priv=2)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_CONFIG
        )

    def test_cq_head_and_tail_readback(self):
        h = Harness()
        h.submit(h.desc(dst0_addr=h.data_base))
        h.xe.step()
        self.assertEqual(h.xe.read(h.reg(CQ_TAIL), priv=2), 1)
        self.assertEqual(h.xe.read(h.reg(CQ_HEAD), priv=2), 0)
        h.drain()
        self.assertEqual(h.xe.read(h.reg(CQ_HEAD), priv=2), 1)
        self.assertEqual(h.xe.read(h.reg(CQ_TAIL), priv=2), 1)


class DescriptorValidationTests(unittest.TestCase):
    def status_for(self, cls=CLASS_NDB, op=NDB_TIMESTAMP, **kwargs):
        h = Harness()
        if cls == CLASS_NDB and op == NDB_TIMESTAMP:
            kwargs.setdefault("dst0_addr", h.data_base)
        h.submit(h.desc(cls, op, **kwargs))
        h.xe.step()
        records = h.drain()
        self.assertEqual(len(records), 1, "expected exactly one completion")
        return records[0].status

    def test_version_major_must_be_one(self):
        self.assertEqual(self.status_for(version_major=2), BAD_VERSION)

    def test_version_minor_must_be_zero(self):
        self.assertEqual(self.status_for(version_minor=1), BAD_VERSION)

    def test_descriptor_length_must_be_128(self):
        self.assertEqual(self.status_for(descriptor_len=64), BAD_LENGTH)

    def test_reserved_flag_bits_rejected(self):
        self.assertEqual(self.status_for(flags=0x100), BAD_VERSION)

    def test_reserved_descriptor_byte_66_rejected(self):
        self.assertEqual(self.status_for(reserved_66=1), BAD_VERSION)

    def test_reserved_descriptor_byte_7f_rejected(self):
        self.assertEqual(self.status_for(reserved_7f=1), BAD_VERSION)

    def test_unknown_class_rejected(self):
        self.assertEqual(self.status_for(cls=99, op=1), BAD_CLASS)

    def test_unknown_opcode_rejected(self):
        self.assertEqual(self.status_for(cls=CLASS_NDB, op=99), BAD_OPCODE)

    def test_unsupported_ngr_rejected(self):
        self.assertEqual(self.status_for(cls=CLASS_NGR, op=0x01), NOT_SUPPORTED)

    def test_unsupported_opcodes_return_not_supported(self):
        cases = [
            (CLASS_NGR, 0x01),
            (CLASS_NGR, 0x02),
            (CLASS_NGR, 0x03),
            (CLASS_NVX, 0x01),
            (CLASS_NMX, 0x01),
            (CLASS_NPR, 0x01),
            (CLASS_NPR, 0x03),
            (CLASS_NSY, 0x03),
            (CLASS_NSY, 0x04),
            (CLASS_NDB, 0x03),
            (CLASS_NDP, NDP_SIGNAL),
            (CLASS_NMT, NMT_PREFETCH),
        ]
        for cls, op in cases:
            with self.subTest(cls=cls, op=op):
                self.assertEqual(self.status_for(cls=cls, op=op), NOT_SUPPORTED)

    def test_context_id_must_match_queue(self):
        self.assertEqual(self.status_for(context_id=2), BAD_PERMISSION)

    def test_completion_slot_must_be_zero(self):
        self.assertEqual(self.status_for(completion_slot=1), BAD_LENGTH)

    def test_no_completion_with_completion_irq_rejected(self):
        self.assertEqual(
            self.status_for(
                flags=FLAG_NO_COMPLETION | FLAG_COMPLETION_IRQ
            ),
            BAD_LENGTH,
        )

    def test_descriptor_privilege_out_of_range(self):
        self.assertEqual(self.status_for(privilege=4), BAD_PERMISSION)

    def test_descriptor_privilege_cannot_exceed_context(self):
        self.assertEqual(self.status_for(privilege=2), BAD_PERMISSION)

    def test_privileged_flag_requires_privilege(self):
        h = Harness(privilege=0)
        h.submit(h.desc(dst0_addr=h.data_base, flags=FLAG_PRIVILEGED))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_PERMISSION)

    def test_secure_flag_requires_secure_context(self):
        self.assertEqual(
            self.status_for(flags=FLAG_SECURE), BAD_PERMISSION
        )

    def test_security_domain_must_match(self):
        self.assertEqual(
            self.status_for(security_domain=1), BAD_PERMISSION
        )

    def test_qos_out_of_range(self):
        self.assertEqual(self.status_for(qos=4), BAD_LENGTH)

    def test_power_hint_out_of_range(self):
        self.assertEqual(self.status_for(power_hint=4), BAD_LENGTH)

    def test_dvfs_class_out_of_range(self):
        self.assertEqual(self.status_for(dvfs_class=4), BAD_LENGTH)

    def test_fence_flags_reserved_bits(self):
        self.assertEqual(self.status_for(fence_flags=0x10), BAD_LENGTH)

    def test_dependency_count_limit(self):
        h = Harness()
        h.submit(
            h.desc(
                dst0_addr=h.data_base,
                dep_list_addr=h.data_base + 0x400,
                dep_count=65,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_LENGTH)

    def test_engine_reserved_bit(self):
        self.assertEqual(self.status_for(engine_mask=0x80), BAD_PERMISSION)

    def test_engine_must_be_in_context_mask(self):
        self.assertEqual(
            self.status_for(engine_mask=0x08), BAD_PERMISSION
        )

    def test_engine_must_be_supported_by_nxd1(self):
        h = Harness(engine_mask=0x7F)
        h.submit(h.desc(dst0_addr=h.data_base, engine_mask=0x40))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, NO_RESOURCE)

    def test_nmt_copy_requires_dma_engine(self):
        h = Harness()
        h.submit(
            h.desc(
                CLASS_NMT,
                NMT_COPY,
                src0_addr=h.data_base,
                dst0_addr=h.data_base + 0x100,
                dim0=8,
                engine_mask=ENGINE_NUL_D,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_PERMISSION)

    def test_ndp_launch_requires_nuld_engine(self):
        h = Harness()
        built = h.build_graph()
        h.submit(h.launch_desc(built, engine_mask=ENGINE_DMA))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_PERMISSION)

    def test_unused_address_field_must_be_zero(self):
        self.assertEqual(self.status_for(src1_addr=1), BAD_LENGTH)

    def test_unused_dimension_must_be_zero(self):
        self.assertEqual(self.status_for(dim1=1), BAD_LENGTH)

    def test_unused_stride_must_be_zero(self):
        self.assertEqual(self.status_for(stride0=1), BAD_LENGTH)

    def test_unused_scalar_must_be_zero(self):
        self.assertEqual(self.status_for(elem_type=1), BAD_LENGTH)

    def test_copy_elem_type_out_of_range(self):
        h = Harness()
        h.submit(
            h.desc(
                CLASS_NMT,
                NMT_COPY,
                src0_addr=h.data_base,
                dst0_addr=h.data_base + 0x100,
                dim0=8,
                elem_type=2,
                engine_mask=ENGINE_DMA,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_LENGTH)

    def test_barrier_count_must_be_nonzero(self):
        h = Harness()
        h.submit(h.desc(CLASS_NSY, NSY_BARRIER, dim0=1, dim1=0))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_LENGTH)

    def test_address_outside_window(self):
        self.assertEqual(
            self.status_for(dst0_addr=0x0002_D000), BAD_ADDRESS
        )

    def test_address_overflow(self):
        self.assertEqual(
            self.status_for(dst0_addr=0xFFFF_FFF8), BAD_ADDRESS
        )

    def test_address_alignment(self):
        self.assertEqual(
            self.status_for(dst0_addr=DATA1 + 1), BAD_ADDRESS
        )

    def test_read_only_window_rejects_write(self):
        h = Harness(
            windows=[
                (SQ1, 0x0002_4000, PERM_R | PERM_W | PERM_X),
                (SCRATCH1, 0x0003_4000, PERM_R),
            ]
        )
        h.submit(h.desc(dst0_addr=SCRATCH1))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_PERMISSION)

    def test_data_must_not_overlap_sq_ring(self):
        h = Harness()
        h.submit(
            h.desc(CLASS_NDB, NDB_MARKER, src0_addr=SQ1, dim0=8)
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_ADDRESS)

    def test_dependency_list_address_cannot_be_zero(self):
        h = Harness()
        h.submit(h.desc(dst0_addr=h.data_base, dep_count=1))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_ADDRESS)

    def test_dependency_list_must_be_aligned(self):
        h = Harness()
        h.submit(
            h.desc(
                dst0_addr=h.data_base,
                dep_list_addr=h.data_base + 1,
                dep_count=1,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_ADDRESS)

    def test_dependency_list_outside_window(self):
        h = Harness()
        h.submit(
            h.desc(
                dst0_addr=h.data_base,
                dep_list_addr=0x0002_D000,
                dep_count=1,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_ADDRESS)

    def test_dependency_list_must_not_overlap_ring(self):
        h = Harness()
        h.submit(
            h.desc(
                dst0_addr=h.data_base,
                dep_list_addr=SQ1,
                dep_count=1,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_ADDRESS)

    def test_ndp_launch_graph_id_zero(self):
        h = Harness()
        h.submit(
            h.desc(
                CLASS_NDP,
                NDP_LAUNCH,
                graph_id=0,
                src0_addr=h.graph_base,
                engine_mask=ENGINE_NUL_D,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_DEPENDENCY)

    def test_ndp_launch_graph_id_mismatch(self):
        h = Harness()
        built = h.build_graph(graph_id=7)
        h.submit(h.launch_desc(built, graph_id=8))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_DEPENDENCY)

    def test_ndp_launch_graph_context_mismatch(self):
        h = Harness()
        built = h.build_graph(graph_id=7, context_id=2, base=GRAPH1)
        h.submit(h.launch_desc(built))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_DEPENDENCY)

    def test_ndp_launch_bad_graph_magic(self):
        h = Harness()
        built = h.build_graph(graph_id=7)
        h.mem.write(built.header_addr, 4, b"\x00\x00\x00\x00")
        h.submit(h.launch_desc(built))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_LENGTH)

    def test_ndp_launch_graph_outside_window(self):
        h = Harness()
        built = h.build_graph(graph_id=7, context_id=1, base=GRAPH2)
        h.submit(
            h.desc(
                CLASS_NDP,
                NDP_LAUNCH,
                graph_id=7,
                src0_addr=built.header_addr,
                engine_mask=ENGINE_NUL_D,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_ADDRESS)

    def test_ndp_launch_without_nuld_returns_not_supported(self):
        h = Harness(with_nuld=False)
        built = h.build_graph(graph_id=7)
        h.submit(h.launch_desc(built))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, NOT_SUPPORTED)

    def test_duplicate_active_graph_rejected(self):
        h = Harness()
        built = h.build_graph(graph_id=7, estimated_cycles=10)
        h.submit(h.launch_desc(built))
        h.xe.step()
        h.submit(h.launch_desc(built))
        h.xe.step()
        records = h.drain()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].status, BAD_DEPENDENCY)
        self.assertEqual(h.ctx.active_graph_count, 1)

    def test_version_checked_before_class(self):
        self.assertEqual(
            self.status_for(version_major=2, cls=99, op=1), BAD_VERSION
        )

    def test_class_checked_before_context(self):
        self.assertEqual(
            self.status_for(cls=99, op=1, context_id=2), BAD_CLASS
        )

    def test_context_checked_before_completion_slot(self):
        self.assertEqual(
            self.status_for(context_id=2, completion_slot=1),
            BAD_PERMISSION,
        )

    def test_address_checked_before_permission(self):
        self.assertEqual(
            self.status_for(dst0_addr=0x0002_D000, privilege=4),
            BAD_ADDRESS,
        )

    def test_reserved_bits_checked_after_class(self):
        self.assertEqual(
            self.status_for(cls=99, op=1, flags=0x100), BAD_CLASS
        )


class SequenceAndDependencyTests(unittest.TestCase):
    def test_first_sequence_zero_accepted(self):
        h = Harness()
        h.submit(h.desc(sequence=0, dst0_addr=h.data_base))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)
        self.assertEqual(h.ctx.sequence, 0)

    def test_older_sequence_rejected(self):
        h = Harness()
        h.submit(h.desc(sequence=0, dst0_addr=h.data_base))
        h.xe.step()
        h.drain()
        h.submit(h.desc(sequence=0, dst0_addr=h.data_base))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_DEPENDENCY)

    def test_duplicate_descriptor_id_rejected(self):
        h = Harness()
        first = h.desc(descriptor_id=42, sequence=0, dst0_addr=h.data_base)
        h.submit(first)
        h.xe.step()
        h.drain()
        h.submit(
            h.desc(descriptor_id=42, sequence=1, dst0_addr=h.data_base)
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_DEPENDENCY)

    def test_missing_dependency_rejected(self):
        h = Harness()
        h.mem.write_u64(h.data_base + 0x400, 999)
        h.submit(
            h.desc(
                sequence=0,
                dst0_addr=h.data_base,
                dep_list_addr=h.data_base + 0x400,
                dep_count=1,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_DEPENDENCY)

    def test_dependency_cycle_rejected(self):
        h = Harness()
        h.mem.write_u64(h.data_base + 0x400, 2)
        h.mem.write_u64(h.data_base + 0x408, 1)
        a = h.desc(
            descriptor_id=1,
            sequence=0,
            dst0_addr=h.data_base,
            dep_list_addr=h.data_base + 0x400,
            dep_count=1,
        )
        b = h.desc(
            descriptor_id=2,
            sequence=1,
            dst0_addr=h.data_base,
            dep_list_addr=h.data_base + 0x408,
            dep_count=1,
        )
        h.submit(a, b)
        h.xe.step()
        statuses = sorted(r.status for r in h.drain())
        self.assertEqual(statuses, [BAD_DEPENDENCY, BAD_DEPENDENCY])

    def test_dependency_on_rejected_descriptor_faults(self):
        h = Harness()
        h.submit(h.desc(cls=99, op=1, sequence=0))
        h.xe.step()
        h.drain()
        h.mem.write_u64(h.data_base + 0x400, 1)
        h.submit(
            h.desc(
                descriptor_id=2,
                sequence=1,
                dst0_addr=h.data_base,
                dep_list_addr=h.data_base + 0x400,
                dep_count=1,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, FAULT)

    def test_dependency_orders_completions(self):
        h = Harness()
        h.mem.write_u64(h.data_base + 0x400, 1)
        a = h.desc(
            descriptor_id=1, sequence=0, dst0_addr=h.data_base + 0x100
        )
        b = h.desc(
            descriptor_id=2,
            sequence=1,
            dst0_addr=h.data_base + 0x108,
            dep_list_addr=h.data_base + 0x400,
            dep_count=1,
        )
        h.submit(a, b)
        h.xe.step()
        h.xe.step()
        records = h.drain()
        self.assertEqual([r.descriptor_id for r in records], [1, 2])
        self.assertEqual([r.status for r in records], [OK, OK])

    def test_dependency_waits_for_completion(self):
        h = Harness()
        built = h.build_graph(graph_id=1, estimated_cycles=5)
        launch = h.launch_desc(built)
        h.mem.write_u64(h.data_base + 0x400, launch.descriptor_id)
        fill_addr = h.data_base + 0x100
        before = h.mem.read(fill_addr, 8)
        dependent = h.desc(
            descriptor_id=99,
            sequence=1,
            cls=CLASS_NMT,
            op=NMT_FILL,
            src0_addr=0x4141_4141_4141_4141,
            dst0_addr=fill_addr,
            dim0=8,
            engine_mask=ENGINE_DMA,
            dep_list_addr=h.data_base + 0x400,
            dep_count=1,
            priority=255,
        )
        h.submit(launch, dependent)
        h.xe.step()
        self.assertEqual(h.drain(), [])
        self.assertFalse(h.ctx.inflight[dependent.descriptor_id].finished)
        self.assertEqual(h.mem.read(fill_addr, 8), before)
        h.xe.run_until_idle(100)
        records = {r.descriptor_id: r for r in h.drain()}
        self.assertEqual(records[dependent.descriptor_id].status, OK)
        self.assertEqual(h.mem.read(fill_addr, 8), b"A" * 8)

    def test_sequence_wrap(self):
        h = Harness()
        h.ctx.sequence = 0xFFFF_FFFE
        h.submit(
            h.desc(descriptor_id=1, sequence=0xFFFF_FFFF, dst0_addr=h.data_base)
        )
        h.xe.step()
        h.drain()
        h.submit(
            h.desc(descriptor_id=2, sequence=0, dst0_addr=h.data_base)
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)

    def test_rejected_descriptor_does_not_advance_sequence(self):
        h = Harness()
        h.submit(h.desc(cls=99, op=1, sequence=5))
        h.xe.step()
        h.drain()
        self.assertEqual(h.ctx.sequence, 0xFFFF_FFFF)


class DescriptorExecutionTests(unittest.TestCase):
    def test_ndb_timestamp_writes_virtual_time(self):
        h = Harness()
        h.submit(h.desc(dst0_addr=h.data_base))
        h.xe.step()
        record = h.drain()[0]
        self.assertEqual(record.status, OK)
        self.assertEqual(
            h.mem.read_u64(h.data_base), 1
        )

    def test_ndb_marker_records_payload(self):
        h = Harness()
        h.mem.write(h.data_base, 4, b"MARK")
        h.submit(
            h.desc(CLASS_NDB, NDB_MARKER, src0_addr=h.data_base, dim0=4)
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)
        self.assertEqual(h.ctx.markers[0][2], b"MARK")

    def test_nmt_copy_copies_bytes(self):
        h = Harness()
        h.mem.write(h.data_base, 8, b"ABCDEFGH")
        h.submit(
            h.desc(
                CLASS_NMT,
                NMT_COPY,
                src0_addr=h.data_base,
                dst0_addr=h.data_base + 0x100,
                dim0=8,
                elem_type=1,
                engine_mask=ENGINE_DMA,
            )
        )
        h.xe.step()
        record = h.drain()[0]
        self.assertEqual(record.status, OK)
        self.assertEqual(record.bytes_done, 8)
        self.assertEqual(h.mem.read(h.data_base + 0x100, 8), b"ABCDEFGH")

    def test_nmt_fill_writes_pattern(self):
        h = Harness()
        h.submit(
            h.desc(
                CLASS_NMT,
                NMT_FILL,
                src0_addr=0x4141_4141_4141_4141,
                dst0_addr=h.data_base + 0x100,
                dim0=10,
                engine_mask=ENGINE_DMA,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)
        self.assertEqual(
            h.mem.read(h.data_base + 0x100, 10), b"A" * 10
        )

    def test_nmt_prefetch_not_supported(self):
        h = Harness()
        before = h.mem.read(h.data_base, 8)
        h.submit(
            h.desc(
                CLASS_NMT,
                NMT_PREFETCH,
                src0_addr=h.data_base,
                dim0=8,
                engine_mask=ENGINE_DMA,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, NOT_SUPPORTED)
        self.assertEqual(h.mem.read(h.data_base, 8), before)

    def test_nmt_fence_completes(self):
        h = Harness()
        h.submit(h.desc(CLASS_NMT, NMT_FENCE))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)

    def test_nsy_fence_completes(self):
        h = Harness()
        h.submit(h.desc(CLASS_NSY, NSY_FENCE))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)

    def test_nsy_event_signal_writes_value(self):
        h = Harness()
        h.submit(
            h.desc(
                CLASS_NSY,
                NSY_EVENT_SIGNAL,
                src0_addr=h.data_base + 0x100,
                dim0=0x1234,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)
        self.assertEqual(h.mem.read_u64(h.data_base + 0x100), 0x1234)

    def test_nsy_barrier_releases_all_waiters(self):
        h = Harness()
        h.submit(h.desc(CLASS_NSY, NSY_BARRIER, dim0=5, dim1=2))
        h.xe.step()
        self.assertEqual(h.ctx.inflight_count, 1)
        h.submit(h.desc(CLASS_NSY, NSY_BARRIER, dim0=5, dim1=2))
        h.xe.step()
        records = h.drain()
        self.assertEqual([r.status for r in records], [OK, OK])
        self.assertEqual(h.ctx.inflight_count, 0)

    def test_npr_query_energy_writes_zero_energy(self):
        h = Harness()
        h.submit(
            h.desc(
                CLASS_NPR,
                NPR_QUERY_ENERGY,
                dst0_addr=h.data_base,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)
        raw = h.mem.read(h.data_base, ENERGY_SNAPSHOT_SIZE)
        self.assertEqual(int.from_bytes(raw[0:4], "little"), 0)
        self.assertEqual(int.from_bytes(raw[4:8], "little"), 0)

    def test_ndp_launch_runs_graph(self):
        h = Harness()
        built = h.build_graph(graph_id=7)
        h.submit(h.launch_desc(built))
        h.xe.step()
        h.xe.run_until_idle(100)
        record = h.drain()[0]
        self.assertEqual(record.status, OK)
        self.assertEqual(record.engine_id, ENGINE_ID_NUL_D)
        self.assertEqual(h.ctx.active_graph_count, 0)
        self.assertEqual(h.ctx.inflight_count, 0)

    def test_ndp_query_reports_graph_status(self):
        h = Harness()
        built = h.build_graph(graph_id=7)
        h.submit(h.launch_desc(built))
        h.xe.step()
        h.xe.run_until_idle(100)
        h.drain()
        h.submit(
            h.desc(
                CLASS_NDP,
                NDP_QUERY,
                graph_id=7,
                dst0_addr=h.data_base,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)
        raw = h.mem.read(h.data_base, GRAPH_STATUS_SIZE)
        self.assertEqual(int.from_bytes(raw[0:4], "little"), 7)
        self.assertEqual(int.from_bytes(raw[4:6], "little"), 3)
        self.assertEqual(int.from_bytes(raw[8:12], "little"), 2)
        self.assertEqual(int.from_bytes(raw[12:16], "little"), 2)

    def test_ndp_cancel_cancels_active_graph(self):
        h = Harness()
        built = h.build_graph(graph_id=7, estimated_cycles=10)
        h.submit(h.launch_desc(built))
        h.xe.step()
        h.submit(
            h.desc(
                CLASS_NDP,
                NDP_CANCEL,
                graph_id=7,
                engine_mask=ENGINE_NUL_D,
            )
        )
        h.xe.step()
        h.xe.run_until_idle(100)
        records = {r.descriptor_id: r for r in h.drain()}
        self.assertEqual(records[2].status, OK)
        self.assertEqual(records[1].status, CANCELED)

    def test_ndp_signal_not_supported(self):
        h = Harness()
        h.submit(
            h.desc(
                CLASS_NDP,
                NDP_SIGNAL,
                graph_id=3,
                stream_id=4,
                dim0=0x55,
            )
        )
        h.xe.step()
        self.assertEqual(h.drain()[0].status, NOT_SUPPORTED)
        self.assertNotIn((3, 4), h.ctx.events)

    def test_completion_engine_ids(self):
        h = Harness()
        h.submit(h.desc(dst0_addr=h.data_base))
        h.submit(
            h.desc(
                CLASS_NMT,
                NMT_COPY,
                src0_addr=h.data_base,
                dst0_addr=h.data_base + 0x100,
                dim0=8,
                engine_mask=ENGINE_DMA,
            )
        )
        h.xe.step()
        h.xe.step()
        records = h.drain()
        self.assertEqual(records[0].engine_id, 0)
        self.assertEqual(records[1].engine_id, ENGINE_ID_DMA)


class CompletionAndContextTests(unittest.TestCase):
    def test_completion_record_fields(self):
        h = Harness()
        desc = h.desc(dst0_addr=h.data_base, flags=FLAG_COMPLETION_IRQ)
        h.submit(desc)
        h.xe.step()
        record = h.drain()[0]
        self.assertEqual(record.descriptor_id, desc.descriptor_id)
        self.assertEqual(record.sequence, desc.sequence)
        self.assertEqual(record.status, OK)
        self.assertEqual(record.flags, 0)
        self.assertEqual(record.timestamp, 1)
        self.assertEqual(record.fault_code, 0)

    def test_no_completion_suppresses_success_record(self):
        h = Harness()
        h.submit(
            h.desc(dst0_addr=h.data_base, flags=FLAG_NO_COMPLETION)
        )
        h.xe.step()
        self.assertEqual(h.ctx.cq_head, h.ctx.cq_tail)
        self.assertEqual(h.ctx.inflight_count, 0)
        self.assertEqual(h.drain(), [])

    def test_no_completion_does_not_suppress_error_record(self):
        h = Harness()
        h.submit(
            h.desc(
                cls=99,
                op=1,
                flags=FLAG_NO_COMPLETION,
            )
        )
        h.xe.step()
        records = h.drain()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].status, BAD_CLASS)

    def test_completion_irq(self):
        h = Harness()
        h.xe.write(h.reg(IRQ_ENABLE), IRQ_COMPLETION, priv=2)
        h.submit(
            h.desc(
                dst0_addr=h.data_base, flags=FLAG_COMPLETION_IRQ
            )
        )
        h.xe.step()
        self.assertTrue(
            h.xe.read(h.reg(IRQ_STATUS), priv=2) & IRQ_COMPLETION
        )
        h.xe.write(h.reg(IRQ_STATUS), IRQ_COMPLETION, priv=2)
        self.assertFalse(
            h.xe.read(h.reg(IRQ_STATUS), priv=2) & IRQ_COMPLETION
        )

    def test_error_irq(self):
        h = Harness()
        h.xe.write(h.reg(IRQ_ENABLE), IRQ_ERROR, priv=2)
        h.submit(h.desc(cls=99, op=1))
        h.xe.step()
        self.assertTrue(
            h.xe.read(h.reg(IRQ_STATUS), priv=2) & IRQ_ERROR
        )

    def test_threshold_irq(self):
        h = Harness()
        h.xe.write(h.reg(CQ_CTRL), 1 | (1 << 16), priv=2)
        h.xe.write(h.reg(IRQ_ENABLE), IRQ_THRESHOLD, priv=2)
        h.submit(h.desc(dst0_addr=h.data_base))
        h.xe.step()
        self.assertTrue(
            h.xe.read(h.reg(IRQ_STATUS), priv=2) & IRQ_THRESHOLD
        )

    def test_global_irq_summary_reflects_context_error(self):
        h = Harness()
        h.xe.write(h.reg(IRQ_ENABLE), IRQ_ERROR, priv=2)
        h.submit(h.desc(cls=99, op=1))
        h.xe.step()
        self.assertTrue(
            h.xe.read(global_register(G_GLOBAL_IRQ_STATUS), priv=2) & 1
        )

    def test_error_info_contains_status(self):
        h = Harness()
        h.submit(h.desc(cls=99, op=1))
        h.xe.step()
        info = h.xe.read(h.reg(ERROR_INFO), priv=2)
        self.assertEqual(info & 0xFFFF, BAD_CLASS)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_BAD_DESCRIPTOR
        )

    def test_error_count_increments(self):
        h = Harness()
        h.xe.write(global_register(G_COUNTER_CONTROL), 1, priv=2)
        h.submit(h.desc(cls=99, op=1))
        h.xe.step()
        from models.nulxe.nulxe_model import G_ERROR_COUNT_LO

        self.assertEqual(
            h.xe.read(global_register(G_ERROR_COUNT_LO), priv=2), 1
        )

    def test_cq_full_backpressure_then_drain(self):
        h = Harness()
        for _ in range(17):
            h.submit(h.desc(dst0_addr=h.data_base))
        h.xe.step()
        self.assertEqual(h.ctx.cq_occupancy(), 16)
        self.assertEqual(len(h.ctx.pending_records), 1)
        self.assertEqual(h.ctx.inflight_count, 1)
        first = h.drain()
        self.assertEqual(len(first), 16)
        h.xe.step()
        second = h.drain()
        self.assertEqual(len(second), 1)
        self.assertEqual(
            [r.status for r in first + second], [OK] * 17
        )

    def test_no_completion_bypasses_full_cq(self):
        h = Harness()
        for _ in range(16):
            h.submit(h.desc(dst0_addr=h.data_base))
        h.xe.step()
        self.assertEqual(h.ctx.cq_occupancy(), 16)
        h.submit(
            h.desc(dst0_addr=h.data_base, flags=FLAG_NO_COMPLETION)
        )
        h.xe.step()
        self.assertEqual(h.ctx.inflight_count, 0)
        self.assertEqual(h.ctx.cq_occupancy(), 16)

    def test_timeout_completes_with_timeout_status(self):
        h = Harness()
        h.xe.write(h.reg(TIMEOUT_MS), 2, priv=2)
        built = h.build_graph(graph_id=7, estimated_cycles=10)
        h.submit(h.launch_desc(built))
        h.xe.step()
        h.xe.step()
        record = h.drain()[0]
        self.assertEqual(record.status, TIMEOUT)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_TIMEOUT
        )

    def test_fast_work_not_timed_out(self):
        h = Harness()
        h.xe.write(h.reg(TIMEOUT_MS), 2, priv=2)
        h.submit(h.desc(dst0_addr=h.data_base))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)

    def test_error_abort_cancels_same_graph(self):
        h = Harness()
        built = h.build_graph(graph_id=7, estimated_cycles=10)
        h.submit(h.launch_desc(built))
        h.xe.step()
        bad = h.desc(
            cls=99,
            op=1,
            graph_id=7,
            flags=FLAG_ERROR_ABORT,
        )
        h.submit(bad)
        h.xe.step()
        h.xe.run_until_idle(100)
        records = {r.descriptor_id: r for r in h.drain()}
        self.assertEqual(records[bad.descriptor_id].status, BAD_CLASS)
        self.assertEqual(records[1].status, CANCELED)

    def test_abort_on_error_ctrl_bit(self):
        h = Harness(enable=False)
        h.xe.write(
            h.reg(CTRL),
            CTRL_ENABLE | CTRL_ABORT_ON_ERROR | CTRL_ERROR_IRQ,
            priv=2,
        )
        built = h.build_graph(graph_id=7, estimated_cycles=10)
        h.submit(h.launch_desc(built))
        h.xe.step()
        h.submit(h.desc(cls=99, op=1, graph_id=7))
        h.xe.step()
        h.xe.run_until_idle(100)
        records = {r.descriptor_id: r for r in h.drain()}
        self.assertEqual(records[1].status, CANCELED)

    def test_status_busy_then_idle(self):
        h = Harness()
        built = h.build_graph(graph_id=7, estimated_cycles=10)
        h.submit(h.launch_desc(built))
        h.xe.step()
        self.assertEqual(h.state(), STATE_BUSY)
        h.xe.run_until_idle(100)
        self.assertEqual(h.state(), STATE_IDLE)

    def test_status_fault_after_descriptor_error(self):
        h = Harness()
        h.submit(h.desc(cls=99, op=1))
        h.xe.step()
        self.assertEqual(h.state(), STATE_FAULT)

    def test_global_status_busy_and_fault(self):
        h = Harness()
        built = h.build_graph(graph_id=7, estimated_cycles=10)
        h.submit(h.launch_desc(built))
        h.xe.step()
        value = h.xe.read(global_register(G_GLOBAL_STATUS), priv=2)
        self.assertTrue(value & 2)
        h.xe.run_until_idle(100)
        h.drain()
        h.submit(h.desc(cls=99, op=1))
        h.xe.step()
        value = h.xe.read(global_register(G_GLOBAL_STATUS), priv=2)
        self.assertTrue(value & 4)

    def test_run_until_idle_raises_when_barrier_never_releases(self):
        h = Harness()
        h.submit(h.desc(CLASS_NSY, NSY_BARRIER, dim0=1, dim1=2))
        h.xe.step()
        with self.assertRaises(RuntimeError):
            h.xe.run_until_idle(5)

    def test_second_context_is_independent(self):
        h = Harness(context=2)
        h.submit(h.desc(dst0_addr=h.data_base))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, OK)
        self.assertEqual(h.ctx.index, 2)

    def test_cross_context_data_address_rejected(self):
        h = Harness()
        h.submit(h.desc(dst0_addr=DATA2))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_ADDRESS)

    def test_foreign_context_id_rejected(self):
        h = Harness()
        h.submit(h.desc(dst0_addr=h.data_base, context_id=2))
        h.xe.step()
        self.assertEqual(h.drain()[0].status, BAD_PERMISSION)

    def test_graph_completion_record_written(self):
        h = Harness()
        built = h.build_graph(graph_id=7)
        h.submit(h.launch_desc(built))
        h.xe.step()
        h.xe.run_until_idle(100)
        status = int.from_bytes(
            h.mem.read(built.completion_addr + 4, 2), "little"
        )
        self.assertEqual(status, OK)

    def test_no_completion_still_writes_graph_completion(self):
        h = Harness()
        built = h.build_graph(graph_id=7)
        h.submit(h.launch_desc(built, flags=FLAG_NO_COMPLETION))
        h.xe.step()
        h.xe.run_until_idle(100)
        self.assertEqual(h.drain(), [])
        status = int.from_bytes(
            h.mem.read(built.completion_addr + 4, 2), "little"
        )
        self.assertEqual(status, OK)

    def test_stalled_state_when_cq_stays_full(self):
        h = Harness()
        for _ in range(17):
            h.submit(h.desc(dst0_addr=h.data_base))
        h.xe.step()
        h.xe.write(h.reg(TIMEOUT_MS), 1, priv=2)
        h.xe.step()
        self.assertTrue(h.ctx.stalled)
        self.assertEqual(h.state(), STATE_STALLED)
        self.assertTrue(
            h.xe.read(h.reg(ERROR_STATUS), priv=2) & ERR_STALLED
        )

    def test_ordered_descriptor_waits_for_prior_stream_work(self):
        h = Harness()
        built = h.build_graph(graph_id=7, estimated_cycles=10)
        first = h.launch_desc(
            built, flags=FLAG_ORDERED, stream_id=1
        )
        second = h.desc(
            dst0_addr=h.data_base,
            flags=FLAG_ORDERED,
            stream_id=1,
            graph_id=7,
        )
        h.submit(first, second)
        h.xe.step()
        self.assertEqual(second.descriptor_id in h.ctx.inflight, True)
        queued = [i for i in h.ctx.queued if i.descriptor.descriptor_id == second.descriptor_id]
        self.assertEqual(len(queued), 1)
        self.assertEqual(queued[0].state, "QUEUED")
        h.xe.run_until_idle(100)
        records = {r.descriptor_id: r for r in h.drain()}
        self.assertEqual(records[first.descriptor_id].status, OK)
        self.assertEqual(records[second.descriptor_id].status, OK)


if __name__ == "__main__":
    unittest.main()


