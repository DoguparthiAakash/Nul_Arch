# Phase 2a requirement-to-test coverage

**Evidence label: Modeled (Phase 2a, pre-approval, DR-23).**

Status: Stage 7 quality gate.

This is a requirement-to-test map, not a line-coverage percentage. The models
are executable reference models; a passing test shows that the model implements
the named behavior, not that hardware, timing, power, area, thermal, security,
or Linux behavior has been demonstrated.

## Test inventory

| Module | Test classes | Tests |
| --- | --- | ---: |
| `models/common/test_common.py` | `HelperTests`, `MemoryTests`, `WindowTests` | 22 |
| `models/nuld/test_nuld.py` | `AdmissionHeaderTests`, `AdmissionGraphTests`, `FormatTests`, `ExecutionTests` | 91 |
| `models/nulxe/test_nulxe.py` | `DescriptorTests`, `DescriptorValidationTests`, `GlobalRegisterTests`, `ContextRegisterTests`, `QueueTests`, `SequenceAndDependencyTests`, `DescriptorExecutionTests`, `CompletionAndContextTests` | 152 |
| `models/tests/test_integration.py` | `IntegrationTests` | 19 |
| `models/tests/test_fuzz.py` | five seeded fuzz classes | 8 |
| `models/nulp/test_nulp.py` | `ConfigTests`, `TraceParsingTests`, `ExecutionTests`, `SweepTests` | 62 |
| **Total** | | **354** |

The suite is discovered with:

```sh
python -m unittest discover -s models -p "test_*.py" -v
```

## Requirement map

### Common primitives

| Requirement | Representative tests | Notes |
| --- | --- | --- |
| NUL-XE completion status codes and names (`NUL_XE_SPEC.md` §6.1) | `common.test_common.HelperTests`; `nulxe.test_nulxe.DescriptorTests` | Status values are shared by NUL-XE, NUL-D, and integration tests. |
| NXD-1 memory regions, unmapped accesses, boot ROM, reserved gaps (`NXD1_SPEC.md` §4) | `common.test_common.MemoryTests` | Covers last-byte addresses, cross-region faults, zero-length accesses, and read-only boot ROM. |
| Context window base/limit, 4 KiB alignment, enable, permissions, 32-bit high words (`NUL_XE_SPEC.md` §7.1) | `common.test_common.WindowTests` | Disabled windows, exact boundaries, overflow, unaligned bases, permission mismatch, and high-word rejection. |
| CRC-32, power-of-two, serial-number arithmetic (`NUL_XE_SPEC.md` §4.2, §7; graph checksum) | `common.test_common.HelperTests`; `nuld.test_nuld.FormatTests.test_builder_checksum_matches`; `nulxe.test_nulxe.SequenceAndDependencyTests.test_sequence_wrap` | The helper tests cover the arithmetic; the model tests exercise it in context. |

### NUL-D v0.1

**Spec:** `docs/architecture/DATAFLOW_ARCHITECTURE.md` §3-§6.

| Requirement | Representative tests |
| --- | --- |
| Graph header layout, magic, version, size, checksum, context, alignment, reserved fields | `FormatTests.test_header_round_trip`; `AdmissionHeaderTests.test_bad_magic`, `test_bad_version`, `test_bad_header_size`, `test_checksum_mismatch`, `test_misaligned_header`, `test_reserved_header_word`, `test_reserved_header_tail` |
| NXD-1 admission limits: 96 nodes, 192 edges, 192 tokens | `AdmissionHeaderTests.test_node_limit`, `test_edge_limit`, `test_token_limit`; `AdmissionGraphTests.test_node_port_limit` |
| Node record fields, ports, opcodes, precision, flags | `FormatTests.test_node_round_trip`; `AdmissionGraphTests.test_unknown_opcode`, `test_control_not_supported`, `test_const_not_supported`, `test_fp32_precision_not_supported`, `test_reserved_node_flag`, `test_source_port_out_of_range`, `test_destination_port_out_of_range` |
| Edge record fields, type, flags, duplicate and arity rules | `FormatTests.test_edge_round_trip`; `AdmissionGraphTests.test_duplicate_edge`, `test_two_edges_into_one_input`, `test_arity_mismatch`, `test_edge_missing_node`, `test_reserved_edge_flag`, `test_reserved_token_type` |
| Token records, token slots, buffer depth, token-pool lifecycle | `FormatTests.test_token_round_trip`, `test_builder_token_slots_are_disjoint`; `AdmissionGraphTests.test_zero_buffer_depth`, `test_overlapping_token_slots`; `ExecutionTests.test_token_pool_records_track_lifecycle`, `test_buffer_token_payload_is_opaque` |
| Config blocks, range tables, metadata protection | `AdmissionGraphTests.test_config_too_small`, `test_config_range_table_out_of_bounds`, `test_config_reserved_nonzero`, `test_config_overlaps_metadata`, `test_declared_range_*`; `ExecutionTests.test_store_outside_declared_range_faults` |
| Dependency graph, cycles, missing inputs, duplicate IDs | `AdmissionGraphTests.test_cycle_rejected`, `test_no_source`, `test_unconnected_input`, `test_duplicate_node_id`, `test_subgraph_not_supported` |
| Side-effect, idempotent, and no-cancel flag constraints | `AdmissionGraphTests.test_side_effect_forbids_idempotent`, `test_side_effect_requires_no_cancel` |
| Scheduler, priority, engine capacity, graph completion | `ExecutionTests.test_priority_dispatch`, `test_engine_capacity_queues`, `test_completion_record_written`, `test_completion_written_once`, `test_max_cycles_guard` |
| Memory hazards and fences | `ExecutionTests.test_overlapping_write_ranges_serialize`, `test_disjoint_write_ranges_run_concurrently`, `test_fence_orders_store_before_load`, `test_fence_waits_for_inflight_memory`, `test_fences_serialize` |
| Arithmetic: ADD, MUL, MAC, INT8/INT32 accumulation, RELU, COPY | `ExecutionTests.test_add_executes`, `test_mac_executes`, `test_int8_mac_accumulates_in_32_bits`, `test_int8_wraps`, `test_relu_clamps_negative`, `test_fanout_copies_token` |
| Loads, stores, DMA, barriers, poison propagation | `ExecutionTests.test_store_then_load`, `test_load_unmapped_faults`, `test_dma_copies_and_reports_completion`, `test_barrier_releases_all_outputs`, `test_poison_input_faults_consumer`, `test_poison_propagates_on_flagged_edge` |
| Faults, cancellation, partial completion, abort-on-error | `ExecutionTests.test_fault_cancels_whole_graph_by_default`, `test_allow_partial_completes_independent_subgraph`, `test_error_abort_overrides_allow_partial`, `test_cancel_is_idempotent_and_waits_for_running` |
| Completion record layout and values | `FormatTests.test_completion_round_trip`; `ExecutionTests.test_completion_record_written`, `test_completion_written_once` |

### NUL-XE 1.0

**Spec:** `docs/specifications/NUL_XE_SPEC.md` §4-§8 and
`docs/architecture/NXD1_SPEC.md` §8.

| Requirement | Representative tests |
| --- | --- |
| 128-byte descriptor layout, common fields, round-trip, reserved bytes | `DescriptorTests.test_descriptor_roundtrip_all_fields`, `test_descriptor_is_128_bytes`, `test_descriptor_reserved_bytes_roundtrip`, `test_descriptor_parse_rejects_wrong_length` |
| Descriptor validation order and version/class/opcode/length checks | `DescriptorValidationTests.test_version_checked_before_class`, `test_class_checked_before_context`, `test_unknown_class_rejected`, `test_unknown_opcode_rejected`, `test_descriptor_length_must_be_128` |
| Reserved fields, unused fields, `completion_slot`, QoS/power/DVFS/fence flags | `DescriptorValidationTests.test_reserved_flag_bits_rejected`, `test_reserved_descriptor_byte_66_rejected`, `test_reserved_descriptor_byte_7f_rejected`, `test_completion_slot_must_be_zero`, `test_unused_*`, `test_fence_flags_reserved_bits` |
| Context ID, privilege, security domain, secure/privileged flags, engine mask | `DescriptorValidationTests.test_context_id_must_match_queue`, `test_descriptor_privilege_*`, `test_privileged_flag_requires_privilege`, `test_secure_flag_requires_secure_context`, `test_security_domain_must_match`, `test_engine_must_be_in_context_mask`, `test_engine_must_be_supported_by_nxd1` |
| Queue rings, SQ/CQ doorbells, wrap, full/backpressure, idempotence | `QueueTests.test_ring_wraps_after_sixteen_descriptors`, `test_idempotent_doorbell`, `test_doorbell_beyond_ring_reports_queue_full`, `test_doorbell_while_disabled_errors`; `CompletionAndContextTests.test_cq_full_backpressure_then_drain` |
| Context registers, reset, enable, freeze, windows | `ContextRegisterTests.test_context_reset_values`, `test_enable_without_queues_fails`, `test_enable_without_window_coverage_fails`, `test_ctrl_bits_frozen_while_enabled`, `test_queue_registers_frozen_while_enabled`, `test_window_*` |
| Global registers, status, counters, M-mode, debug access | `GlobalRegisterTests.test_identity_registers`, `test_global_registers_require_m_mode`, `test_counters_count_and_reset`, `test_global_status_initially_enabled`, `test_global_debug_write_is_rejected` |
| Sequence rules, duplicate IDs, dependencies, cycles, failed dependencies | `SequenceAndDependencyTests.test_first_sequence_zero_accepted`, `test_older_sequence_rejected`, `test_sequence_wrap`, `test_duplicate_descriptor_id_rejected`, `test_dependency_cycle_rejected`, `test_missing_dependency_rejected`, `test_dependency_orders_completions`, `test_dependency_on_rejected_descriptor_faults`, `test_dependency_waits_for_completion` |
| NXD-1 exact opcode subset: NMT COPY/FILL/FENCE | `DescriptorExecutionTests.test_nmt_copy_copies_bytes`, `test_nmt_fill_writes_pattern`, `test_nmt_fence_completes` |
| NXD-1 exact opcode subset: NDP LAUNCH/CANCEL/QUERY | `DescriptorExecutionTests.test_ndp_launch_runs_graph`, `test_ndp_cancel_cancels_active_graph`, `test_ndp_query_reports_graph_status`; `IntegrationTests` |
| NXD-1 exact opcode subset: NSY FENCE/BARRIER/EVENT_SIGNAL | `DescriptorExecutionTests.test_nsy_fence_completes`, `test_nsy_barrier_releases_all_waiters`, `test_nsy_event_signal_writes_value` |
| NXD-1 exact opcode subset: NDB MARKER/TIMESTAMP | `DescriptorExecutionTests.test_ndb_marker_records_payload`, `test_ndb_timestamp_writes_virtual_time` |
| NXD-1 exact opcode subset: NPR QUERY_ENERGY | `DescriptorExecutionTests.test_npr_query_energy_writes_zero_energy` |
| Deliberately unsupported opcodes/classes return `NOT_SUPPORTED` | `DescriptorValidationTests.test_unsupported_ngr_rejected`, `test_unsupported_opcodes_return_not_supported`; `DescriptorExecutionTests.test_ndp_signal_not_supported`, `test_nmt_prefetch_not_supported` |
| Completion record fields, CQ ownership, IRQ, threshold, error status | `CompletionAndContextTests.test_completion_record_fields`, `test_completion_irq`, `test_error_irq`, `test_threshold_irq`, `test_error_status_write_to_clear`, `test_error_info_contains_status` |
| Timeout, watchdog, stalled CQ, status encoding | `CompletionAndContextTests.test_timeout_completes_with_timeout_status`, `test_fast_work_not_timed_out`, `test_stalled_state_when_cq_stays_full`, `test_status_busy_then_idle`, `test_run_until_idle_raises_when_barrier_never_releases` |
| `NO_COMPLETION`, graph completion records, abort behavior | `CompletionAndContextTests.test_no_completion_suppresses_success_record`, `test_no_completion_does_not_suppress_error_record`, `test_no_completion_still_writes_graph_completion`, `test_no_completion_bypasses_full_cq`, `test_abort_on_error_ctrl_bit`, `test_error_abort_cancels_same_graph` |
| Context/global status and interrupt aggregation | `CompletionAndContextTests.test_global_status_busy_and_fault`, `test_global_irq_summary_reflects_context_error`, `test_second_context_is_independent` |

### Integration and fuzzing

| Requirement | Representative tests |
| --- | --- |
| NUL-XE `NDP LAUNCH` executes a NUL-D graph end to end and writes both completion records | `IntegrationTests.test_launch_add_graph_end_to_end`, `test_graph_completion_record_visible_before_descriptor_ok`, `test_graph_completion_engine_id_is_nuld` |
| Graph memory results are visible before the descriptor completes | `IntegrationTests.test_graph_store_visible_after_completion`, `test_nmt_copy_then_dependent_graph_reads_data`, `test_nmt_fill_then_graph_load` |
| Graph DMA and cancellation | `IntegrationTests.test_graph_dma_copies_bytes`, `test_launch_cancel_updates_graph_completion`, `test_error_abort_cancels_graph` |
| Dependency on a completed launch | `IntegrationTests.test_dependency_on_completed_launch`; `SequenceAndDependencyTests.test_dependency_waits_for_completion` |
| Two contexts and two graphs in one context | `IntegrationTests.test_two_contexts_run_independently`, `test_two_graphs_concurrent_in_one_context`, `test_two_graphs_sequential` |
| Timeout and queue wrap through the full stack | `IntegrationTests.test_timeout_cancels_graph`, `test_queue_wrap_with_launch` |
| Mutated descriptors and graph headers never crash the model | `DescriptorMutationFuzzTests.test_mutated_descriptors_never_crash_the_model`, `test_mutated_graph_header_never_crashes_the_model` |
| Descriptor and completion round-trips | `DescriptorRoundTripFuzzTests.test_random_descriptors_round_trip`, `test_random_completions_round_trip` |
| Random DAGs match an independent Python oracle and replay deterministically | `GraphDagFuzzTests.test_random_dags_match_python_oracle`, `test_random_dags_are_deterministic` |
| Random submit/step/drain queue sequences | `QueueFuzzTests.test_random_submit_step_drain_sequences` |
| Random supported descriptors complete | `RandomDescriptorSequenceFuzzTests.test_random_supported_descriptors_complete` |

The fuzz seeds are deterministic and reported through `subTest` on failure:

| Area | Seed | Iterations |
| --- | --- | ---: |
| Descriptor round-trip | `0x5EED0001` | 300 |
| Completion round-trip | `0x5EED0002` | 200 |
| Mutated descriptors through NUL-XE | `0x5EED0010` | 120 |
| Mutated graph headers through NUL-XE | `0x5EED0011` | 40 |
| Random supported descriptors | `0x5EED0020` | 150 |
| Random DAGs against a Python oracle | `0x5EED0030` | 80 |
| DAG determinism replay | `0x5EED0031` | 30 |
| Random submit/step/drain queue sequences | `0x5EED0040` | 120 |

### NUL-P0/P1 trace-driven cycle model

**Spec:** `docs/architecture/NUL_X_PRODUCT_ARCHITECTURE.md` §7-§8, §12, §17.

| Requirement | Representative tests |
| --- | --- |
| P0/P1 profiles, lower-bound defaults, validation | `ConfigTests.test_p0_defaults`, `test_p1_defaults`, `test_profile_returns_a_copy`, `test_zero_width_rejected`, `test_zero_alu_rejected`, `test_rob_smaller_than_width_rejected`, `test_issue_width_above_width_rejected`, `test_negative_mispredict_penalty_rejected`, `test_unknown_profile_returns_not_supported` |
| Trace format, comments, hex addresses, flags, malformed records | `TraceParsingTests.test_parse_basic_alu`, `test_parse_comments_and_blank_lines`, `test_parse_hex_address_and_flags`, `test_negative_address_rejected`, `test_malformed_address_rejected`, `test_duplicate_field_rejected`, `test_unknown_field_returns_not_supported`, `test_load_trace_from_file` |
| Fetch/issue width, ALU and AGU limits, ROB capacity | `ExecutionTests.test_single_alu_retires_in_two_cycles`, `test_four_independent_alus_use_three_alus`, `test_eight_independent_alus_are_alu_limited`, `test_two_wide_config_is_fetch_limited`, `test_rob_full_is_counted`, `test_store_and_load_use_separate_agus` |
| Dependencies, latencies, load misses, store latency | `ExecutionTests.test_dependency_chain_serializes`, `test_load_latency`, `test_load_miss_adds_miss_latency`, `test_store_latency`, `test_mul_latency`, `test_fp_latency_and_pipe` |
| Branches, flush, mispredict penalty and refetch | `ExecutionTests.test_correct_branch_does_not_flush`, `test_mispredicted_branch_flushes_and_pays_penalty`, `test_mispredict_is_consumed_on_refetch` |
| Fences and older memory operations | `ExecutionTests.test_fence_waits_for_older_load`, `test_fence_does_not_issue_before_blocked_load`, `test_fence_alone` |
| Determinism, retirement, IPC, stall counters, max-cycle guard | `ExecutionTests.test_deterministic_replay`, `test_retired_equals_trace_length`, `test_ipc_matches_retired_over_cycles`, `test_stall_counts_are_non_negative`, `test_cycle_count_lower_bound`, `test_max_cycles_guard` |
| Energy/power evidence boundary | `ExecutionTests.test_energy_and_power_are_zero`; `SweepTests.test_sweep_markdown_has_evidence_label` |
| Sweep generation and determinism | `SweepTests.test_default_config_count`, `test_default_traces_are_non_empty`, `test_small_sweep_writes_files`, `test_sweep_is_deterministic`; `models/results/SWEEP.md`, `models/results/sweep.csv` |

## Quality gate checks

| Check | Command or method | Result |
| --- | --- | --- |
| Full suite, verbose | `python -m unittest discover -s models -p "test_*.py" -v` | 354 tests, OK (0.523 s) |
| Full suite, repeat | `python -m unittest discover -s models -p "test_*.py"` | 354 tests, OK (0.503 s) |
| Bytecode compile | `python -m py_compile` on all changed model/test files | OK |
| Stdlib only | AST import scan of every `models/**/*.py` | `__future__`, `argparse`, `collections`, `csv`, `dataclasses`, `math`, `models`, `pathlib`, `random`, `tempfile`, `typing`, `unittest`, `zlib`; no third-party module |
| No stubs or placeholder implementation | Scan for bare `pass`, `TODO`, `FIXME`, `NotImplemented` | None |
| NUL-P sweep | `python -m models.nulp.sweep` | 288 rows; `energy_uJ` and `average_power_mW` are `0` for every row |
| Phase 1 documents unchanged | `git diff --name-only 3c0f475..HEAD -- docs/architecture docs/specifications` | Empty |
| No model build/cache artifacts tracked | `git ls-files models` filtered for `__pycache__`, `.pyc`, `models/build/` | Empty |
| Makefile targets present | `make -n models-test`, `make -n models-sweep` (WSL) or Makefile inspection | `models-test` and `models-sweep` defined; existing targets unchanged |
| Deterministic fuzz and sweep | Seeded tests; `test_sweep_is_deterministic` | OK |

The WSL service was stopped and disabled during Stage 6 and Stage 7, so the
quality gate used Windows `python` 3.14.6 with the same unittest command. The
Makefile still selects `python3` first and falls back to `python`.

## Not covered or deliberately unsupported

These are limitations, not hidden passes:

- **NUL-XE classes outside NXD-1.** NGR, NVX, and NMX return `NOT_SUPPORTED`.
  Within the supported classes, NDP SIGNAL, NMT PREFETCH, NDB COUNTER_READ, and
  NSY SEM_POST/SEM_WAIT return `NOT_SUPPORTED` because `NXD1_SPEC.md` §8 does
  not list them (`GAP-44`, `SF-18`). Tests assert the status.
- **Descriptor-level aging.** `NUL_XE_SPEC.md` §8.3 specifies round-robin aging
  within a priority. The model dispatches every eligible descriptor in one
  step and has no descriptor service limit, so aging is not observable
  (`GAP-75`).
- **Window privileged/secure predicate.** The model checks R/W/X window bits
  and separately checks descriptor/context privilege and security. The window
  bits 3 and 4 have no normative predicate (`GAP-70`, `SF-6`).
- **`fence_flags` and `NSY BARRIER` protocol.** No bit assignment or barrier
  release protocol is specified; the model accepts the flags and completes the
  barrier immediately (`GAP-71`, `GAP-72`, `SF-9`, `SF-10`).
- **NUL-D output-buffer accounting.** The token pool and per-edge buffer depth
  are modeled; the separate output-buffer capacity named by §4.1/§6.4 is not
  (`GAP-73`, `SF-14`).
- **NUL-D `error_node` width.** A 32-bit `node_id` is truncated to the 16-bit
  completion field; this matters only above 65535 nodes (`GAP-74`, `SF-17`).
- **NUL-P load/store queues and pipeline depth.** The model parameterizes
  width, ROB, issue width, functional-unit counts, and relative latencies, but
  not the initial P0 32/24 load/store queues or a 10-12 stage pipeline
  (`GAP-77`).
- **NUL-P caches, TLB, coherence, and predictor state.** The trace supplies
  miss and mispredict events; there are no cache arrays or predictor state
  (`GAP-63`, `GAP-64`).
- **NUL-P energy/power.** No calibrated model exists; all energy and power
  fields are zero (`GAP-65`).
- **Spike trace conversion.** `spike` is not installed (`GAP-69`); only
  synthetic traces are used.
- **RTL, instruction encodings, area, timing, thermal, security, and Linux.**
  None are modeled or claimed. No custom ISA encoding or final NUL-XE
  instruction encoding is defined (`models/README.md`).

## Reproduction

From the repository root, with `python3` available:

```sh
make models-test
make models-sweep
```

Equivalent direct commands:

```sh
python3 -m unittest discover -s models -p "test_*.py" -v
python3 -m models.nulp.sweep
```

On the current Windows host, where `python3` and the WSL service are
unavailable:

```powershell
python -m unittest discover -s models -p "test_*.py" -v
python -m models.nulp.sweep
```
