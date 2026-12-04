# Phase 2a specification gaps

Evidence label: **Modeled** (Phase 2a, pre-approval, DR-23).

Format:

```
GAP-n: <what is unspecified> | <what the model chose> | <why>
```

A gap is not a specification change. The Phase 1 documents remain normative and
are not edited by the model work.

| ID | Area | Unspecified or ambiguous | Model choice | Rationale |
| --- | --- | --- | --- | --- |
| GAP-1 | Tooling | The task names `python3`, but this Windows host has only `python` 3.14.6. | Run `python` and make `models-test` fall back to the available interpreter. | The language and standard library are the same; no third-party packages are used. |
| GAP-2 | NUL-D | The spec gives a tick-based intent but no exact per-opcode latency table. | Default 1 cycle per node, `estimated_cycles` when set, memory operations 2 cycles. | A deterministic relative-sensitivity model; not a timing claim. |
| GAP-3 | NUL-D | "Graph age" and "node age" are named but no tie-break counter format is defined. | Monotonic admission and readiness counters, older first. | Deterministic and consistent with §4.2. |
| GAP-4 | NUL-D | A node with no config block is "treated as conflicting with every memory node" but pure compute nodes are exempt; the exemption test is not formal. | A node is pure compute only if its opcode is ADD, MUL, MAC, RELU, COPY, or BARRIER and it has no declared ranges. | Conservative: anything that may touch memory is serialized. |
| GAP-5 | NUL-D | `BARRIER` is specified as N inputs and N outputs but no port-matching rule is given. | Require equal input/output counts and release one token on each output when all inputs arrive. | Matches "releases all outputs together" in §7. |
| GAP-6 | NUL-D | `SOURCE` config format is not defined; CONST is "a SOURCE with a scalar config". | Config block payload is a little-endian 64-bit scalar at offset 0 when `config_size >= 8`; otherwise token payload 0. | Minimal deterministic convention for tests; flagged for compiler ABI work. |
| GAP-7 | NUL-D | `LOAD`/`STORE` address and data token interpretation is not fully defined. | SCALAR tokens carry the address in `payload`; LOAD returns the 64-bit little-endian value at that address; STORE writes the low 64 bits of the data token. | Needed for an executable memory model; INT8/INT32 tests use explicit widths. |
| GAP-8 | NUL-D | DMA node descriptor format is unspecified. | DMA config block carries `src`, `dst`, `length` (8/8/4 bytes) at offsets 0/8/16; completion payload is bytes moved. | Minimal deterministic convention; NUL-XE NMT COPY is the normative path. |
| GAP-9 | NUL-XE | `STATUS` state/flags interaction is described but not fully enumerated. | Derive flags from state: disabled, idle, busy, stalled, fault; only one state at a time. | Matches §5.7.2 and §5.7.3. |
| GAP-10 | NUL-XE | The exact CQ threshold interrupt edge/level behavior is not defined. | Raise when occupancy reaches the threshold; status remains set until RW1C. | Level-sensitive PLIC behavior in §5.6. |
| GAP-11 | NUL-XE | Time is not modeled by the spec; `TIMEOUT_MS` and `deadline_ms` need a clock. | The model exposes an explicit `tick(ms)` and a deterministic virtual clock; tests advance it. | Avoids wall-clock nondeterminism. |
| GAP-12 | NUL-XE | "Context timeout with a full CQ" (`ERROR_STALLED`) has no exact timer value. | Use `TIMEOUT_MS`; if zero, never stall-timeout. | Conservative and deterministic. |
| GAP-13 | NUL-XE | Descriptor `version_minor` acceptance says "lower than or equal"; behavior for higher minor is not explicit. | Higher minor returns `BAD_VERSION`; equal or lower is accepted. | Fail closed. |
| GAP-14 | NUL-XE | Unused fields "must be zero" but the status for a non-zero unused field is not stated. | Return `BAD_LENGTH` for unused dimensions/strides/address fields when the opcode does not use them. | Validation step 1/4 conservative reading; logged for spec review. |
| GAP-15 | NUL-XE | `NDP CANCEL`/`QUERY`/`SIGNAL` field usage and completion data are partly described. | CANCEL targets `graph_id`; QUERY writes the 32-byte graph status record; SIGNAL updates an event counter. | Follows §4.8 and the graph status record. |
| GAP-16 | NUL-XE | `NSY SEM_WAIT` blocking semantics and timeout units are unspecified. | `dim0` is a millisecond timeout; 0 means non-blocking; the model returns `TIMEOUT` if not satisfied. | Deterministic; flagged for runtime ABI work. |
| GAP-17 | NUL-XE | `NDB TIMESTAMP` counter frequency is a platform constant but no value is given. | Use a model counter in abstract ticks; no wall-clock claim. | Relative sensitivity only. |
| GAP-18 | Integration | NUL-D completion status codes and NUL-XE status codes are separate enums. | Map NUL-D `OK` to `OK`, `FAULT` to `FAULT`, `CANCELED` to `CANCELED`, `NOT_SUPPORTED` to `NOT_SUPPORTED`, and anything else to `INTERNAL`. | Explicit mapping in `nulxe_model.py`; logged as a spec finding. |
| GAP-19 | NUL-P | The trace format is not specified. | Define a JSON-lines/CSV-like Python record with `kind`, `deps`, `addr`, `taken`, `target`; synthetic generator uses it. | Model input contract for Phase 2. |
| GAP-20 | NUL-P | Cache and branch-predictor behavior are not specified for the cycle model. | No cache arrays; latency parameters only. No predictor state; mispredict rate is a trace property. | Avoids fabricating cache behavior. |
