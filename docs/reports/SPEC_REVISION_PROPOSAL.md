# Phase 2a specification revision proposal

**Evidence label: Modeled (Phase 2a, pre-approval, DR-23).**

Status: **proposal only. Not approved. No Phase 1 document was edited.**

This document proposes exact replacement text for every High and Medium finding
in [`models/SPEC_FINDINGS.md`](../../models/SPEC_FINDINGS.md). It is review input
for the specification owners. It is not a decision record and does not change
the executable models. The model-impact column is a forecast of the work that
would follow owner approval.

The four Low findings (SF-7, SF-8, SF-9, SF-17) are listed in the appendix but
are not proposed for this revision because they are naming or editorial issues.

## Disposition summary

| Finding | Severity | Proposal | Model change if adopted |
| --- | --- | --- | --- |
| SF-1 | High | Add completion status `BAD_CONFIG = 15`; keep 13 reserved | Needs change |
| SF-2 | High | One reserved-field rule: reject non-zero with `BAD_VERSION` | None (model already matches) |
| SF-3 | Medium | Clarify malformed versus unimplemented class/opcode | None |
| SF-4 | Medium | `completion_slot` must be zero; non-zero `BAD_LENGTH` | None |
| SF-5 | Medium | Define “unused field” as opcode-specific data fields | None |
| SF-6 | Medium | Define window privileged/secure predicates | Needs change |
| SF-10 | Medium | Define `NSY BARRIER` release and ordering rules | Tests only |
| SF-11 | High | Use the 32-bit reserved word for `fault_code`; define layout | Needs change |
| SF-12 | High | Define graph completion status as the shared completion enum | Needs small change |
| SF-13 | High | Add int32 precision code and share the enum | Needs change |
| SF-14 | Medium | Define the output buffer as the per-edge token slots | None |
| SF-15 | Medium | Remove the undefined “unknown range marked exclusive” exception | None |
| SF-16 | Medium | Rewrite the engine-mask sentence around descriptor/context masks | None |
| SF-18 | High | Make `NXD1_SPEC.md` §8 the authoritative NXD-1 subset | None (model already matches) |
| SF-19 | Medium | Reject dependency IDs not already accepted or in the same batch | None |

“None” means the current model already implements the proposed rule. It does
not mean the finding is closed; closure requires the owner’s specification
change.

---

## SF-1 (High): add `BAD_CONFIG` as a completion status

**File and section:** `docs/specifications/NUL_XE_SPEC.md` §4.3 and §6.1.

**Quoted current text:**

> `NO_COMPLETION` is not allowed for errors; an error always produces a fault
> record. `NO_COMPLETION` and `COMPLETION_IRQ` must not be set together; a
> descriptor with both is rejected with `BAD_CONFIG`.
>
> | Code | Name | Meaning |
> | ---: | --- | --- |
> | 0 | `OK` | Completed successfully |
> | 1 | `BAD_VERSION` | Unsupported major or minor version |
> | 2 | `BAD_CLASS` | Unknown class |
> | 3 | `BAD_OPCODE` | Unknown opcode for the class |
> | 4 | `BAD_LENGTH` | Descriptor length or dimensions invalid |
> | 5 | `BAD_ADDRESS` | Address outside the context window or misaligned |
> | 6 | `BAD_PERMISSION` | Permission, privilege, or engine mask violation |
> | 7 | `BAD_DEPENDENCY` | Missing, cyclic, or cross-context dependency |
> | 8 | `NO_RESOURCE` | No engine, buffer, or internal work-queue capacity; SQ/CQ full is reported in `ERROR_STATUS`, not here |
> | 9 | `TIMEOUT` | Deadline or watchdog expired |
> | 10 | `CANCELED` | Canceled by software or context teardown |
> | 11 | `FAULT` | Engine fault; `fault_code` carries detail |
> | 12 | `NOT_SUPPORTED` | Class, opcode, or precision not implemented |
> | 13 | reserved | Former `QUEUE_FULL`; never appears in a completion record |
> | 14 | `INTERNAL` | Internal consistency error |

**Proposed text (replacement for the §6.1 table):**

> | Code | Name | Meaning |
> | ---: | --- | --- |
> | 0 | `OK` | Completed successfully |
> | 1 | `BAD_VERSION` | Unsupported major or minor version |
> | 2 | `BAD_CLASS` | Unknown class |
> | 3 | `BAD_OPCODE` | Unknown opcode for the class |
> | 4 | `BAD_LENGTH` | Descriptor length or dimensions invalid |
> | 5 | `BAD_ADDRESS` | Address outside the context window or misaligned |
> | 6 | `BAD_PERMISSION` | Permission, privilege, or engine mask violation |
> | 7 | `BAD_DEPENDENCY` | Missing, cyclic, or cross-context dependency |
> | 8 | `NO_RESOURCE` | No engine, buffer, or internal work-queue capacity; SQ/CQ full is reported in `ERROR_STATUS`, not here |
> | 9 | `TIMEOUT` | Deadline or watchdog expired |
> | 10 | `CANCELED` | Canceled by software or context teardown |
> | 11 | `FAULT` | Engine fault; `fault_code` carries detail |
> | 12 | `NOT_SUPPORTED` | Class, opcode, or precision not implemented |
> | 13 | reserved | Former `QUEUE_FULL`; never appears in a completion record |
> | 14 | `INTERNAL` | Internal consistency error |
> | 15 | `BAD_CONFIG` | Descriptor configuration conflict or invalid configuration; also sets `ERROR_STATUS.BAD_CONFIG` |
>
> Codes 0-15 are defined. Code 13 remains reserved and must never appear in a
> completion record. `BAD_CONFIG` is a descriptor completion status; the same
> condition is also reported by `ERROR_STATUS.BAD_CONFIG` bit 0.

**Proposed text (addition after the §4.3 paragraph):**

> A descriptor rejected with `BAD_CONFIG` is not dispatched. The command
> processor writes a completion record with status `BAD_CONFIG` and sets the
> context `ERROR_STATUS.BAD_CONFIG` bit.

**Why this design:** `BAD_CONFIG` is already named as the required rejection for
the flag conflict, and `ERROR_STATUS` already has a bit for it. Using completion
code 15 preserves every existing status value, keeps code 13 reserved as the
current document promises, and avoids redefining code 14 (`INTERNAL`). It gives
software one observable completion status instead of the model’s current
`BAD_LENGTH` choice.

**Model/test change if adopted:** `models/common/nulcommon.py` adds
`BAD_CONFIG = 15` and the status name. `NulXe._validate_descriptor` returns
`BAD_CONFIG` for `NO_COMPLETION|COMPLETION_IRQ` and `_status_error_bit` maps it
to `ERR_BAD_CONFIG`. Update `test_no_completion_with_completion_irq_rejected`,
`KNOWN_STATUSES`, and the completion round-trip/status tables.

---

## SF-2 (High): one reserved-field rule

**File and section:** `docs/specifications/NUL_XE_SPEC.md` §4.1, §10, and §12
step 10.

**Quoted current text:**

> - Reserved fields: write zero; readers ignore unless specified.
>
> A future extension must use a new class or opcode, not a reinterpretation of
> an existing field.
> - Reserved bits must be zero; a non-zero reserved field returns
>   `BAD_VERSION` in v1.0.
>
> 10. reserved bits.

**Proposed text (replacement for the §4.1 bullet):**

> - Reserved fields and reserved flag bits: software writes zero. In v1.0, a
>   non-zero reserved field or reserved flag bit is rejected with
>   `BAD_VERSION`. This applies to descriptor bytes `0x66`-`0x67` and `0x7F` and
>   to flag bits 8-15. The descriptor is not dispatched. Reserved fields are not
>   ignored in v1.0.

**Proposed text (replacement for §12 step 10):**

> 10. reserved bits and reserved fields; a non-zero value returns
>     `BAD_VERSION`.

**Proposed text (addition after §10’s reserved-fields bullet):**

> The reserved-field rule is the same in §4.1, §10, and §12. Non-reserved enum
> fields whose values are outside the defined range are format errors and return
> `BAD_LENGTH`, not `BAD_VERSION`.

**Why this design:** the current §4.1 ignore rule and §10 reject rule cannot both
be implemented. Rejecting is the conservative, fail-closed choice and is already
the Stage 6 model behavior. The added sentence prevents the opposite mistake:
treating an out-of-range non-reserved enum as a reserved field.

**Model/test change if adopted:** none in behavior;
`test_reserved_flag_bits_rejected`,
`test_reserved_descriptor_byte_66_rejected`, and
`test_reserved_descriptor_byte_7f_rejected` already expect `BAD_VERSION`.

---

## SF-3 (Medium): distinguish malformed from unimplemented opcodes

**File and section:** `docs/specifications/NUL_XE_SPEC.md` §4.4 and §10.

**Quoted current text:**

> Opcodes not listed return `BAD_OPCODE`. Opcodes listed but not implemented by
> the target return `NOT_SUPPORTED`.
>
> - Unknown classes/opcodes return `NOT_SUPPORTED`.

**Proposed text (replacement for the §10 bullet):**

> - A class or opcode that is not listed in §4.4 is malformed and returns
>   `BAD_CLASS` or `BAD_OPCODE`. A listed class or opcode that is valid but not
>   implemented by the target returns `NOT_SUPPORTED`.

**Why this design:** §4.4 already defines the precise split. Replacing the
ambiguous word “unknown” in §10 makes the two sections agree without changing
the model’s classification of valid but unimplemented operations.

**Model/test change if adopted:** none. `test_unknown_class_rejected`,
`test_unknown_opcode_rejected`, and
`test_unsupported_opcodes_return_not_supported` already cover the split.

---

## SF-4 (Medium): make non-zero `completion_slot` a defined error

**File and section:** `docs/specifications/NUL_XE_SPEC.md` §4.2, §12 step 9,
and §14.

**Quoted current text:**

> | `0x1E` | 16 | `completion_slot` | Ignored in v1.0; write zero |
>
> 9. queue slot; `completion_slot` must be zero in v1.0,
>
> - `completion_slot` is ignored in v1.0 and may be removed in a later revision.

**Proposed text (replacement for the field-layout row):**

> | `0x1E` | 16 | `completion_slot` | Reserved in v1.0; must be zero. Non-zero returns `BAD_LENGTH` |

**Proposed text (replacement for §12 step 9):**

> 9. queue slot; `completion_slot` must be zero in v1.0. A non-zero value
>    returns `BAD_LENGTH`.

**Proposed text (replacement for the §14 bullet):**

> - `completion_slot` is reserved in v1.0 and may be removed in a later
>   revision; it is not an alternate completion-queue index.

**Why this design:** “ignored” and “must be zero” are different validation
contracts. The model already rejects non-zero with `BAD_LENGTH`, which is
fail-closed and consistent with a malformed reserved field. Making §4.2 and §12
say that removes the conflict. Raising a later revision can still remove the
field.

**Model/test change if adopted:** none.
`test_completion_slot_must_be_zero` already expects `BAD_LENGTH`.

---

## SF-5 (Medium): define the scope of “field not listed”

**File and section:** `docs/specifications/NUL_XE_SPEC.md` §4.8.

**Quoted current text:**

> The following field usage is normative for v1.0. A field not listed for an
> opcode must be zero unless this specification says otherwise. All addresses
> are validated against the context windows before dispatch.

**Proposed text (replacement for that paragraph):**

> The following field usage is normative for v1.0. For this rule, “a field not
> listed” means only the opcode-specific data fields in the table below:
> addresses, dimensions, strides, `elem_type`, `precision`, `layout`, `rank`,
> `reduction`, and `activation`. The common fields (`version_major`,
> `version_minor`, `class`, `opcode`, `flags`, `descriptor_len`,
> `descriptor_id`, `context_id`, `graph_id`, `stream_id`, `priority`, `qos`,
> `sequence`, `completion_slot`, `dep_list_addr`, `dep_count`, `engine_mask`,
> `fence_flags`, `security_domain`, `energy_budget_uJ`, `deadline_ms`,
> `power_hint`, `dvfs_class`, and `privilege`) are governed by their own rules
> and are not required to be zero merely because the opcode does not use them.
> All addresses are validated against the context windows before dispatch.

**Why this design:** a literal reading of the current sentence would require
`descriptor_id`, `sequence`, `flags`, and other common fields to be zero, which
contradicts every valid descriptor. Defining “unused” as the opcode-specific
data fields preserves the zeroing rule without breaking common fields.

**Model/test change if adopted:** none.
`_check_unused_fields` already applies the rule to addresses, dimensions,
strides, and the listed scalar data fields.

---

## SF-6 (Medium): define window privileged and secure predicates

**File and section:** `docs/specifications/NUL_XE_SPEC.md` §7.1 and §12 step 6.

**Quoted current text:**

> - permissions: read (bit 0), write (bit 1), execute (bit 2), privileged
>   (bit 3), secure (bit 4),
>
> 6. permissions, privilege, and security domain; descriptor privilege must not
>    exceed the context privilege, and the security domain must match,

**Proposed text (addition after the §7.1 bullet list):**

> Window permission bits 3 and 4 are additional constraints on a window:
>
> - Bit 3 (`privileged`) requires the descriptor `privilege` field to be 1, 2,
>   or 3 and the context `PRIVILEGE` to be greater than or equal to the
>   descriptor privilege. A descriptor with privilege 0 (U) cannot use a
>   privileged window.
> - Bit 4 (`secure`) requires the descriptor `FLAG_SECURE` bit and a secure
>   context. For v1.0, a secure context is one with `PRIVILEGE = 3` or a
>   non-zero `SEC_DOMAIN`; context 0 is firmware and is secure.
> - A window that sets both bits requires both predicates.
> - The read, write, and execute bits must still match the access. Failure of
>   any window predicate returns `BAD_PERMISSION`.
>
> The predicate is evaluated for the window that contains the whole access
> range. A range that spans windows is rejected even if each part would be
> allowed by a different window.

**Why this design:** the bits are currently named but not evaluated, so a
conforming implementation has two incompatible choices. The proposal makes them
additional constraints rather than independent permission bits, because the
descriptor/context privilege and security checks already exist in §12. It also
defines the secure-context marker that the current document leaves implicit.

**Model/test change if adopted:** `models/common/nulcommon.py` needs a
window-predicate helper; `Context.check_range`, `NulXe._contains`, and
`NulXe._permits` need to pass privilege/secure context into it. New tests:
`test_window_privileged_bit_rejects_u_descriptor`,
`test_window_privileged_bit_requires_context_privilege`,
`test_window_secure_bit_requires_secure_descriptor`, and
`test_window_secure_bit_requires_secure_context`.

---

## SF-10 (Medium): define `NSY BARRIER` release semantics

**File and section:** `docs/specifications/NUL_XE_SPEC.md` §4.8 and §8.3.

**Quoted current text:**

> | NSY BARRIER | `dim0` = barrier ID; `dim1` = participant count |

**Correction note:** the finding summary says the model completes the barrier
immediately. That summary sentence is inaccurate:
`NulXe._barrier_arrive` already queues arrivals and releases all waiters when
`dim1` is reached. The normative defect is the missing release, timeout, and
memory-ordering text.

**Proposed text (addition after the §4.8 class table):**

> `NSY BARRIER` uses `dim0` as a per-context barrier identifier and `dim1` as
> the participant count. The first arrival creates the barrier. Each subsequent
> descriptor with the same barrier ID and count joins it and remains pending.
> When the number of pending arrivals reaches `dim1`, all participants complete
> with `OK` and the barrier is removed. A descriptor that arrives with the same
> barrier ID but a different `dim1` completes with `BAD_DEPENDENCY` and does not
> join the barrier. A barrier that never reaches its count remains pending until
> the context timeout or cancellation; timeout produces `TIMEOUT` for the
> waiting descriptors. `NSY BARRIER` itself provides no memory ordering beyond
> completion observation; software must use `NSY FENCE` for memory ordering.

**Why this design:** the release is deterministic and does not require a new
field, matches the current model’s queue-and-release behavior, and defines the
two behaviors the current text leaves open: count mismatch and timeout. It also
prevents software from assuming the barrier is a memory fence.

**Model/test change if adopted:** `_barrier_arrive` already implements the
count/release rule. Add a timeout test and a count-mismatch test; existing
`test_nsy_barrier_releases_all_waiters` and
`test_run_until_idle_raises_when_barrier_never_releases` remain valid.
The finding summary in `models/SPEC_FINDINGS.md` should be corrected to say
“waits for participants; ordering undefined” rather than “completes
immediately.”

---

## SF-11 (High): put the graph fault code in the existing record

**File and section:** `docs/architecture/DATAFLOW_ARCHITECTURE.md` §6.1 and
§6.2.

**Quoted current text:**

> | `0x1C` | 32 | reserved |
>
> `cycles` and `energy_uJ` are platform counters, not guarantees. A graph
> completes when all sink nodes have completed and all output writes are visible.
>
> 5. writes a completion record with `status=FAULT`, `error_node`, and the fault
>    code.

**Proposed text (replacement for the `0x1C` row):**

> | `0x1C` | 16 | `fault_code` |
> | `0x1E` | 16 | reserved (must be zero) |

**Proposed text (addition after the §6.1 record table):**

> `fault_code` is zero when the graph completes without a fault. For a fault it
> carries the engine-specific fault code required by §6.2. `error_node` names
> the node associated with the fault. The 32-byte record size and all preceding
> offsets are unchanged.

**Proposed text (replacement for §6.2 item 5):**

> 5. writes a completion record with `status = FAULT`, `error_node`, and
>    `fault_code`, using the layout in §6.1.

**Why this design:** the reserved word is already present, is 32 bits, and is
not used by current software. Splitting it into a 16-bit fault code and a 16-bit
reserved field preserves the 32-byte record, keeps future space, and avoids
increasing the record size or changing any existing field offset. The model’s
fault-code values are already defined in `nuld_model.py`.

**Model/test change if adopted:** `models/nuld/nuld_model.py` adds
`fault_code` to `GraphCompletion`, writes/reads it at `0x1C`, and
`NulD._finalize` passes the recorded fault code. Update
`FormatTests.test_completion_round_trip`; add a fault-completion test that
checks `status`, `error_node`, and `fault_code`. Integration tests that parse
graph completion records need the new field.

---

## SF-12 (High): define the graph completion status enum

**File and section:** `docs/architecture/DATAFLOW_ARCHITECTURE.md` §6.1 and
§6.2; `docs/specifications/NUL_XE_SPEC.md` §6.1 and §6.2.

**Quoted current text:**

> | `0x04` | 16 | `status` |
>
> | `0x04` | 16 | `state` |
>
> Graph states: 0 unknown, 1 admitted, 2 running, 3 complete, 4 faulted,
> 5 canceled.

**Proposed text (addition after the graph completion record table):**

> `status` uses the completion status enum in `NUL_XE_SPEC.md` §6.1. A graph
> that completes normally writes `OK` (0); a graph canceled before completion
> writes `CANCELED` (10); a graph with a node fault writes `FAULT` (11). Other
> graph-level configuration or address failures use the corresponding shared
> status value. This completion status is distinct from the `NDP QUERY`/`NGR
> QUERY` `state` enum (0 unknown, 1 admitted, 2 running, 3 complete, 4 faulted,
> 5 canceled). `state` is a snapshot of progress; `status` is the final result.

**Proposed text (addition after §6.2’s fault list):**

> The graph completion `status` is the shared completion enum, not the query
> state. NUL-XE and NUL-D must not substitute one enum for the other.

**Why this design:** reusing the already-defined completion enum is simpler than
defining a second 16-bit enum and matches the model’s OK/CANCELED/FAULT values.
The query state remains a separate 0-5 progress enum because it answers a
different question and is documented separately in `NUL_XE_SPEC.md` §6.2.

**Model/test change if adopted:** no functional rewrite is required for the
three values already used. Add named constants and tests that assert the graph
status values equal the NUL-XE constants, and that query `state` remains 0-5.
Update `test_graph_completion_record_visible_before_descriptor_ok` and any
status comparison tables.

---

## SF-13 (High): add int32 precision and share the enum

**File and section:** `docs/architecture/DATAFLOW_ARCHITECTURE.md` §3.2 and
§3.5; `docs/specifications/NUL_XE_SPEC.md` §4.5.

**Quoted current text:**

> | `0x0D` | 8 | `precision` |
>
> `precision`: 0 default, 1 int4, 2 int8, 3 int16, 4 fp16, 5 bf16, 6 fp32,
> 7 fp64.
>
> NXD-1 supports INT8 and INT32 integer operations only; FP16, FP32, and vector
> nodes return `NOT_SUPPORTED`.

**Proposed text (replacement for the §4.5 precision paragraph):**

> `precision`: 0 default, 1 int4, 2 int8, 3 int16, 4 fp16, 5 bf16, 6 fp32,
> 7 fp64, 8 int32.

**Proposed text (addition after the NUL-XE precision table):**

> The DATAFLOW node `precision` field uses this same table. For NUL-D node
> records, `precision = 0` resolves from `elem_type`: `u8` or `s8` selects
> int8, and `u32` or `s32` selects int32. Any other default combination is
> `NOT_SUPPORTED`. NXD-1 NUL-D nodes therefore use 2 for INT8 and 8 for INT32.
> The NUL-XE descriptor `precision` field and the DATAFLOW node `precision`
> field share the numeric encoding; they do not define independent tables.

**Why this design:** adding code 8 preserves codes 0-7 and gives INT32 a single
numeric value in both documents. Resolving `0` from `elem_type` keeps existing
nodes that rely on a default usable while making the INT8/INT32 choice explicit.
The model currently uses 6 for INT32, which the NUL-XE table defines as fp32;
adopting code 8 would remove that collision and let the node record share the
NUL-XE encoding.

**Model/test change if adopted:** `models/nuld/nuld_model.py` changes
`PREC_INT32` from 6 to 8 and resolves `PREC_DEFAULT` from `elem_type`.
`SUPPORTED_PRECISIONS`, `_validate_node`, the arithmetic width/accumulation
logic, and `NulD` builder defaults need review. Update every test using
`PREC_INT32`; add an explicit test that precision 6 is fp32 and is rejected for
NXD-1, and that precision 8 is accepted as INT32.

---

## SF-14 (Medium): define output-buffer capacity

**File and section:** `docs/architecture/DATAFLOW_ARCHITECTURE.md` §4.1 step 5
and §6.4.

**Quoted current text:**

> 5. reserves token and output-buffer capacity,
>
> - Output-buffer exhaustion blocks the producing node.

**Proposed text (addition after §4.1 step 5):**

> For v0.1, an output buffer is the set of token slots named by the
> `buffer_depth` of a node’s outgoing edges. There is no separate output-buffer
> pool. Admission reserves every edge’s `buffer_depth`; the sum must fit within
> `token_count`. A producer blocks when all of its outgoing edge slots are full.
> Exhaustion is not an error, does not drop tokens, and is resolved when a
> consumer marks a slot `CONSUMED`.

**Proposed text (replacement for the §6.4 bullet):**

> - Output-buffer exhaustion blocks the producing node until a consumer marks
>   one of its outgoing edge slots `CONSUMED`; it does not drop tokens.

**Why this design:** this is the only output-buffer object already present in
the graph format. It gives admission a concrete reservation rule, makes the
blocking condition testable, and avoids inventing a second pool with no size
field.

**Model/test change if adopted:** none. The model already enforces token-pool
capacity and per-edge `buffer_depth`; the separate pool was never modeled
(`GAP-73`). Add a test that admission rejects `sum(buffer_depth) > token_count`
if one is not already present, and a test that a full edge slot blocks the
producer.

---

## SF-15 (Medium): remove the unknown-range exclusivity exception

**File and section:** `docs/architecture/DATAFLOW_ARCHITECTURE.md` §5.1.

**Quoted current text:**

> A node with no config block has no declared ranges and is treated as
> conflicting with every memory node unless it is a pure compute node with no
> memory operands.
>
> - If a range is unknown, the node is treated as conflicting with all memory
>   nodes unless it is marked exclusive.
> - A node may declare an exclusive scratchpad range that no other node can
>   access.

**Proposed text (replacement for the second bullet):**

> - If a range is unknown, the node is treated as conflicting with all memory
>   nodes. The “unless it is marked exclusive” exception does not apply to an
>   unknown range: exclusivity is a property of a declared 16-byte range
>   record, and a node with no range record has no range to mark.

**Proposed text (addition after the third bullet):**

> An exclusive range must be declared in a range record with bit 2 set. A node
> cannot make an unknown or implicit range exclusive.

**Why this design:** the current exception refers to a bit that cannot exist for
a node with no range record. Removing it is conservative and preserves the
deadlock-avoidance claim: unknown ranges serialize. It also leaves the valid
declared-exclusive feature unchanged.

**Model/test change if adopted:** none. `NulD` already serializes unknown-range
memory nodes and rejects overlap with an exclusive range
(`test_declared_range_exclusive_overlap`, `GAP-25`, `GAP-31`).

---

## SF-16 (Medium): correct the engine-mask sentence

**File and section:** `docs/architecture/DATAFLOW_ARCHITECTURE.md` §8.

**Quoted current text:**

> - A node's engine mask is the intersection of the descriptor mask and the
>   context's allowed mask.

**Proposed text (replacement bullet):**

> - A descriptor's `engine_mask` must be a subset of the context's allowed
>   engine mask. A node's `engine_class` selects one engine class. NUL-D
>   dispatches a node only when that class is available and permitted by the
>   effective descriptor/context mask. A node record has no engine-mask field.

**Why this design:** the node record has `engine_class`, not an engine mask.
The proposed wording keeps the existing descriptor/context subset rule and
defines the separate role of `engine_class`, which the current sentence leaves
implicit.

**Model/test change if adopted:** none. The model maps `engine_class` to an
engine bit and validates the descriptor mask against the context mask
(`GAP-23`, `GAP-24`). Add a test that an unavailable class returns
`NOT_SUPPORTED` and a disallowed mask returns `BAD_PERMISSION` if not already
covered.

---

## SF-18 (High): make the NXD-1 opcode subset identical

**Files and sections:** `docs/specifications/NUL_XE_SPEC.md` §4.4 and
`docs/architecture/NXD1_SPEC.md` §8.

**Quoted current text (NUL-XE §4.4):**

> Opcodes not listed return `BAD_OPCODE`. Opcodes listed but not implemented by
> the target return `NOT_SUPPORTED`. NXD-1 implements NMT, NDP, NSY, NDB, and
> the NPR energy-query subset; NVX and NMX return `NOT_SUPPORTED`.

**Quoted current text (NXD1 §8 table):**

> | Class | Opcodes | Notes |
> | --- | --- | --- |
> | NMT | COPY, FILL, FENCE | DMA-backed |
> | NDP | LAUNCH, CANCEL, QUERY | NUL-D graphs |
> | NSY | FENCE, BARRIER, EVENT_SIGNAL | Cross-agent ordering |
> | NDB | MARKER, TIMESTAMP | Trace/counters |
> | NPR | QUERY_ENERGY | Returns counter snapshot |
> | NGR | none | Returns `NOT_SUPPORTED` |
> | NVX/NMX | none | Returns `NOT_SUPPORTED` |

**Proposed text (replacement for the NUL-XE §4.4 paragraph):**

> Opcodes not listed in the class table return `BAD_OPCODE`. Opcodes listed but
> not implemented by the target return `NOT_SUPPORTED`. For NXD-1, the exact
> implemented subset is the table in `NXD1_SPEC.md` §8: NDP LAUNCH, CANCEL, and
> QUERY; NMT COPY, FILL, and FENCE; NSY FENCE, BARRIER, and EVENT_SIGNAL; NDB
> MARKER and TIMESTAMP; and NPR QUERY_ENERGY. NGR, NVX, NMX, and all other
> listed class opcodes return `NOT_SUPPORTED` on NXD-1.

**Proposed text (addition after the NXD1 §8 table):**

> This table is the authoritative NXD-1 opcode subset. `NUL_XE_SPEC.md` §4.4
> defines the full class/opcode space; where the two documents differ for
> NXD-1, this table controls. A listed opcode not in this table is valid but
> not implemented on NXD-1 and returns `NOT_SUPPORTED`.

**Why this design:** the two documents currently conflict, and the model’s
Stage 3 hybrid matched neither. Making the concrete NXD-1 table authoritative
keeps the class table useful for the product architecture while giving the
NXD-1 implementation one unambiguous subset. It also matches the current model
exactly.

**Model/test change if adopted:** none. `NXD1_SUPPORTED`,
`test_ndp_signal_not_supported`, `test_nmt_prefetch_not_supported`, and the
unsupported-opcode tables already match `NXD1_SPEC.md` §8.

---

## SF-19 (Medium): reject forward dependency references

**File and section:** `docs/specifications/NUL_XE_SPEC.md` §4.7 and §12 step 8.

**Quoted current text:**

> The command processor must detect duplicate in-flight descriptor IDs and
> dependency cycles. A duplicate or cycle returns `BAD_DEPENDENCY` and no
> dependent descriptor is dispatched.
>
> 8. dependency existence, context, duplicate ID, and cycle,

**Proposed text (addition after the §4.7 cycle paragraph):**

> A dependency ID must name a descriptor that has already been accepted in the
> same context or a descriptor in the current doorbell batch. A dependency on an
> ID that has not been accepted and is not in the current batch is a forward
> reference and is rejected with `BAD_DEPENDENCY`. Queued work does not wait for
> a future submission with that ID. Within one batch, the referenced descriptor
> may appear before or after the dependent; cycle detection still applies.

**Proposed text (replacement for §12 step 8):**

> 8. dependency existence (already accepted or in the current batch), context,
>    duplicate ID, and cycle; an unresolved forward reference returns
>    `BAD_DEPENDENCY`.

**Why this design:** the current text says “dependency existence” but never
defines the time window. Rejecting future IDs is deterministic, avoids unbounded
pending state, and is what the model does (`GAP-76`). Allowing the same-batch
case keeps descriptor arrays usable regardless of array order while cycle
detection still prevents a forward-reference loop.

**Model/test change if adopted:** none. `_process_batch` already builds
`batch_ids`, accepts same-batch references, and rejects unknown IDs. Add a test
that an ID in a later submission is rejected and one later in the same batch is
accepted.

---

## Model changes if adopted

This table is the implementation forecast. No change is made in Stage 10.

| Finding | File | Function or data | Tests |
| --- | --- | --- | --- |
| SF-1 | `models/common/nulcommon.py`; `models/nulxe/nulxe_model.py` | `BAD_CONFIG`; `_validate_descriptor`; `_status_error_bit`; `KNOWN_STATUSES` | `test_no_completion_with_completion_irq_rejected`; completion status table tests |
| SF-2 | — | No behavior change | Existing reserved-field tests |
| SF-3 | — | No behavior change | `test_unknown_class_rejected`; `test_unknown_opcode_rejected`; `test_unsupported_opcodes_return_not_supported` |
| SF-4 | — | No behavior change | `test_completion_slot_must_be_zero` |
| SF-5 | — | No behavior change | `_check_unused_fields` tests |
| SF-6 | `models/common/nulcommon.py`; `models/nulxe/nulxe_model.py` | `Window` predicate; `Context.check_range`; `_contains`; `_permits` | New privileged/secure window tests |
| SF-10 | `models/nulxe/nulxe_model.py` | `_barrier_arrive`; `_check_timeouts` | Existing barrier release test; new timeout/count-mismatch tests |
| SF-11 | `models/nuld/nuld_model.py` | `GraphCompletion`; `serialize_completion`; `parse_completion`; `NulD._finalize`; fault list | `FormatTests.test_completion_round_trip`; new fault-code test |
| SF-12 | `models/common/nulcommon.py`; `models/nuld/nuld_model.py` | Shared status constants; graph completion serializer | New status/query-enum distinction test |
| SF-13 | `models/nuld/nuld_model.py`; `models/nulxe/nulxe_model.py` | `PREC_INT32`; `PREC_DEFAULT`; `SUPPORTED_PRECISIONS`; `_validate_node`; width/accumulate logic | All `PREC_INT32` tests; new precision-6/8 tests |
| SF-14 | — | No behavior change; no separate pool | Add edge-capacity admission test if missing |
| SF-15 | — | No behavior change | Existing exclusive/unknown-range tests |
| SF-16 | — | No behavior change | Add unavailable-class test if missing |
| SF-18 | — | No behavior change | Existing NXD-1 subset tests |
| SF-19 | — | No behavior change | Add future-submission and same-batch dependency tests |

## Approval gate

Implementation is blocked until the owner writes the exact line

```text
APPROVED: spec revision
```

in [`models/PROGRESS.md`](../../models/PROGRESS.md). Until then this document is
review input only and the models remain at their Stage 9 behavior.

## Appendix: Low findings not proposed here

These remain in `models/SPEC_FINDINGS.md` and are recommended for a later
editorial pass:

- **SF-7:** use one name (`ERROR_STALLED` or `STATE_STALLED`) for the stalled
  condition and its error bit.
- **SF-8:** replace “missing it” in `deadline_ms` with “missing the deadline”
  and state whether the deadline is measured from acceptance or dispatch.
- **SF-9:** define the `fence_flags` bit assignments and ordering rules.
- **SF-17:** define `error_node` as an index in `[0, node_count)` or widen it to
  32 bits. The current 16-bit field truncates a full 32-bit `node_id`.
