# Review of `SPEC_REVISION_PROPOSAL.md` and the Low findings

**Status:** Review addendum. **Proposal only; no Phase 1 document was edited.** Companion to [`SPEC_REVISION_PROPOSAL.md`](SPEC_REVISION_PROPOSAL.md) (opencode, Stage 10, on `main`).
**Evidence label:** Specified (proposed text); model impacts are **Modeled**, Phase 2a, pre-approval (DR-23).
**Date:** 2026-12-06

The Stage 10 proposal covers SF-1 to SF-6, SF-10 to SF-16, SF-18 and SF-19 with checked quotes and is the primary document. This addendum does three things: it records where an independent read of the same findings disagrees, it supplies proposed text for the four Low findings that Stage 10 deferred (SF-7, SF-8, SF-9, SF-17), and it notes one ordering rule for landing the changes.

## 1. Agreement

The two reviews agree on SF-1 (add completion status `BAD_CONFIG` = 15), SF-2 (reject non-zero reserved fields with `BAD_VERSION`), SF-3, SF-5, SF-6, SF-10, SF-12, SF-15, SF-16 and SF-18. No further comment is needed on those.

## 2. Differences to resolve

| ID | Stage 10 proposal | This review | Recommendation |
| --- | --- | --- | --- |
| SF-4 | Non-zero `completion_slot` returns `BAD_LENGTH` | Return `BAD_VERSION` | **Use `BAD_VERSION`.** SF-2 makes every non-zero reserved field `BAD_VERSION`, and the same proposal calls `completion_slot` “Reserved in v1.0”. `BAD_LENGTH` would make one reserved field the exception. One model status and one test (`test_completion_slot_must_be_zero`) change |
| SF-11 | `0x1C` becomes 16-bit `fault_code`; `0x1E` stays reserved | Also defined a 16-bit `fault_info` at `0x1E` | **Adopt Stage 10.** A reserved half-word keeps room and avoids inventing a second field without a consumer |
| SF-13 | Add `8 = int32`; `precision = 0` resolves from `elem_type` | `precision = 0` means int32 | **Adopt Stage 10.** Resolving the default from `elem_type` keeps existing nodes valid and removes the 6-versus-fp32 collision |
| SF-14 | Output buffer = the node's outgoing edge token slots; no separate pool | Delete the output-buffer wording | **Adopt Stage 10.** It keeps the blocking rule testable |
| SF-19 | Reject IDs not already accepted **or in the same batch** | Reject IDs not accepted earlier with a lower `sequence` | **Combine:** a dependency must name a descriptor accepted earlier, or earlier in the same doorbell batch, with a lower `sequence`. State that a doorbell batch is processed in submission order |

## 3. Low findings (not proposed in Stage 10)

### SF-7: `ERROR_STALLED` naming

**Current** (`docs/specifications/NUL_XE_SPEC.md` §5.5):

> `ERROR_STALLED`.

**Proposed:** replace with “the stalled state (`STATUS` state 3) and sets `ERROR_STATUS` bit 9”. §5.7.2 already defines both; this removes the third name. **Model impact:** none.

### SF-8: `deadline_ms`

**Current** (`docs/specifications/NUL_XE_SPEC.md` §8.2):

> - `deadline_ms` is a per-descriptor hint; missing it produces `TIMEOUT` only if
>   the context watchdog is enabled and the descriptor has not completed.

**Proposed:** “`deadline_ms` is a per-descriptor deadline in milliseconds, measured from the moment the descriptor is accepted. If it passes before completion, the descriptor completes with `TIMEOUT` only when the context watchdog (`TIMEOUT_MS`) is non-zero; the effective limit is the smaller of `TIMEOUT_MS` and a non-zero `deadline_ms`.” **Model impact:** none (matches `GAP-11`, `GAP-46`).

### SF-9: `fence_flags` bits

**Current** (`docs/specifications/NUL_XE_SPEC.md` §4.2):

> | `0x76` | 8 | `fence_flags` | Device/memory/acquire/release |

**Proposed:** bit 0 `DEVICE`, bit 1 `MEMORY`, bit 2 `ACQUIRE`, bit 3 `RELEASE`, bits 4-7 reserved (non-zero returns `BAD_VERSION`). `ACQUIRE` orders later operations after the fence; `RELEASE` orders earlier operations before it. **Model impact:** reject bits 4-7 with `BAD_VERSION`; one test per bit.

### SF-17: `error_node`

**Current** (`docs/architecture/DATAFLOW_ARCHITECTURE.md` §6.1):

> | `0x06` | 16 | `error_node` |

**Proposed:** “`error_node` is the zero-based index of the faulting node in the node table, or `0xFFFF` if the graph did not fault.” This fits the 16-bit field because the largest node count is 4096. **Model impact:** the model writes a 1-based id with 0 meaning none; change it to the index with `0xFFFF` meaning none, and update the completion round-trip and fault tests.

## 4. Landing order

Changes that alter a record layout or enumeration value (SF-1, SF-11, SF-13, SF-17) should land together so NUL-XE and NUL-D version 1.1 are cut once. The model edits listed in the Stage 10 “Model changes if adopted” section are implemented in the same change set, with the tests named there and the status change in SF-4 above. The approval gate in `models/PROGRESS.md` (`APPROVED: spec revision`) is unchanged.
