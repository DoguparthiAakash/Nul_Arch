# NUL-D dataflow architecture

Revision 1.0, 2026-12-02.

NUL-D is the dataflow execution complex of NUL-X. It executes directed acyclic
graphs of operations whose nodes become eligible when their operands and
resources are ready. It is the primary architectural research subsystem, and it
is deliberately specified before any RTL is written.

This document defines the v0.1 execution model, graph format, scheduling rules,
memory hazards, completion, errors, and the experiment that must justify the
architecture.

## 1. Scope and non-goals

NUL-D v0.1 is a **guarded dataflow** engine:

- directed acyclic graphs,
- explicit tokens and dependencies,
- static resource admission,
- dynamic readiness scheduling,
- bounded out-of-order execution inside a graph,
- explicit memory hazards,
- deterministic completion and error reporting.

It is not:

- an unconstrained "fire when ready" machine,
- a general-purpose CPU replacement,
- a speculative execution engine,
- a cyclic dataflow machine,
- a dynamic graph compiler,
- a guarantee of energy savings.

Cyclic graphs, feedback edges, and fine-grained stateful iteration are deferred
to a later revision. A graph with a cycle is rejected at load time.

## 2. Execution model

A graph is a set of nodes connected by typed edges. Each edge carries tokens.
A node has input ports and output ports. A node fires when:

1. every input port has at least one token,
2. every output port has space for the produced tokens,
3. a compatible execution resource is available,
4. all declared memory dependencies are satisfied,
5. the graph's energy and security constraints permit execution.

Firing consumes one token from each input port and produces one token on each
output port. Consumption and production are atomic with respect to the node's
architectural state. A node either completes fully or reports a fault; it does
not partially retire a token.

The engine is **guarded** because resource, energy, thermal, and security
constraints are part of eligibility. A node that is data-ready but has no
resource waits; it does not bypass the constraint.

## 3. Graph representation

### 3.1 Graph header

The v0.1 graph header is 96 bytes, 64-byte aligned, little-endian.

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 32 | `magic` = ASCII `NULG` (little-endian value `0x474C554E`) |
| `0x04` | 16 | `version` = `0x0001` (major 0, minor 1) |
| `0x06` | 16 | `header_size` = 96 |
| `0x08` | 32 | `flags` |
| `0x0C` | 32 | `node_count` |
| `0x10` | 32 | `edge_count` |
| `0x14` | 32 | `token_count` |
| `0x18` | 64 | `node_table_addr` |
| `0x20` | 64 | `edge_table_addr` |
| `0x28` | 64 | `token_pool_addr` |
| `0x30` | 64 | `completion_addr` |
| `0x38` | 32 | `graph_id` |
| `0x3C` | 16 | `context_id` |
| `0x3E` | 16 | reserved |
| `0x40` | 32 | `checksum` |
| `0x44` | 224 | reserved (28 bytes) |

All addresses are context-relative virtual or physical addresses, validated by
NUL-XE. The graph, node table, edge table, token pool, and completion record
must remain mapped until the graph completes.

`checksum` is a CRC32 over the header with the checksum field set to zero and
over the node and edge tables. The polynomial and reflection are the IEEE
802.3 CRC32 used by the NUL boot image. A mismatch rejects the graph before
admission.

Graph `flags`:

| Bit | Name | Meaning |
| ---: | --- | --- |
| 0 | `ALLOW_PARTIAL` | Independent subgraphs may complete after a fault |
| 1-31 | reserved | Must be zero |

Without `ALLOW_PARTIAL`, any node fault cancels the whole graph. A reserved flag
bit rejects the graph at admission. Descriptor-level energy and deadline hints
are carried by NUL-XE, not by the graph header. A descriptor-level
`ERROR_ABORT` overrides `ALLOW_PARTIAL`; the graph is canceled.

### 3.2 Node record

The node record is 64 bytes.

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 32 | `node_id` |
| `0x04` | 16 | `opcode` |
| `0x06` | 16 | `flags` |
| `0x08` | 16 | `input_count` |
| `0x0A` | 16 | `output_count` |
| `0x0C` | 8 | `engine_class` |
| `0x0D` | 8 | `precision` |
| `0x0E` | 16 | reserved |
| `0x10` | 64 | `config_addr` |
| `0x18` | 32 | `config_size` |
| `0x1C` | 32 | reserved |
| `0x20` | 32 | `input_token_base` |
| `0x24` | 32 | `output_token_base` |
| `0x28` | 32 | `input_edge_base` |
| `0x2C` | 32 | `output_edge_base` |
| `0x30` | 32 | `estimated_cycles` |
| `0x34` | 16 | `energy_hint_uJ` |
| `0x36` | 8 | `priority` |
| `0x37` | 8 | reserved |
| `0x38` | 64 | reserved (8 bytes) |

`config_addr` points to an opcode-specific configuration block. It must be
readable and must not overlap the graph metadata.

Node `flags`:

| Bit | Name | Meaning |
| ---: | --- | --- |
| 0 | `SIDE_EFFECT` | Node has external side effects and cannot be replayed |
| 1 | `IDEMPOTENT` | Node may be retried safely |
| 2 | `NO_CANCEL` | Node must run to completion once started |
| 3-15 | reserved | Must be zero |

A node with `SIDE_EFFECT` must also be `NO_CANCEL` and must not set
`IDEMPOTENT`; a violation rejects the graph at admission.

### 3.3 Edge record

The edge record is 32 bytes.

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 32 | `src_node` |
| `0x04` | 16 | `src_port` |
| `0x06` | 16 | `dst_port` |
| `0x08` | 32 | `dst_node` |
| `0x0C` | 8 | `token_type` |
| `0x0D` | 8 | `buffer_depth` |
| `0x0E` | 8 | `flags` |
| `0x0F` | 8 | reserved |
| `0x10` | 32 | `token_index_base` |
| `0x14` | 32 | reserved |
| `0x18` | 64 | reserved |

`buffer_depth` is the number of tokens the edge can hold. It must be at least
one. The total token capacity is bounded by `token_count`.

Edge `flags`:

| Bit | Name | Meaning |
| ---: | --- | --- |
| 0 | `ORDERED` | Tokens on this edge are consumed in production order |
| 1 | `POISON_PROPAGATE` | A poison token is forwarded to the consumer |
| 2-7 | reserved | Must be zero |

An edge with `ORDERED=0` may deliver tokens out of order if the consumer has
sufficient buffering.

### 3.4 Token record

The token record is 32 bytes.

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 32 | `token_id` |
| `0x04` | 32 | `node_id` |
| `0x08` | 16 | `port` |
| `0x0A` | 8 | `state` |
| `0x0B` | 8 | `refcount` |
| `0x0C` | 32 | `generation` |
| `0x10` | 64 | `payload` |
| `0x18` | 64 | reserved |

Token states:

| Value | State | Meaning |
| ---: | --- | --- |
| 0 | `EMPTY` | Slot is free |
| 1 | `READY` | Token is valid and waiting for its consumer |
| 2 | `CONSUMED` | Consumer has taken the token |
| 3 | `POISON` | Producer faulted; consumer must not use it |
| 4 | `CANCELED` | Graph or node was canceled |

Token types:

| Value | Type | Payload interpretation |
| ---: | --- | --- |
| 0 | `NONE` | No payload |
| 1 | `SCALAR` | Integer or floating-point value in `payload` |
| 2 | `BUFFER` | `payload` encodes a 32-bit address and 32-bit byte length |
| 3 | `COMPLETION` | Completion status and detail |
| 4 | `CONTROL` | Control token; value is opcode-specific |
| 5-255 | reserved | Rejected at admission |

`payload` is either a scalar value or an address/size descriptor for a buffer.
The token type determines its interpretation. Tokens are fixed-size records;
large data stays in memory and is referenced by address. A `BUFFER` token's
address and length are validated against the context window when the token is
created and again when it is consumed.

### 3.5 Node opcodes

| Opcode | Name | Inputs | Outputs |
| ---: | --- | ---: | ---: |
| `0x0001` | CONST | 0 | 1 |
| `0x0002` | ADD | 2 | 1 |
| `0x0003` | MUL | 2 | 1 |
| `0x0004` | MAC | 3 | 1 |
| `0x0005` | RELU | 1 | 1 |
| `0x0006` | COPY | 1 | 1 |
| `0x0007` | LOAD | 1 (address) | 1 (data) |
| `0x0008` | STORE | 2 (address, data) | 0 |
| `0x0009` | DMA | 1 (descriptor) | 1 (completion) |
| `0x000A` | BARRIER | N | N |
| `0x000B` | SUBGRAPH | N | M |
| `0x000C` | SINK | 1 | 0 |
| `0x000D` | SOURCE | 0 | 1 |
| `0x000E` | CONTROL | 1 | 1 |
| `0x000F` | FENCE | 1 | 1 |

Engine classes: 0 CPU fallback, 1 NUL-E, 2 NUL-D PE, 3 NUL-V, 4 NUL-N,
5 DMA, 6 control. A node whose engine class is not available is rejected at
admission or returns `NOT_SUPPORTED`.

NXD-1 implements ADD, MUL, MAC, RELU, COPY, LOAD, STORE, DMA, BARRIER, SINK,
SOURCE, and FENCE. `CONST` is expressed as a SOURCE with a scalar config.
`SUBGRAPH` and `CONTROL` are not supported in NXD-1 v0.1 and are rejected with
`NOT_SUPPORTED`. NXD-1 supports INT8 and INT32 integer operations only; FP16,
FP32, and vector nodes return `NOT_SUPPORTED`.

### 3.6 Graph limits

| Limit | NXD-1 | Product target |
| --- | ---: | ---: |
| Nodes per graph | 96 | 4096 |
| Edges per graph | 192 | 16384 |
| Tokens per graph | 192 | 65536 |
| Inputs per node | 8 | 32 |
| Outputs per node | 8 | 32 |
| Dependencies per node | 8 | 64 |

The limits are admission-control bounds, not performance targets. A graph that
exceeds a limit is rejected before dispatch. The NXD-1 values are sized for the
shared-SRAM metadata budget: 96 nodes x 64 bytes = 6 KiB, 192 edges x 32 bytes =
6 KiB, and 192 tokens x 32 bytes = 6 KiB, for 18 KiB total plus headers and
config blocks.

## 4. Scheduling

### 4.1 Admission

When a graph is launched, the manager:

1. validates the header, tables, checksum, and limits,
2. builds the dependency graph and rejects cycles,
3. verifies that every node has a supported engine and precision,
4. re-checks that every memory range is internally consistent with the
   NUL-XE-validated context windows; NUL-XE is the isolation boundary,
5. reserves token and output-buffer capacity,
6. marks source nodes ready,
7. records the graph in the active graph table.

Admission is all-or-nothing. A rejected graph produces no partial execution.

### 4.2 Ready queue

Each engine class has a ready queue. A node is inserted when all input tokens
are present and output space exists. The scheduler selects among ready nodes
using:

1. priority (higher first),
2. graph age (older first),
3. node age (older first),
4. round-robin within equal priority.

NXD-1 uses fixed priority plus round-robin aging. Product NUL-X may add
deadline and energy-budget scheduling.

### 4.3 Dispatch

A dispatch is a reservation:

- the input tokens are marked `CONSUMED`,
- output slots are reserved,
- the engine is marked busy,
- the node state becomes `RUNNING`.

If the engine faults, the reservation is released, outputs are marked
`POISON`, and the fault propagates. If the node completes, output tokens become
`READY`, the engine is released, and dependents are re-evaluated.

### 4.4 Multiple consumers

For v0.1, an edge has one producer and one consumer. Fan-out is represented by
multiple edges from the same output port. Each edge receives a copy of the
token. Mutable shared tokens are not supported. A future revision may add
reference-counted shared buffers, but v0.1 copies token records, not payload
data.

### 4.5 Long-running operations

A long operation must expose safe points at:

- a DMA burst boundary,
- a tile boundary,
- a graph-node boundary.

The scheduler may cancel or preempt at a safe point. It must not interrupt an
operation that cannot be restarted or rolled back.

## 5. Memory hazards

Dataflow dependencies order tokens, not memory. A LOAD and a STORE to the same
address have no implicit order unless the graph expresses it.

NUL-D v0.1 uses three mechanisms:

1. **Explicit memory edges.** A memory-producing node connects to a
   memory-consuming node.
2. **Declared ranges.** Each memory node declares read and write ranges in its
   config block. The scheduler prevents concurrent dispatch of nodes whose
   ranges conflict.
3. **Fences.** A FENCE node orders all prior memory operations in its graph
   against later operations.

### 5.1 Declared range record

A memory node's config block may contain an array of 16-byte range records:

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 64 | `base` |
| `0x08` | 32 | `length` |
| `0x0C` | 8 | `flags`: bit 0 read, bit 1 write, bit 2 exclusive |
| `0x0D` | 24 | reserved |

`length` is in bytes and must be non-zero. `base + length` must not overflow.
The config block header, if present, is 16 bytes:

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 16 | `config_version` = 1 |
| `0x02` | 16 | `range_count` |
| `0x04` | 32 | `range_table_offset` |
| `0x08` | 32 | `opcode_config_size` |
| `0x0C` | 32 | reserved |

The range table is relative to `config_addr`. A node with no config block has
no declared ranges and is treated as conflicting with every memory node unless
it is a pure compute node with no memory operands.

Range checking is conservative:

- If two ranges overlap and at least one is a write, the nodes are serialized.
- If a range is unknown, the node is treated as conflicting with all memory
  nodes unless it is marked exclusive.
- A node may declare an exclusive scratchpad range that no other node can
  access.
- The conflict check happens before dispatch. A node is not dispatched while an
  older in-flight node has a conflicting range. A dispatched node therefore
  never waits on a later conflicting node, which prevents a memory-induced
  priority inversion or deadlock.
- A graph that cannot declare its ranges is rejected or serialized.

NXD-1 does not implement a full address alias predictor. It relies on declared
ranges and explicit edges.

## 6. Completion and errors

### 6.1 Completion record

The graph completion record is 32 bytes:

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 32 | `graph_id` |
| `0x04` | 16 | `status` |
| `0x06` | 16 | `error_node` |
| `0x08` | 32 | `completed_nodes` |
| `0x0C` | 32 | `total_nodes` |
| `0x10` | 64 | `cycles` |
| `0x18` | 32 | `energy_uJ` |
| `0x1C` | 32 | reserved |

`cycles` and `energy_uJ` are platform counters, not guarantees. A graph
completes when all sink nodes have completed and all output writes are visible.

NUL-D writes this record to the graph header's `completion_addr`. NUL-XE writes
the standard 32-byte descriptor completion record to the CQ. Both records are
required for an NDP LAUNCH: the graph record carries graph statistics, and the
CQ record carries the descriptor status. `NO_COMPLETION` suppresses only the CQ
success record; the graph record is always written.

### 6.2 Error propagation

A node fault:

1. marks the node `FAULTED`,
2. marks its outputs `POISON`,
3. cancels dependent nodes that have not started,
4. allows independent subgraphs to continue only if the graph flags permit
   partial completion,
5. writes a completion record with `status=FAULT`, `error_node`, and the fault
   code.

By default, a fault cancels the whole graph. Partial completion is opt-in and
must be reported explicitly.

### 6.3 Cancellation

Cancellation:

1. stops admitting new nodes,
2. stops dispatching ready nodes,
3. allows in-flight nodes to reach a safe point,
4. drains or poisons tokens,
5. writes `CANCELED` completion,
6. releases reserved resources.

Cancellation must be idempotent. A second cancel request has no effect.

### 6.4 Resource exhaustion

- Token pool exhaustion blocks dispatch; it does not drop tokens.
- Output-buffer exhaustion blocks the producing node.
- Engine exhaustion queues ready nodes.
- Queue exhaustion is reported to NUL-XE as `NO_RESOURCE`.
- A graph that cannot make progress because all engines are blocked by
  lower-priority graphs is a scheduler defect, not a deadlock; aging must
  prevent it.
- Because v0.1 graphs are acyclic and resources are reserved before dispatch,
  a true dependency deadlock is not possible. A memory-ordering deadlock is
  prevented by conservative range serialization.

## 7. Synchronization

- Graph-internal ordering uses tokens.
- Graph-external ordering uses NUL-XE `NSY` descriptors and NUL-R fences.
- A `BARRIER` node waits for all inputs and releases all outputs together.
- A `FENCE` node orders memory operations within the graph.
- A graph completion is visible to NUL-R through the CQ record and an acquire
  fence.
- Semaphores and events are NUL-XE `NSY` operations, not graph nodes, so that
  they can synchronize across graphs and CPUs.

## 8. Security and isolation

- A graph belongs to one NUL-XE context; NUL-XE checks the header's
  `context_id` against the launching context.
- All graph addresses are validated against that context's windows by NUL-XE
  before dispatch. NUL-D re-checks internal consistency but is not the isolation
  boundary.
- The graph header, node table, edge table, and config blocks are immutable
  while the graph is active; software must not modify them after the doorbell.
  The token pool is mutable and is owned by NUL-D for the duration of the graph.
- A graph cannot reference another context's completion record or token pool.
- A node's engine mask is the intersection of the descriptor mask and the
  context's allowed mask.
- A fault record must not disclose another context's data.
- Debug access to graph state requires debug authentication and context
  permission.

## 9. Comparison with CPU execution

Dataflow is not automatically more efficient. Phase 2 must compare a dataflow
implementation with a matched CPU implementation of the same workload.

The experiment must hold constant:

- input data and output tolerances,
- memory traffic accounting,
- clock and power constraints,
- compiler optimization level,
- measurement boundary,
- warm-up and repetition count.

Metrics:

- execution time,
- energy per completed operation,
- energy per task,
- average and peak power,
- memory traffic,
- scheduler occupancy and engine utilization,
- token traffic,
- area estimate.

A dataflow win is credible only if it survives the same memory system and the
same measurement boundary. If the CPU path is better for a workload, the
runtime must be able to choose it.

## 10. Verification requirements

- Graph parser tests for every header/table field and boundary.
- Cycle detection and rejection tests.
- Admission-limit tests.
- Token lifecycle tests: produce, consume, poison, cancel, reuse.
- Fan-out copy tests.
- Memory-range conflict and serialization tests.
- Fault propagation and partial-completion tests.
- Cancellation at each safe point.
- Scheduler priority, aging, and starvation tests.
- Randomized graph tests against a reference interpreter.
- Formal properties: no token double-consume, no output overwrite, acyclic
  admission, and bounded resource use.

## 11. Open issues

- The graph binary format is a simulator format, not a final compiler ABI.
- Fan-out copies token records; large payload sharing is not specified.
- Cyclic graphs and feedback are deferred.
- The memory-range conflict model is conservative and may serialize too much.
- The energy model is not implemented.
- The NXD-1 tile's PE count and local buffer size are area-gated.
- The comparison baseline and workloads are not selected.
