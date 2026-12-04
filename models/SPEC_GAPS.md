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
| GAP-21 | NUL-D | NUL-D admission failures have no mapping to NUL-XE status codes. | `BAD_LENGTH` for format/limit/checksum, `BAD_ADDRESS`/`BAD_PERMISSION` for windows, `BAD_DEPENDENCY` for cycles/ids, `NOT_SUPPORTED` for opcodes/precision/engines. | Closest §6.1 codes; integration maps them explicitly. |
| GAP-22 | NUL-D | §6.2 requires a fault code in the completion record, but the 32-byte record has no fault-code field. | Keep the fault code in the in-memory fault list; write `error_node`; leave `reserved=0`. | Do not invent a wire field; flagged for spec review. |
| GAP-23 | NUL-D | No normative opcode-to-engine-class mapping. | Non-DMA nodes use engine class 2 (NUL-D PE); DMA uses 5; class 6 (control) is rejected on NXD-1. | NXD-1 exposes only NUL-D and DMA engine bits. |
| GAP-24 | NUL-D | The config block does not define where opcode-specific config sits relative to the range table. | Place it immediately after the range table; `opcode_config_size` gives its length. | Minimal deterministic convention; flagged for compiler ABI work. |
| GAP-25 | NUL-D | A memory node with no declared ranges is "rejected or serialized", but the access rule is unspecified. | Admit it, serialize it as an unknown range, window-check its accesses, and enforce declared-range containment only when ranges exist. | Preserves the isolation boundary without inventing an admission rule. |
| GAP-26 | NUL-D | BUFFER token address/length validation at creation and consumption is required but the payload layout is not fully specified. | Treat the payload as opaque; tests cover pass-through only. | Avoid inventing a buffer ABI; flagged. |
| GAP-27 | NUL-D | NXD-1 says "8-bit multiply, 32-bit accumulate" but the MAC output width is not stated. | INT8 MAC accumulates in 32 bits; INT32 MAC accumulates in 32 bits. | Follows the NXD-1 tile description. |
| GAP-28 | NUL-D | Token-index allocation and overlap rules are unspecified. | Builder assigns disjoint `[token_index_base, +buffer_depth)` slots; admission rejects overlap; execution writes token records into the pool. | Makes the token pool executable and double-consume detectable. |
| GAP-29 | NUL-D | The spec does not explicitly require a SOURCE node. | Reject a graph with no SOURCE. | An acyclic supported graph needs a zero-input node to start. |
| GAP-30 | NUL-D | The spec does not explicitly require every input port to be connected. | Reject unconnected input ports. | An unconnected port can never receive a token. |
| GAP-31 | NUL-D | "Exclusive" range semantics are not fully defined. | Reject any overlap between an exclusive range and another node's range. | Strongest reading of "no other node can access". |
| GAP-32 | NUL-D | The spec forbids config blocks overlapping graph metadata but is silent on declared ranges. | Reject declared ranges that overlap metadata or any config block. | Protects immutable metadata and config while a graph is active. |
| GAP-33 | NUL-D | `input_token_base`, `output_token_base`, `input_edge_base`, and `output_edge_base` have no defined semantics. | Parse and preserve the fields; do not use them for scheduling. | No basis for validation; flagged for compiler ABI work. |
| GAP-34 | NUL-D | Edge `token_type` compatibility with the producer's token is not defined. | Produce SCALAR except DMA COMPLETION; do not enforce edge type. | Avoids rejecting graphs whose type discipline is not specified. |
| GAP-35 | NUL-D | Completion is defined by all SINK nodes completing, but sinkless graphs are not addressed. | Complete at quiescence (no pending or running nodes). | Stores and side-effect-only graphs still need completion. |
| GAP-36 | NUL-D | Scheduler order includes graph age, but the model runs one graph per `step`. | `step(graph)` schedules that graph's nodes with shared engine capacity; admission sequence is recorded but cross-graph age ordering is not exercised. | Single-graph Stage 2 scope; flagged for Stage 4 integration. |
| GAP-37 | NUL-D | A running node that faults after cancellation has no specified precedence. | Fault wins; the completion status is FAULT. | Fail-visible behavior. |
| GAP-38 | NUL-D | `ORDERED=0` permits out-of-order delivery but does not require it. | Deliver FIFO on every edge. | A permitted deterministic choice. |
| GAP-39 | NUL-D | The NUL-XE precision table has no INT32 entry, while DATAFLOW requires INT32. | Interpret NUL-D precision as `elem_type`: 2=s8, 6=s32. | Only available mapping that names both INT8 and INT32; flagged as a spec inconsistency. |
| GAP-40 | NUL-D | Zero-token and zero-edge graphs are not addressed. | Permit a sinkless/edgeless graph only if admission otherwise passes; the builder allocates one token slot. | Keeps `token_pool_addr` mapped; flagged. |
