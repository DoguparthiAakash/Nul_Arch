# Phase 2a specification findings

**Evidence label: Modeled (Phase 2a, pre-approval, DR-23).**

Revision 1.0, 2026-12-05.

Status: Stage 6 spec-defect review. These findings are a read-only review of the
Phase 1 normative documents against the executable models. No Phase 1 document
was edited. A finding is not a specification change and does not close a
consistency-report item by itself.

## Scope and method

Reviewed inputs:

- [`NUL_XE_SPEC.md`](../docs/specifications/NUL_XE_SPEC.md)
- [`NXD1_SPEC.md`](../docs/architecture/NXD1_SPEC.md)
- [`DATAFLOW_ARCHITECTURE.md`](../docs/architecture/DATAFLOW_ARCHITECTURE.md)
- [`POWER_SPEC.md`](../docs/specifications/POWER_SPEC.md)
- [`POWER_ARCHITECTURE.md`](../docs/architecture/POWER_ARCHITECTURE.md)
- [`NUL_X_PRODUCT_ARCHITECTURE.md`](../docs/architecture/NUL_X_PRODUCT_ARCHITECTURE.md)

Method:

1. Read each normative statement used by a model `SPEC:` comment.
2. Compare the statement with the model behavior and tests.
3. Record contradictions, undefined status values, missing fields, and
   ambiguous scope as findings.
4. Separately record model choices for unspecified behavior in
   [`SPEC_GAPS.md`](SPEC_GAPS.md).
5. Fix only model defects that contradict an unambiguous normative statement;
   record every such correction in [`PROGRESS.md`](PROGRESS.md).

Severity:

- **High**: a conforming implementation cannot satisfy the text as written, or a
  required field/status is missing.
- **Medium**: two or more plausible readings change validation, completion, or
  ordering behavior.
- **Low**: naming, editorial, or non-normative ambiguity.

## Summary

| ID | Severity | Area | Finding | Model handling |
| --- | --- | --- | --- | --- |
| SF-1 | High | NUL-XE status | `BAD_CONFIG` is required for a descriptor rejection but absent from §6.1 | `BAD_LENGTH` (`GAP-53`) |
| SF-2 | High | NUL-XE validation | Reserved-field behavior is ignore vs `BAD_VERSION` | Corrected to `BAD_VERSION`; `GAP-49` |
| SF-3 | Medium | NUL-XE status | Unknown class/opcode is `BAD_*` vs `NOT_SUPPORTED` | Follows §4.4 |
| SF-4 | Medium | NUL-XE validation | `completion_slot` is ignored vs must be zero | Rejects non-zero (`GAP-60`) |
| SF-5 | Medium | NUL-XE validation | “Field not listed” scope is undefined | Applies to data fields only |
| SF-6 | Medium | NUL-XE security | Window privileged/secure permission bits are undefined | Only R/W/X checked |
| SF-7 | Low | NUL-XE state | `ERROR_STALLED` is not a defined state or bit name | Uses `STATE_STALLED` |
| SF-8 | Low | NUL-XE timeout | `deadline_ms` “missing it” has no clear antecedent | Watchdog + deadline |
| SF-9 | Low | NUL-XE fences | `fence_flags` bit values are undefined | Low four bits accepted |
| SF-10 | Medium | NUL-XE synchronization | `NSY BARRIER` release semantics are undefined | Completes immediately |
| SF-11 | High | NUL-D completion | §6.2 requires a fault code but the record has no field | Fault code kept in memory |
| SF-12 | High | NUL-D completion | Graph completion `status` has no numeric enum | Reuses NUL-XE codes |
| SF-13 | High | NUL-D precision | Node `precision` has no enum and no INT32 code | 2=s8, 6=s32 (`GAP-39`) |
| SF-14 | Medium | NUL-D resources | “Output-buffer capacity” is required but undefined | No separate accounting |
| SF-15 | Medium | NUL-D ranges | Unknown range “marked exclusive” is contradictory | No-range nodes serialize |
| SF-16 | Medium | NUL-D isolation | “Node's engine mask” is not a node field | Maps engine class |
| SF-17 | Low | NUL-D completion | `error_node` is 16 bits while `node_id` is 32 bits | Truncates on write |
| SF-18 | High | NXD-1 subset | NUL-XE and NXD-1 documents list different opcode subsets | Corrected to NXD1_SPEC §8 |
| SF-19 | Medium | NUL-XE dependencies | Forward dependency references have no stated disposition | Rejects unknown IDs (`GAP-76`) |

Totals: 19 findings — 6 High, 9 Medium, 4 Low. No finding is a performance,
power, area, thermal, security, or Linux result.

## NUL-XE findings

### SF-1: `BAD_CONFIG` has no completion status code

**Documents:** `NUL_XE_SPEC.md` §4.3, §6.1, §5.7.2.

§4.3 says a descriptor with both `NO_COMPLETION` and `COMPLETION_IRQ` is
“rejected with `BAD_CONFIG`.” §6.1 lists completion statuses 0-14 and does not
include `BAD_CONFIG`; `BAD_CONFIG` exists only as bit 0 of the per-context
`ERROR_STATUS` register (§5.7.2).

**Impact:** a command processor cannot write the status §4.3 names. The model
returns `BAD_LENGTH` (`GAP-53`). That is a model choice, not a conforming
encoding.

**Recommendation:** add `BAD_CONFIG` to the §6.1 completion status enum, or
change §4.3 to an existing completion status and state that the descriptor error
is also reflected in `ERROR_STATUS`.

### SF-2: Reserved-field behavior is ignore vs `BAD_VERSION`

**Documents:** `NUL_XE_SPEC.md` §4.1, §10, §12 step 10.

§4.1 says reserved fields are written zero and “readers ignore unless
specified.” §10 says “Reserved bits must be zero; a non-zero reserved field
returns `BAD_VERSION` in v1.0.” §12 step 10 lists reserved bits without a
status.

**Impact:** the three statements do not define one behavior. The Stage 3 model
returned `BAD_LENGTH` (`GAP-49`). Stage 6 corrected reserved descriptor flag bits
and reserved bytes 0x66-0x67/0x7F to `BAD_VERSION`, following the explicit §10
rule, and updated the tests. Out-of-range non-reserved enum fields remain
`BAD_LENGTH`.

**Recommendation:** state one rule in §4.1 and §12 and align §10; specify which
reserved fields are ignored and which are rejected.

### SF-3: Unknown class/opcode status is inconsistent

**Documents:** `NUL_XE_SPEC.md` §4.4, §6.1, §10.

§4.4 says an opcode not listed returns `BAD_OPCODE`; an opcode listed but not
implemented by the target returns `NOT_SUPPORTED`. §10 says “Unknown
classes/opcodes return `NOT_SUPPORTED`.”

**Impact:** “unknown” can mean malformed or unimplemented. The model follows
§4.4: unknown class → `BAD_CLASS`, unknown opcode → `BAD_OPCODE`, valid but
unimplemented → `NOT_SUPPORTED`.

**Recommendation:** replace “unknown” in §10 with “valid but not implemented,”
or make §4.4 and §10 use the same status.

### SF-4: `completion_slot` is both ignored and mandatory-zero

**Documents:** `NUL_XE_SPEC.md` §4.2, §12 step 9.

§4.2 describes `completion_slot` as “Ignored in v1.0; write zero.” §12 step 9
says “`completion_slot` must be zero in v1.0,” but assigns no rejection status.

**Impact:** an implementation may ignore a non-zero value or reject it. The model
rejects non-zero with `BAD_LENGTH` (`GAP-60`).

**Recommendation:** choose one rule. If non-zero is rejected, assign a status.

### SF-5: “Field not listed” does not define its scope

**Documents:** `NUL_XE_SPEC.md` §4.8.

§4.8 says “A field not listed for an opcode must be zero unless this
specification says otherwise.” The table lists opcode-specific data fields, but
not common fields such as `descriptor_id`, `sequence`, `flags`, `priority`,
`qos`, `security_domain`, `energy_budget_uJ`, `deadline_ms`, `power_hint`, and
`dvfs_class`.

**Impact:** a literal reading would require zero in common fields that other
sections require to be populated. The model applies the rule to unused data
fields (addresses, dimensions, strides, element/precision/layout/rank/reduction/
activation) only.

**Recommendation:** define “unused field” as the opcode-specific data fields and
state that common fields are always governed by their own rules.

### SF-6: Window privileged/secure permission evaluation is undefined

**Documents:** `NUL_XE_SPEC.md` §7.1, §12 step 6.

§7.1 defines window permission bits 3 (privileged) and 4 (secure). §12 step 6
checks descriptor privilege against context privilege and requires the security
domain to match. No section says how the window `privileged` and `secure` bits
are evaluated against the descriptor or context.

**Impact:** the model checks only read/write/execute window bits and applies the
descriptor/context privilege and security checks separately. A conforming
implementation could require both checks or only one.

**Recommendation:** define the window permission predicate, including the
privilege level and security domain that satisfy bits 3 and 4.

### SF-7: `ERROR_STALLED` is not a defined state or bit name

**Documents:** `NUL_XE_SPEC.md` §5.5, §5.7.2, §5.7.3.

§5.5 says a CQ-full condition past the context timeout makes the context enter
`ERROR_STALLED`. §5.7.2 defines `STATUS` state 3 as “stalled” and
`ERROR_STATUS` bit 9 as “stalled”; neither is named `ERROR_STALLED`.

**Impact:** naming only. The model sets the stalled state and the bit-9 error.

**Recommendation:** use one name consistently.

### SF-8: `deadline_ms` “missing it” is ambiguous

**Documents:** `NUL_XE_SPEC.md` §8.2.

§8.2 says “`deadline_ms` is a per-descriptor hint; missing it produces `TIMEOUT`
only if the context watchdog is enabled and the descriptor has not completed.”
“Missing it” can mean missing the deadline or missing the `deadline_ms` field.

**Impact:** the model enforces a non-zero `deadline_ms` only when
`TIMEOUT_MS > 0`, using the smaller of the context timeout and the deadline from
acceptance.

**Recommendation:** rewrite as “missing the deadline” and state the time origin
(acceptance or dispatch).

### SF-9: `fence_flags` bit values are undefined

**Documents:** `NUL_XE_SPEC.md` §4.2, §4.8.

`fence_flags` is an 8-bit field at 0x76. NMT FENCE and NSY FENCE use it, but no
bit assignment (device/memory/acquire/release ordering) is given.

**Impact:** the model accepts the low four bits and ignores ordering semantics
because descriptor execution is atomic. A conforming implementation has no
normative bit map.

**Recommendation:** define the `fence_flags` bits and their ordering rules.

### SF-10: `NSY BARRIER` release semantics are undefined

**Documents:** `NUL_XE_SPEC.md` §4.8, §8.3.

§4.8 gives `dim0` = barrier ID and `dim1` = participant count. It does not
define when a barrier releases, how participants are counted, whether the
operation blocks, or what memory ordering it provides.

**Impact:** the model completes the descriptor immediately after validation.
That is deterministic but not a barrier implementation.

**Recommendation:** define barrier state, arrival/release, timeout, and
memory-ordering semantics, or mark the opcode unsupported for v1.0.

## NUL-D findings

### SF-11: A required fault code has no field in the completion record

**Documents:** `DATAFLOW_ARCHITECTURE.md` §6.1, §6.2.

§6.2 says a node fault writes a completion record with `status=FAULT`,
`error_node`, “and the fault code.” The 32-byte record in §6.1 has
`graph_id`, `status`, `error_node`, `completed_nodes`, `total_nodes`, `cycles`,
`energy_uJ`, and a 32-bit reserved field. There is no `fault_code` field.

**Impact:** the model cannot serialize the required fault code; it keeps the
fault code in the in-memory fault list and writes `error_node` only (`GAP-22`).

**Recommendation:** add a fault-code field (for example, use the reserved word)
or remove the requirement from §6.2.

### SF-12: Graph completion `status` has no numeric enum

**Documents:** `DATAFLOW_ARCHITECTURE.md` §6.1, §6.2; `NUL_XE_SPEC.md` §6.1,
§6.2.

§6.1 defines a 16-bit `status` without values. §6.2 uses symbolic names such as
`FAULT`. `NUL_XE_SPEC.md` §6.1 defines a different 0-14 descriptor status enum,
and §6.2 defines graph query states 0-5 (`unknown`, `admitted`, `running`,
`complete`, `faulted`, `canceled`).

**Impact:** the model writes NUL-XE completion codes `0` (OK), `10` (CANCELED),
and `11` (FAULT) into the graph completion `status`. That is not specified and
does not match the query-state enum.

**Recommendation:** define the graph completion status enum explicitly and state
whether it is shared with the descriptor completion enum.

### SF-13: Node `precision` has no enum and no INT32 code

**Documents:** `DATAFLOW_ARCHITECTURE.md` §3.2, §3.5;
`NUL_XE_SPEC.md` §4.5.

DATAFLOW defines an 8-bit node `precision` field but no values. §3.5 says NXD-1
supports INT8 and INT32. The NUL-XE `precision` table has int4, int8, int16,
fp16, bf16, fp32, fp64 — no int32. The two `precision` fields are also not tied
together.

**Impact:** the model maps DATAFLOW precision `2` to s8 and `6` to s32 by
analogy with the NUL-XE table (`GAP-39`). A different compiler could use
different values.

**Recommendation:** define the node precision enum, add INT32, and state whether
it shares encoding with the descriptor `precision` field.

### SF-14: Output-buffer capacity is required but undefined

**Documents:** `DATAFLOW_ARCHITECTURE.md` §4.1 step 5, §6.4.

Admission must reserve “token and output-buffer capacity,” and §6.4 says
“Output-buffer exhaustion blocks the producing node.” No output-buffer object,
size, allocation rule, or accounting unit is defined.

**Impact:** the model enforces the token pool and per-edge `buffer_depth` but has
no separate output-buffer capacity, so it cannot implement either statement.

**Recommendation:** define the output buffer (per node, per port, or per graph),
its capacity, and how admission reserves it.

### SF-15: Unknown-range exclusivity is contradictory

**Documents:** `DATAFLOW_ARCHITECTURE.md` §5.1.

§5.1 says a node with no config block has no declared ranges and conflicts with
every memory node unless it is a pure compute node. It then says an unknown
range conflicts with all memory nodes “unless it is marked exclusive.” But
“exclusive” is bit 2 of a 16-byte range record; a node with unknown ranges has
no range record to mark.

**Impact:** the model treats a no-range memory node as an unknown-range conflict
and rejects any overlap with an exclusive range (`GAP-25`, `GAP-31`). The
“unless marked exclusive” exception cannot be applied as written.

**Recommendation:** move exclusivity to a node flag, or remove the exception for
unknown ranges.

### SF-16: “A node's engine mask” is not a node field

**Documents:** `DATAFLOW_ARCHITECTURE.md` §8, §3.2;
`NUL_XE_SPEC.md` §4.2, §4.6.

§8 says “A node's engine mask is the intersection of the descriptor mask and the
context's allowed mask.” The node record has `engine_class` (8 bits), not an
engine mask. The descriptor has `engine_mask`; the context has `ENGINE_MASK`.

**Impact:** the model maps `engine_class` values to engine-mask bits and
enforces the descriptor mask against the context mask. The sentence cannot be
applied literally to a node record.

**Recommendation:** rewrite §8 to say the descriptor's engine mask is
intersected with the context mask, and separately define how `engine_class`
constrains dispatch.

### SF-17: `error_node` width and semantics are undefined

**Documents:** `DATAFLOW_ARCHITECTURE.md` §3.2, §6.1.

`node_id` is 32 bits; `error_node` is 16 bits. The record does not say whether
`error_node` is a `node_id` or an index. NXD-1's 96-node limit and the product
target's 4096-node limit both fit in 16 bits, but the field will truncate a full
32-bit `node_id`.

**Impact:** the model writes `node_id` truncated to 16 bits.

**Recommendation:** define `error_node` as an index in `[0, node_count)` or
widen it to 32 bits.

## Cross-document finding

### SF-18: NXD-1 NUL-XE opcode subsets disagree

**Documents:** `NUL_XE_SPEC.md` §4.4, §4.8; `NXD1_SPEC.md` §8.

`NUL_XE_SPEC.md` §4.4 says NXD-1 implements NMT, NDP, NSY, NDB, and the NPR
energy-query subset, and §4.8 defines field usage for every opcode in those
classes. `NXD1_SPEC.md` §8 gives a narrower exact subset:

| Class | `NUL_XE_SPEC.md` §4.4 (class-level) | `NXD1_SPEC.md` §8 (exact) |
| --- | --- | --- |
| NMT | all four opcodes | COPY, FILL, FENCE |
| NDP | all four opcodes | LAUNCH, CANCEL, QUERY |
| NSY | all five opcodes | FENCE, BARRIER, EVENT_SIGNAL |
| NDB | all three opcodes | MARKER, TIMESTAMP |
| NPR | energy-query subset | QUERY_ENERGY |

**Impact:** Stage 3 implemented NDP SIGNAL and NMT PREFETCH from §4.4 but left
NDB COUNTER_READ and NSY SEM_POST/SEM_WAIT unsupported. That hybrid matched
neither document. Stage 6 corrected the model to the exact `NXD1_SPEC.md` §8
subset; NDP SIGNAL and NMT PREFETCH now return `NOT_SUPPORTED`. The fuzz
generator and tests were updated.

**Recommendation:** state that `NXD1_SPEC.md` §8 is the authoritative NXD-1
opcode subset, or expand it to the full §4.4 set. Keep the two documents in
sync.

### SF-19: Forward dependency references have no stated disposition

**Documents:** `NUL_XE_SPEC.md` §4.7, §12 step 8.

§4.7 says dependencies refer to descriptors in the same context and requires
the command processor to detect duplicate in-flight IDs and dependency cycles.
It does not say whether a dependency ID that has not been submitted yet is a
valid forward reference, an error, or a reference that remains unresolved. §12
step 8 checks "dependency existence" without defining the time window in which
the dependency must exist.

**Impact:** the model rejects a dependency that is neither in the context
descriptor index nor in the current submission batch with `BAD_DEPENDENCY`
(`GAP-76`). A descriptor cannot name a future descriptor. An implementation
that allows pending IDs, or that resolves them at dispatch time, would accept
some descriptors the model rejects.

**Recommendation:** state whether dependencies must name already-accepted
descriptors, or define a pending-dependency mechanism and its timeout/error
behavior.

## Model limitations observed during the review

These are model coverage limitations, not contradictions in the normative text.
They are listed here so the Stage 7 coverage map can show what the executable
models do not answer.

- **NUL-XE dispatch aging.** `NUL_XE_SPEC.md` §8.3 requires fixed priority with
  round-robin aging within a priority. The model orders by priority and then
  acceptance order (`GAP-75`). Because it dispatches every eligible descriptor
  in one `step()` and has no per-tick descriptor service limit, aging has no
  observable effect in the current model. If descriptor-level capacity is
  added later, round-robin state must be added with it.
- **NUL-P load/store queues and pipeline depth.**
  `NUL_X_PRODUCT_ARCHITECTURE.md` §7 gives a 10-12 stage P0 front-to-retire
  assumption (U-21) and §8 gives initial P0 load/store queue sizes of 32/24 as
  sweep parameters. `NulP` parameterizes width, ROB, issue width, functional-unit
  counts, and relative latencies, but has no load-queue or store-queue capacity
  and no pipeline-depth parameter (`GAP-77`). It therefore cannot show LSQ-full
  or pipeline-depth sensitivity.

## Findings that are not defects

The following were checked and found consistent enough for the model to rely on:

- NUL-XE queue entry sizes, alignment, index wrap, and SQ/CQ ownership rules.
- NUL-XE descriptor field offsets, widths, and little-endian packing.
- NUL-XE completion record size and field layout, except the status/fault-code
  issues above.
- NUL-XE context/window high-word rules, 4 KiB alignment, and NXD-1 32-bit
  address limit.
- NUL-D graph header, node, edge, and token record sizes and field offsets.
- NUL-D NXD-1 admission limits (96 nodes, 192 edges, 192 tokens).
- NUL-D edge buffer-depth capacity and token-pool accounting.
- NUL-D `SIDE_EFFECT`/`NO_CANCEL`/`IDEMPOTENT` flag constraints.
- NUL-D memory-range conservative serialization and exclusive-range rejection.
- NXD-1 engine mask `0x24` and four-context/16-entry queue baseline.
- Power/energy evidence boundary: no calibrated NUL-XE/NUL-D/NUL-P energy
  value exists; model energy and power outputs are zero.

## Relationship to the gap log

Findings describe defects in the normative documents. Gaps describe behavior
the documents leave unspecified and the deterministic choice the model makes.
The mapping is:

| Finding | Related gap(s) | Gap status |
| --- | --- | --- |
| SF-1 | `GAP-41`, `GAP-53` | Open; `BAD_CONFIG` is not a completion status |
| SF-2 | `GAP-49` | Model corrected to `BAD_VERSION`; gap updated |
| SF-3 | — | Model follows §4.4 |
| SF-4 | `GAP-60` | Open |
| SF-5 | `GAP-14` | Open |
| SF-6 | — | Model uses descriptor/context checks |
| SF-7 | `GAP-12` | Open; naming only |
| SF-8 | `GAP-11`, `GAP-46` | Open |
| SF-9 | — | Model ignores ordering |
| SF-10 | — | Model completes immediately |
| SF-11 | `GAP-22` | Open |
| SF-12 | `GAP-18`, `GAP-57` | Open |
| SF-13 | `GAP-27`, `GAP-39` | Open |
| SF-14 | — | No output-buffer model |
| SF-15 | `GAP-25`, `GAP-31` | Open |
| SF-16 | `GAP-23` | Open |
| SF-17 | — | Truncation only above 65535 nodes |
| SF-18 | `GAP-44` | Model corrected to `NXD1_SPEC.md` §8; gap updated |
| SF-19 | `GAP-76` | Open; model rejects unknown dependency IDs |

## Model corrections made in Stage 6

1. **Dependency eligibility:** `NulXe._dependencies_ready` now requires the
   dependency's `DescriptorState.completed` flag before dispatch, not merely an
   accepted state with status `OK`. This fixes a higher-priority dependent
   executing before a slower prerequisite. Regression test:
   `test_dependency_waits_for_completion`.
2. **Reserved descriptor fields:** reserved flag bits and reserved bytes now
   return `BAD_VERSION` per §10, not `BAD_LENGTH`. Tests updated:
   `test_reserved_flag_bits_rejected`,
   `test_reserved_descriptor_byte_66_rejected`,
   `test_reserved_descriptor_byte_7f_rejected`.
3. **NXD-1 opcode subset:** NDP SIGNAL and NMT PREFETCH are now
   `NOT_SUPPORTED`, matching `NXD1_SPEC.md` §8. Tests updated:
   `test_ndp_signal_not_supported`, `test_nmt_prefetch_not_supported`, and the
   unsupported-opcode table. The fuzz generator no longer emits them.
4. **NUL-P fence readiness:** a fence now treats an older memory operation with
   `done_cycle < 0` as not complete. Regression test:
   `test_fence_does_not_issue_before_blocked_load`.

No test assertion was weakened. The full suite result is recorded in
[`PROGRESS.md`](PROGRESS.md).
