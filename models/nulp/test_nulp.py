"""Tests for the NUL-P0/P1 trace-driven cycle model.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).

SPEC: docs/architecture/NUL_X_PRODUCT_ARCHITECTURE.md §2, §5-§8, §12
"""

import csv
import math
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from models.common.nulcommon import BAD_LENGTH, NOT_SUPPORTED
from models.nulp.nulp_model import (
    P0,
    P1,
    NulP,
    TraceError,
    TraceOp,
    load_trace,
    parse_trace,
    profile,
)
from models.nulp.sweep import (
    default_configs,
    default_traces,
    run_sweep,
    trace_alu_chain,
    trace_alu_independent,
    trace_branchy,
    trace_memory_mix,
)


class _RecordingNulP(NulP):
    """NulP that records the cycle each uop issues."""

    def __init__(self, config=P0):
        super().__init__(config)
        self.issued = []

    def _issue(self, cycle):
        super()._issue(cycle)
        for uop in self.rob:
            if uop.issue_cycle == cycle:
                self.issued.append((uop.op, cycle, uop.done_cycle))


class ConfigTests(unittest.TestCase):
    def test_p0_defaults(self):
        self.assertEqual(P0.width, 4)
        self.assertEqual(P0.rob_size, 128)
        self.assertEqual(P0.int_alus, 3)
        self.assertEqual(P0.load_agus, 2)
        self.assertEqual(P0.store_agus, 1)
        self.assertEqual(P0.l1i_kib, 32)
        self.assertEqual(P0.l1d_kib, 32)
        self.assertEqual(P0.l2_kib, 512)

    def test_p1_defaults(self):
        self.assertEqual(P1.width, 6)
        self.assertEqual(P1.rob_size, 256)
        self.assertEqual(P1.int_alus, 4)
        self.assertEqual(P1.load_agus, 3)
        self.assertEqual(P1.store_agus, 2)
        self.assertEqual(P1.l1i_kib, 64)
        self.assertEqual(P1.l1d_kib, 64)
        self.assertEqual(P1.l2_kib, 1024)

    def test_profile_returns_a_copy(self):
        first = profile("P0")
        second = profile("P0")
        self.assertEqual(first, second)
        self.assertIsNot(first, second)

    def test_unknown_profile_returns_not_supported(self):
        with self.assertRaises(TraceError) as ctx:
            profile("P2")
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_zero_width_rejected(self):
        with self.assertRaises(ValueError):
            replace(P0, width=0)

    def test_issue_width_above_width_rejected(self):
        with self.assertRaises(ValueError):
            replace(P0, issue_width=5)

    def test_rob_smaller_than_width_rejected(self):
        with self.assertRaises(ValueError):
            replace(P0, rob_size=3)

    def test_negative_mispredict_penalty_rejected(self):
        with self.assertRaises(ValueError):
            replace(P0, mispredict_penalty=-1)

    def test_zero_alu_rejected(self):
        with self.assertRaises(ValueError):
            replace(P0, int_alus=0)


class TraceParsingTests(unittest.TestCase):
    def test_parse_basic_alu(self):
        ops = parse_trace("op=alu dest=r1 src=r2,r3\n")
        self.assertEqual(
            ops, [TraceOp("alu", "r1", ("r2", "r3"))]
        )

    def test_parse_comments_and_blank_lines(self):
        text = "# header\n\nop=fence # trailing comment\n"
        self.assertEqual(parse_trace(text), [TraceOp("fence")])

    def test_parse_hex_address_and_flags(self):
        ops = parse_trace(
            "op=load dest=r1 src=r2 addr=0x1000 miss=1\n"
        )
        self.assertEqual(
            ops, [TraceOp("load", "r1", ("r2",), addr=0x1000, miss=True)]
        )

    def test_parse_empty_trace(self):
        self.assertEqual(parse_trace(""), [])

    def test_missing_op_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("dest=r1 src=r2\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_unknown_op_returns_not_supported(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=vector dest=v1\n")
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_unknown_field_returns_not_supported(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=alu dest=r1 src=r2 foo=1\n")
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_duplicate_field_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=alu dest=r1 dest=r2\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_malformed_address_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=load dest=r1 src=r2 addr=zz\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_negative_address_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=load dest=r1 src=r2 addr=-8\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_alu_missing_dest_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=alu src=r2\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_store_with_dest_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=store dest=r1 src=r2\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_store_with_miss_flag_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=store src=r2 miss=1\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_branch_with_dest_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=branch dest=r1 src=r2\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_fence_with_source_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=fence src=r1\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_load_without_source_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=load dest=r1\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_branch_with_two_sources_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=branch src=r1,r2\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_invalid_boolean_rejected(self):
        with self.assertRaises(TraceError) as ctx:
            parse_trace("op=load dest=r1 src=r2 miss=maybe\n")
        self.assertEqual(ctx.exception.status, BAD_LENGTH)

    def test_load_trace_from_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.txt"
            path.write_text(
                "op=alu dest=r1 src=r2\nop=fence\n", encoding="utf-8"
            )
            self.assertEqual(
                load_trace(str(path)),
                [TraceOp("alu", "r1", ("r2",)), TraceOp("fence")],
            )


class ExecutionTests(unittest.TestCase):
    def run_trace(self, ops, config=P0):
        return NulP(config).run(ops)

    def test_single_alu_retires_in_two_cycles(self):
        result = self.run_trace([TraceOp("alu", "r1", ("r0",))])
        self.assertEqual(result.cycles, 2)
        self.assertEqual(result.retired, 1)
        self.assertEqual(result.ipc, 0.5)

    def test_four_independent_alus_use_three_alus(self):
        result = self.run_trace(
            [TraceOp("alu", f"r{i}", ("r0",)) for i in range(4)]
        )
        self.assertEqual(result.cycles, 3)
        self.assertEqual(result.retired, 4)

    def test_eight_independent_alus_are_alu_limited(self):
        result = self.run_trace(
            [TraceOp("alu", f"r{i}", ("r0",)) for i in range(8)]
        )
        self.assertEqual(result.cycles, 5)
        self.assertGreater(result.stalls["fu_busy"], 0)

    def test_two_wide_config_is_fetch_limited(self):
        config = replace(
            P0, width=2, issue_width=2, rob_size=8, int_alus=4
        )
        result = self.run_trace(trace_alu_independent(64), config)
        self.assertEqual(result.cycles, 33)
        self.assertEqual(result.retired, 64)

    def test_dependency_chain_serializes(self):
        result = self.run_trace(trace_alu_chain(5))
        self.assertEqual(result.cycles, 6)
        self.assertEqual(result.retired, 5)

    def test_mul_latency(self):
        result = self.run_trace([TraceOp("mul", "r1", ("r0", "r2"))])
        self.assertEqual(result.cycles, 4)

    def test_fp_latency_and_pipe(self):
        result = self.run_trace([TraceOp("fp", "f1", ("f0",))])
        self.assertEqual(result.cycles, 5)

    def test_load_latency(self):
        result = self.run_trace([TraceOp("load", "r1", ("r0",))])
        self.assertEqual(result.cycles, 5)

    def test_load_miss_adds_miss_latency(self):
        result = self.run_trace(
            [TraceOp("load", "r1", ("r0",), miss=True)]
        )
        self.assertEqual(result.cycles, 17)

    def test_store_latency(self):
        result = self.run_trace([TraceOp("store", srcs=("r0", "r1"))])
        self.assertEqual(result.cycles, 2)

    def test_store_and_load_use_separate_agus(self):
        result = self.run_trace(
            [
                TraceOp("store", srcs=("r0", "r1")),
                TraceOp("load", "r2", ("r3",)),
            ]
        )
        self.assertEqual(result.cycles, 5)

    def test_correct_branch_does_not_flush(self):
        result = self.run_trace(
            [
                TraceOp("branch", srcs=("r1",)),
                TraceOp("alu", "r2", ("r0",)),
            ]
        )
        self.assertEqual(result.cycles, 2)
        self.assertEqual(result.mispredicts, 0)
        self.assertEqual(result.flushes, 0)

    def test_mispredicted_branch_flushes_and_pays_penalty(self):
        result = self.run_trace(
            [
                TraceOp("branch", srcs=("r1",), mispredict=True),
                TraceOp("alu", "r2", ("r0",)),
                TraceOp("alu", "r3", ("r0",)),
            ]
        )
        self.assertEqual(result.cycles, 16)
        self.assertEqual(result.retired, 3)
        self.assertEqual(result.mispredicts, 1)
        self.assertEqual(result.flushes, 1)
        self.assertEqual(result.squashed, 2)
        self.assertGreater(result.stalls["branch_flush"], 0)

    def test_mispredict_is_consumed_on_refetch(self):
        result = self.run_trace(
            [
                TraceOp("branch", srcs=("r1",), mispredict=True),
                TraceOp("alu", "r2", ("r0",)),
            ]
        )
        self.assertEqual(result.retired, 2)
        self.assertEqual(result.mispredicts, 1)

    def test_fence_waits_for_older_load(self):
        result = self.run_trace(
            [
                TraceOp("load", "r1", ("r0",)),
                TraceOp("fence"),
            ]
        )
        self.assertEqual(result.cycles, 6)
        self.assertEqual(result.retired, 2)

    def test_fence_does_not_issue_before_blocked_load(self):
        model = _RecordingNulP(P0)
        model.run(
            [
                TraceOp("mul", "r1", ("r0", "r2")),
                TraceOp("load", "r2", ("r1",)),
                TraceOp("fence"),
            ]
        )
        fence_issue = next(
            cycle for op, cycle, _done in model.issued if op == "fence"
        )
        load_done = next(
            done for op, _cycle, done in model.issued if op == "load"
        )
        self.assertGreaterEqual(fence_issue, load_done)

    def test_fence_alone(self):
        result = self.run_trace([TraceOp("fence")])
        self.assertEqual(result.cycles, 2)

    def test_rob_full_is_counted(self):
        config = replace(
            P0, width=4, issue_width=4, rob_size=4, int_alus=3
        )
        result = self.run_trace(
            [TraceOp("alu", f"r{i}", ("r0",)) for i in range(20)],
            config,
        )
        self.assertGreater(result.stalls["rob_full"], 0)
        self.assertEqual(result.retired, 20)

    def test_p1_is_not_slower_than_p0_on_independent_alu(self):
        trace = trace_alu_independent(64)
        p0 = self.run_trace(trace, P0)
        p1 = self.run_trace(trace, P1)
        self.assertLessEqual(p1.cycles, p0.cycles)

    def test_retired_equals_trace_length(self):
        trace = trace_memory_mix(12) + trace_branchy(12)
        result = self.run_trace(trace)
        self.assertEqual(result.retired, len(trace))

    def test_ipc_matches_retired_over_cycles(self):
        result = self.run_trace(trace_alu_chain(8))
        self.assertAlmostEqual(
            result.ipc, result.retired / result.cycles, places=12
        )

    def test_cycle_count_lower_bound(self):
        result = self.run_trace(trace_alu_independent(64))
        self.assertGreaterEqual(
            result.cycles, math.ceil(result.retired / P0.width)
        )

    def test_energy_and_power_are_zero(self):
        result = self.run_trace(trace_memory_mix(8))
        self.assertEqual(result.energy_uJ, 0)
        self.assertEqual(result.average_power_mW, 0)

    def test_stall_counts_are_non_negative(self):
        result = self.run_trace(trace_branchy(16))
        for value in result.stalls.values():
            self.assertGreaterEqual(value, 0)

    def test_deterministic_replay(self):
        trace = trace_branchy(24)
        first = self.run_trace(trace)
        second = self.run_trace(trace)
        self.assertEqual(first.as_row(), second.as_row())

    def test_max_cycles_guard(self):
        with self.assertRaises(RuntimeError):
            NulP(P0).run(
                [TraceOp("alu", "r1", ("r0",))], max_cycles=0
            )

    def test_unsupported_op_through_api(self):
        with self.assertRaises(TraceError) as ctx:
            NulP(P0).run([TraceOp("vector", "v1", ("v0",))])
        self.assertEqual(ctx.exception.status, NOT_SUPPORTED)

    def test_empty_trace_is_zero_cycles(self):
        result = self.run_trace([])
        self.assertEqual(result.cycles, 0)
        self.assertEqual(result.retired, 0)
        self.assertEqual(result.ipc, 0.0)

    def test_profile_name_in_result(self):
        result = self.run_trace([TraceOp("fence")], P1)
        self.assertEqual(result.profile, "P1")


class SweepTests(unittest.TestCase):
    def test_default_config_count(self):
        self.assertEqual(len(default_configs()), 72)

    def test_default_traces_are_non_empty(self):
        traces = default_traces()
        self.assertEqual(
            set(traces),
            {"alu_independent", "alu_chain", "memory_mix", "branchy"},
        )
        for trace in traces.values():
            self.assertTrue(trace)

    def test_small_sweep_writes_files(self):
        config = replace(
            P0, name="tiny", width=2, issue_width=2, rob_size=8
        )
        traces = {"alu": trace_alu_independent(8)}
        with tempfile.TemporaryDirectory() as tmp:
            rows = run_sweep(
                tmp, configs=[config], traces=traces
            )
            self.assertEqual(len(rows), 1)
            self.assertTrue((Path(tmp) / "sweep.csv").is_file())
            self.assertTrue((Path(tmp) / "SWEEP.md").is_file())
            with (Path(tmp) / "sweep.csv").open(
                newline="", encoding="utf-8"
            ) as handle:
                reader = csv.DictReader(handle)
                csv_rows = list(reader)
            self.assertEqual(len(csv_rows), 1)
            self.assertEqual(csv_rows[0]["energy_uJ"], "0")
            self.assertEqual(csv_rows[0]["average_power_mW"], "0")
            self.assertEqual(csv_rows[0]["retired"], "8")

    def test_sweep_markdown_has_evidence_label(self):
        config = replace(
            P0, name="tiny", width=2, issue_width=2, rob_size=8
        )
        with tempfile.TemporaryDirectory() as tmp:
            run_sweep(
                tmp,
                configs=[config],
                traces={"alu": trace_alu_independent(4)},
            )
            text = (Path(tmp) / "SWEEP.md").read_text(encoding="utf-8")
            self.assertIn("Modeled (Phase 2a, pre-approval, DR-23)", text)
            self.assertIn("not a", text)
            self.assertIn("performance", text)

    def test_sweep_is_deterministic(self):
        config = replace(
            P0, name="tiny", width=2, issue_width=2, rob_size=8
        )
        traces = {"alu": trace_alu_independent(8)}
        with tempfile.TemporaryDirectory() as first:
            run_sweep(first, configs=[config], traces=traces)
            with tempfile.TemporaryDirectory() as second:
                run_sweep(second, configs=[config], traces=traces)
                self.assertEqual(
                    (Path(first) / "sweep.csv").read_bytes(),
                    (Path(second) / "sweep.csv").read_bytes(),
                )
                self.assertEqual(
                    (Path(first) / "SWEEP.md").read_bytes(),
                    (Path(second) / "SWEEP.md").read_bytes(),
                )


if __name__ == "__main__":
    unittest.main()
