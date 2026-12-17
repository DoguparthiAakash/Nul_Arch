> Alternate draft (2026-12-05) of the spec revision proposal, kept from the former `claude/spec-revision` branch when branches were consolidated. The main proposal is `SPEC_REVISION_PROPOSAL.md`.

# Phase 1 specification revision proposal

**Status:** Proposal. **No Phase 1 document was edited.** Nothing here is normative until the owner approves it (see "Approval and application").
**Evidence label:** Specified (proposed text). Model impacts are **Modeled**, Phase 2a, pre-approval (DR-23).
**Date:** 2026-12-05
**Inputs:** [`models/SPEC_FINDINGS.md`](../../models/SPEC_FINDINGS.md) (SF-1..SF-19), [`models/SPEC_GAPS.md`](../../models/SPEC_GAPS.md), Phase 1 documents at commit `64933e9`.

Each entry gives the current text (a verbatim quote, machine-checked against the file), the proposed replacement, and the change the executable models and tests would need if the proposal is adopted. Findings are grouped by the document that must change. Priority: **P1** = a conforming implementation cannot satisfy the text as written; **P2** = two plausible readings change behavior; **P3** = editorial.

## Summary

| ID | Pri | Document | Change in one line |
| --- | --- | --- | --- |
| SF-1 | P1 | NUL-XE §6.1 | Add completion status 15 `BAD_CONFIG` |
| SF-2 | P1 | NUL-XE §4.1, §10, §12 | One reserved-field rule: reject with `BAD_VERSION` |
| SF-3 | P2 | NUL-XE §10 | “Unknown” becomes “valid but not implemented” |
| SF-4 | P2 | NUL-XE §4.2, §12 | Non-zero `completion_slot` rejected with `BAD_VERSION` |
| SF-5 | P2 | NUL-XE §4.8 | Define “unused field” as opcode-specific data fields |
| SF-6 | P2 | NUL-XE §7.1 | Define the window privileged/secure predicate |
| SF-7 | P3 | NUL-XE §5.5 | Replace `ERROR_STALLED` with the defined state and bit |
| SF-8 | P3 | NUL-XE §8.2 | Define the deadline origin |
| SF-9 | P3 | NUL-XE §4.2 | Assign `fence_flags` bits |
| SF-10 | P2 | NUL-XE §4.8 | Define `NSY BARRIER` release semantics |
| SF-11 | P1 | NUL-D §6.1 | Add `fault_code`/`fault_info` to the graph completion record |
| SF-12 | P1 | NUL-D §6.1 | Graph `status` reuses the NUL-XE §6.1 enumeration |
| SF-13 | P1 | NUL-D §3.2, NUL-XE §4.5 | Define node `precision` and add an int32 code |
| SF-14 | P2 | NUL-D §4.1, §6.4 | Drop the undefined “output-buffer capacity” |
| SF-15 | P2 | NUL-D §5.1 | Remove the contradictory exclusivity exception |
| SF-16 | P2 | NUL-D §8 | Fix the “node's engine mask” sentence |
| SF-17 | P3 | NUL-D §6.1 | Define `error_node` as a node-table index |
| SF-18 | P1 | NUL-XE §4.4 / NXD-1 §8 | NXD-1 §8 is the authoritative subset |
| SF-19 | P2 | NUL-XE §4.7 | Dependencies must name already-accepted descriptors |

## NUL-XE (`docs/specifications/NUL_XE_SPEC.md`)

### SF-1 (P1): `BAD_CONFIG` has no completion status

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.3):

> descriptor with both is rejected with `BAD_CONFIG`.

**Current** (`docs/specifications/NUL_XE_SPEC.md` §6.1):

> | 14 | `INTERNAL` | Internal consistency error |

**Proposed:** keep code 13 reserved and add a row after `INTERNAL`:

```
| 15 | `BAD_CONFIG` | Invalid flag combination or field configuration in the descriptor; also sets `ERROR_STATUS` bit 0 |
```

Reason: `BAD_CONFIG` already exists as `ERROR_STATUS` bit 0 and in §4.3; the 16-bit completion `status` field has room, and reusing `BAD_LENGTH` hides the cause. Use `BAD_CONFIG` for the `NO_COMPLETION`+`COMPLETION_IRQ` conflict (§4.3) and nothing else in v1.0.

**Model impact:** `nulxe_model.py` returns `BAD_CONFIG` (15) instead of `BAD_LENGTH` for that conflict; `nulcommon.py` adds the constant and name; update the status-name table, `test_nulxe.py` (`GAP-53` test), and the fuzz status whitelist. Close `GAP-41`, `GAP-53`.

### SF-2 (P1): reserved fields are both ignored and rejected

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.1):

> - Reserved fields: write zero; readers ignore unless specified.

**Current** (`docs/specifications/NUL_XE_SPEC.md` §10):

> - Reserved bits must be zero; a non-zero reserved field returns `BAD_VERSION` in v1.0.

**Current** (`docs/specifications/NUL_XE_SPEC.md` §12):

> 10. reserved bits.

**Proposed:**

- §4.1: “Reserved descriptor fields: write zero. In v1.0 the command processor rejects a descriptor with a non-zero reserved field or bit with `BAD_VERSION` (§10, §12 step 10). Software reading completion records, query records and registers must ignore reserved fields.”
- §12 step 10: “10. reserved fields and bits (`BAD_VERSION`).”
- §10 unchanged.

**Model impact:** none beyond what Stage 6 already did (reserved flag bits and bytes `0x66-0x67`, `0x7F` → `BAD_VERSION`). Close `GAP-49`.

### SF-3 (P2): unknown class/opcode status

**Current** (`docs/specifications/NUL_XE_SPEC.md` §10):

> - Unknown classes/opcodes return `NOT_SUPPORTED`.

**Proposed:** “A class value that is not defined in §4.4 returns `BAD_CLASS`; an opcode not defined for its class returns `BAD_OPCODE`; a defined class or opcode that the implementation does not provide returns `NOT_SUPPORTED`.” This matches §4.4 and the model.

**Model impact:** none (model already follows §4.4).

### SF-4 (P2): `completion_slot`

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.2):

> | `0x1E` | 16 | `completion_slot` | Ignored in v1.0; write zero |

**Proposed:** “| `0x1E` | 16 | `completion_slot` | Reserved in v1.0; must be zero (non-zero returns `BAD_VERSION`, §4.1) |”, and in §12 step 9 replace “`completion_slot` must be zero in v1.0” with “reserved field `completion_slot` is checked in step 10.”

**Model impact:** change the status for non-zero `completion_slot` from `BAD_LENGTH` to `BAD_VERSION`; move the check to the reserved-field step; update the test. Close `GAP-60`.

### SF-5 (P2): scope of “a field not listed”

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.8):

> A field not listed for an opcode must be zero unless this specification says otherwise.

**Proposed:** “An opcode-specific data field (`src0_addr`, `src1_addr`, `dst0_addr`, `dst1_addr`, `dim0`-`dim3`, `stride0`-`stride3`, `elem_type`, `precision`, `layout`, `rank`, `reduction`, `activation`) that is not listed for an opcode must be zero; a non-zero value returns `BAD_LENGTH`. Common fields (`class`, `opcode`, `flags`, `descriptor_id`, `context_id`, `graph_id`, `stream_id`, `priority`, `qos`, `sequence`, `dep_list_addr`, `dep_count`, `engine_mask`, `fence_flags`, `security_domain`, `energy_budget_uJ`, `deadline_ms`, `power_hint`, `dvfs_class`, `privilege`) are governed by §4.2-§4.7 and §12.”

**Model impact:** none (model already applies the rule to data fields). Close `GAP-14`.

### SF-6 (P2): window privileged/secure bits

**Current** (`docs/specifications/NUL_XE_SPEC.md` §7.1):

> - permissions: read (bit 0), write (bit 1), execute (bit 2), privileged
>   (bit 3), secure (bit 4),

**Proposed**, appended to §7.1: “A window with bit 3 (privileged) set may be used only by a descriptor whose effective privilege is 1 (S) or higher. A window with bit 4 (secure) set may be used only by a descriptor with the `SECURE` flag set whose context privilege is 3 (secure) or whose `SEC_DOMAIN` is a secure domain. Both checks are in addition to the descriptor/context checks in §12 step 6; a failure returns `BAD_PERMISSION`.”

**Model impact:** `nulcommon.window_check` gains a `(privilege, secure)` argument; `nulxe_model.py` passes the descriptor privilege and secure flag; add 6 tests (privileged window with U/S/M; secure window with and without the flag). Close `SF-6` model limitation.

### SF-7 (P3): `ERROR_STALLED`

**Current** (`docs/specifications/NUL_XE_SPEC.md` §5.5):

> `ERROR_STALLED`.

**Proposed:** replace with “the stalled state (`STATUS` bits 7:5 = 3) and sets `ERROR_STATUS` bit 9”. **Model impact:** none (naming).

### SF-8 (P3): `deadline_ms`

**Current** (`docs/specifications/NUL_XE_SPEC.md` §8.2):

> - `deadline_ms` is a per-descriptor hint; missing it produces `TIMEOUT` only if
>   the context watchdog is enabled and the descriptor has not completed.

**Proposed:** “`deadline_ms` is a per-descriptor deadline measured in milliseconds from the cycle the descriptor is accepted (doorbell). If the deadline passes before completion, the descriptor completes with `TIMEOUT` only when the context watchdog (`TIMEOUT_MS`) is non-zero; the effective limit is the smaller of `TIMEOUT_MS` and a non-zero `deadline_ms`.” **Model impact:** none (matches the model). Close `GAP-11`, `GAP-46`.

### SF-9 (P3): `fence_flags` bits

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.2):

> | `0x76` | 8 | `fence_flags` | Device/memory/acquire/release |

**Proposed:** assign bit 0 `DEVICE`, bit 1 `MEMORY`, bit 2 `ACQUIRE`, bit 3 `RELEASE`; bits 4-7 reserved (non-zero returns `BAD_VERSION`). `ACQUIRE` orders later operations after the fence; `RELEASE` orders earlier operations before it; `DEVICE` applies to engine-local state and `MEMORY` to system memory. **Model impact:** reject bits 4-7 with `BAD_VERSION`; add a test per bit.

### SF-10 (P2): `NSY BARRIER`

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.8):

> | NSY BARRIER | `dim0` = barrier ID; `dim1` = participant count |

**Proposed**, new §4.9 “NSY BARRIER”: “A barrier is identified by (`context_id`, `dim0`). The first arriving descriptor creates it with the participant count `dim1`; a later arrival with a different `dim1` returns `BAD_CONFIG`. Each arrival increments the arrival count. When the count equals `dim1`, all participants complete together with status `OK` and the barrier is destroyed. The barrier has acquire-release ordering. A barrier not released within the context watchdog (`TIMEOUT_MS`) completes its waiting descriptors with `TIMEOUT`. `dim1` must be 1-64.”

**Model impact:** replace the immediate-completion stub with a barrier table; add tests for arrival, release together, mismatched `dim1`, timeout, and `dim1` out of range.

### SF-18 (P1): NXD-1 opcode subset (cross-document)

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.4):

> NXD-1 implements NMT, NDP, NSY, NDB, and the
> NPR energy-query subset; NVX and NMX return `NOT_SUPPORTED`.

**Current** (`docs/architecture/NXD1_SPEC.md` §8):

> | NMT | COPY, FILL, FENCE | DMA-backed |

**Proposed:** replace the §4.4 sentence with: “NXD-1 implements the exact opcode subset listed in `NXD1_SPEC.md` §8; every other opcode of those classes returns `NOT_SUPPORTED`, and NGR, NVX and NMX return `NOT_SUPPORTED`. `NXD1_SPEC.md` §8 is the authoritative NXD-1 subset.” **Model impact:** none (Stage 6 already implements `NXD1_SPEC.md` §8). Close `GAP-44`.

### SF-19 (P2): forward dependencies

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.7):

> Dependencies refer to descriptors in the same context.

**Proposed**, appended to §4.7: “A dependency ID must name a descriptor already accepted in the same context with a lower `sequence`. A reference to an unknown, not-yet-submitted, or later-sequence descriptor returns `BAD_DEPENDENCY`.” **Model impact:** none (matches the model). Close `GAP-76`.

## NUL-D (`docs/architecture/DATAFLOW_ARCHITECTURE.md`)

### SF-11 (P1): fault code has no field

**Current** (`docs/architecture/DATAFLOW_ARCHITECTURE.md` §6.2):

> 5. writes a completion record with `status=FAULT`, `error_node`, and the fault
>    code.

**Current** (`docs/architecture/DATAFLOW_ARCHITECTURE.md` §6.1):

> | `0x18` | 32 | `energy_uJ` |
> | `0x1C` | 32 | reserved |

**Proposed:** replace the last row with

```
| `0x1C` | 16 | `fault_code` |
| `0x1E` | 16 | `fault_info` |
```

and add “`fault_code` 0 means no fault. NUL-D v0.1 fault codes: 1 memory fault (unmapped access), 2 declared-range violation, 3 context-window violation, 4 invalid node configuration, 5 engine fault. `fault_info` carries the faulting node's index for fault codes 1-5 when `error_node` is 0xFFFF, otherwise zero.”

**Model impact:** serialize `fault_code` and `fault_info` in the completion record; extend the graph completion tests to assert them; update `GRAPH_REC` struct and the encode/decode round-trip tests. Close `GAP-22`.

### SF-12 (P1): graph `status` enumeration

**Current** (`docs/architecture/DATAFLOW_ARCHITECTURE.md` §6.1):

> | `0x04` | 16 | `status` |

**Proposed:** “`status` uses the NUL-XE completion enumeration (`NUL_XE_SPEC.md` §6.1). In NUL-D v0.1 only `OK` (0), `TIMEOUT` (9), `CANCELED` (10), `FAULT` (11) and `INTERNAL` (14) occur. This field is the final graph status; the `NGR/NDP QUERY` state in `NUL_XE_SPEC.md` §6.2 is a separate, live enumeration.” **Model impact:** none (model already reuses the NUL-XE codes); add a test that no other value is written. Close `GAP-18`, `GAP-57`.

### SF-13 (P1): node `precision`

**Current** (`docs/architecture/DATAFLOW_ARCHITECTURE.md` §3.2):

> | `0x0D` | 8 | `precision` |

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.5):

> `precision`: 0 default, 1 int4, 2 int8, 3 int16, 4 fp16, 5 bf16, 6 fp32,
> 7 fp64.

**Proposed:** in NUL-XE §4.5 extend the list with “8 int32, 9 int64” and in NUL-D §3.2 state: “`precision` uses the NUL-XE `precision` enumeration (`NUL_XE_SPEC.md` §4.5). `0` (default) means int32 for integer opcodes. NXD-1 supports 0, 2 (int8) and 8 (int32); others return `NOT_SUPPORTED`.”

**Model impact:** the model currently maps node precision 6 to int32 (`GAP-39`), but §4.5 says 6 is fp32. Change the accepted set from `{0, 2}` plus the `6` mapping to `{0, 2, 8}` and make `6` `NOT_SUPPORTED`; update the tests and `GraphBuilder`. Close `GAP-27`, `GAP-39`.

### SF-14 (P2): “output-buffer capacity”

**Current** (`docs/architecture/DATAFLOW_ARCHITECTURE.md` §6.4):

> - Output-buffer exhaustion blocks the producing node.

**Proposed:** delete this bullet and, in §4.1 step 5, replace “reserves token and output-buffer capacity” with “reserves token-pool capacity (the sum of edge `buffer_depth`)”. Tokens are fixed-size records and data stays in memory (§3.4), so no separate output-buffer object exists. **Model impact:** none. Close the SF-14 limitation.

### SF-15 (P2): exclusivity for unknown ranges

**Current** (`docs/architecture/DATAFLOW_ARCHITECTURE.md` §5.1):

> - If a range is unknown, the node is treated as conflicting with all memory
>   nodes unless it is marked exclusive.

**Proposed:** “If a node's ranges are unknown (no config block or no range records), the node conflicts with every other memory node. The exclusive flag (bit 2 of a range record) applies only to a declared range.” **Model impact:** none (matches `GAP-25`, `GAP-31`).

### SF-16 (P2): “a node's engine mask”

**Current** (`docs/architecture/DATAFLOW_ARCHITECTURE.md` §8):

> - A node's engine mask is the intersection of the descriptor mask and the
>   context's allowed mask.

**Proposed:** “The effective engine mask of a graph launch is the intersection of the descriptor `engine_mask` and the context's allowed mask. A node may be dispatched only to an engine whose class is permitted by that mask (engine class 2 → NUL-D PE bit 2, class 5 → DMA bit 5, class 3 → NUL-V bit 3, class 4 → NUL-T/NMX bit 4, class 1 → NUL-E bit 0, class 0 → NUL-R fallback bit 6).” **Model impact:** none (model already maps engine class to mask bits). Close `GAP-23`.

### SF-17 (P3): `error_node`

**Current** (`docs/architecture/DATAFLOW_ARCHITECTURE.md` §6.1):

> | `0x06` | 16 | `error_node` |

**Proposed:** “`error_node` is the zero-based index of the faulting node in the node table, or `0xFFFF` if the graph did not fault.” **Model impact:** the model writes 1-based `node_id` with 0 meaning none; change to index with `0xFFFF` none; update tests.

## Approval and application

1. The owner marks each finding `APPROVED`, `REJECTED` or `CHANGED` in the table above.
2. For approved findings, one commit edits the Phase 1 document text, records the change in `docs/DECISIONS.md` as a new DR, and bumps the document revision (NUL-XE and NUL-D to 1.1 for any change to a record layout or enum; editorial changes keep the revision).
3. In the same change set, the model edits listed under each finding are implemented, with the tests named above, so the models always match the spec revision.
4. Close the corresponding `GAP-n` in `models/SPEC_GAPS.md` and re-run `make models-test`.

Changes that alter a record layout or enumeration value (SF-1, SF-11, SF-13, SF-17) should land together so NUL-XE/NUL-D version 1.1 is cut once.
