# NUL-XE heterogeneous execution interface

Revision 1.0, 2026-12-02.

Status: **normative Phase 1 interface specification**. NUL-XE is a
memory-mapped descriptor interface. It is not an instruction-set extension in
v1.0. No NUL-XE hardware exists yet.

## 1. Scope

NUL-XE connects NUL-R to heterogeneous execution engines. It defines:

- the descriptor format,
- submission and completion queues,
- doorbells and ownership,
- context isolation and address validation,
- operation classes and status codes,
- cancellation, timeout, and context switching,
- versioning and capability discovery,
- the driver/runtime boundary.

It does not define:

- the internal microarchitecture of NUL-D, NUL-V, or NUL-N,
- final CPU instruction encodings,
- a compiler ABI beyond the descriptor layout,
- a full IOMMU page-table format,
- production secure-boot policy.

## 2. Architecture placement

```
NUL-R (RV64GC)
   |
   |  descriptor stores, release fence, doorbell write
   v
+-----------------------------+
| NUL-XE command processor    |
|  - descriptor fetch         |
|  - validation               |
|  - dependency check         |
|  - dispatch                 |
|  - completion/error         |
+--------------+--------------+
               |
     +---------+---------+---------+
     |         |         |         |
   NUL-D     NUL-V     NUL-N      DMA
```

NUL-XE is a peer of the CPU complexes, not a coprocessor instruction. It can
operate while NUL-R executes other work. It cannot execute scalar control flow,
take RISC-V traps, or replace the OS.

## 3. Design decisions

### 3.1 Hardware-interpreted command processor

NUL-XE v1.0 uses a dedicated command processor that fetches and validates
descriptors from memory. It is not implemented as a CPU trap handler.

Advantages:

- descriptors can be validated before any engine sees them,
- queue progress does not consume NUL-R cycles,
- completion and error reporting are uniform,
- engines can be isolated from the CPU,
- the interface is stable across CPU implementations.

Costs:

- additional RTL and verification,
- a fixed descriptor format that must be versioned,
- queue memory traffic,
- a new block that must be modelled before RTL.

CPU-emulated descriptor execution is retained only as a Phase 2 reference
model. It is not the product path because it couples accelerator progress to
CPU scheduling and makes isolation and completion harder to verify.

### 3.2 Memory-mapped, not instruction-encoded

The v1.0 interface uses ordinary loads, stores, and fences. A custom doorbell
instruction may be added later if measurements show material overhead. No
custom opcode is defined in this revision.

### 3.3 Fixed 128-byte descriptor

A fixed-size descriptor simplifies queue indexing, validation, and completion.
The descriptor is one 128-byte cache line on the intended product
implementations. Variable-length payloads are referenced by address, not
embedded.

## 4. Descriptor format

### 4.1 Alignment and byte order

- Size: 128 bytes.
- Alignment: 128 bytes.
- Byte order: little-endian.
- Reserved fields: write zero; readers ignore unless specified.
- Fields are packed in the order shown. A multi-byte field is not guaranteed to
  be naturally aligned; software must use packed or byte-wise access.
- A descriptor is immutable after the doorbell write.

### 4.2 Field layout

| Offset | Width | Field | Description |
| --- | ---: | --- | --- |
| `0x00` | 8 | `version_major` | 1 for this revision |
| `0x01` | 8 | `version_minor` | 0 for this revision |
| `0x02` | 8 | `class` | NGR/NDP/NVX/NMX/NMT/NPR/NSY/NDB |
| `0x03` | 8 | `opcode` | Class-specific operation |
| `0x04` | 16 | `flags` | See 4.3 |
| `0x06` | 16 | `descriptor_len` | 128 for v1.0 |
| `0x08` | 64 | `descriptor_id` | Unique within a context |
| `0x10` | 16 | `context_id` | Must match the queue context |
| `0x12` | 32 | `graph_id` | Graph or stream identifier; matches the NUL-D graph header |
| `0x16` | 16 | `stream_id` | Ordering stream within a graph |
| `0x18` | 8 | `priority` | 0-255, higher is more urgent |
| `0x19` | 8 | `qos` | 0-3 fabric/service class |
| `0x1A` | 32 | `sequence` | Monotonic per context |
| `0x1E` | 16 | `completion_slot` | Ignored in v1.0; write zero |
| `0x20` | 64 | `src0_addr` | Source 0 address |
| `0x28` | 64 | `src1_addr` | Source 1 address |
| `0x30` | 64 | `dst0_addr` | Destination 0 address |
| `0x38` | 64 | `dst1_addr` | Destination 1 address |
| `0x40` | 32 | `dim0` | Dimension 0 |
| `0x44` | 32 | `dim1` | Dimension 1 |
| `0x48` | 32 | `dim2` | Dimension 2 |
| `0x4C` | 32 | `dim3` | Dimension 3 |
| `0x50` | 32 | `stride0` | Stride 0 in bytes |
| `0x54` | 32 | `stride1` | Stride 1 in bytes |
| `0x58` | 32 | `stride2` | Stride 2 in bytes |
| `0x5C` | 32 | `stride3` | Stride 3 in bytes |
| `0x60` | 8 | `elem_type` | Element type |
| `0x61` | 8 | `precision` | Compute precision |
| `0x62` | 8 | `layout` | Linear/tiled/blocked/sparse |
| `0x63` | 8 | `rank` | 1-4 |
| `0x64` | 8 | `reduction` | None/sum/max/min |
| `0x65` | 8 | `activation` | None/ReLU/GELU/sigmoid/tanh |
| `0x66` | 16 | reserved | Must be zero |
| `0x68` | 64 | `dep_list_addr` | Address of dependency ID array |
| `0x70` | 16 | `dep_count` | 0-64 |
| `0x72` | 32 | `engine_mask` | Allowed target engines |
| `0x76` | 8 | `fence_flags` | Device/memory/acquire/release |
| `0x77` | 8 | `security_domain` | 0-255 |
| `0x78` | 16 | `energy_budget_uJ` | 0 = no hint |
| `0x7A` | 16 | `deadline_ms` | 0 = no deadline |
| `0x7C` | 8 | `power_hint` | 0-3 |
| `0x7D` | 8 | `dvfs_class` | 0-3 |
| `0x7E` | 8 | `privilege` | 0=U, 1=S, 2=M, 3=secure |
| `0x7F` | 8 | reserved | Must be zero |

### 4.3 Flags

| Bit | Name | Meaning |
| ---: | --- | --- |
| 0 | `FENCE_BEFORE` | Device-side acquire/release before execution |
| 1 | `FENCE_AFTER` | Device-side fence before completion |
| 2 | `COMPLETION_IRQ` | Raise an interrupt on completion |
| 3 | `ORDERED` | Execute in `stream_id` order |
| 4 | `NO_COMPLETION` | Suppress the success completion record |
| 5 | `PRIVILEGED` | Requires S/M or secure privilege |
| 6 | `SECURE` | Secure-domain descriptor |
| 7 | `ERROR_ABORT` | Abort the stream on error |
| 8-15 | reserved | Must be zero |

`NO_COMPLETION` is not allowed for errors; an error always produces a fault
record. `NO_COMPLETION` and `COMPLETION_IRQ` must not be set together; a
descriptor with both is rejected with `BAD_CONFIG`. `ERROR_ABORT` or the
context `CTRL` abort-on-error bit cancels the graph or stream on the first
fault, even if the graph allows partial completion.

### 4.4 Classes and opcodes

| Class | Value | Opcodes |
| --- | ---: | --- |
| NGR | 1 | `0x01 CREATE`, `0x02 DESTROY`, `0x03 QUERY` |
| NDP | 2 | `0x01 LAUNCH`, `0x02 CANCEL`, `0x03 QUERY`, `0x04 SIGNAL` |
| NVX | 3 | `0x01 VADD`, `0x02 VMUL`, `0x03 VFMA`, `0x04 PERMUTE`, `0x05 REDUCE`, `0x06 MASK` |
| NMX | 4 | `0x01 GEMM`, `0x02 CONV`, `0x03 ATTENTION`, `0x04 QUANTIZE`, `0x05 DEQUANTIZE` |
| NMT | 5 | `0x01 COPY`, `0x02 FILL`, `0x03 PREFETCH`, `0x04 FENCE` |
| NPR | 6 | `0x01 SET_BUDGET`, `0x02 QUERY_ENERGY`, `0x03 MODE_REQUEST` |
| NSY | 7 | `0x01 FENCE`, `0x02 BARRIER`, `0x03 SEM_POST`, `0x04 SEM_WAIT`, `0x05 EVENT_SIGNAL` |
| NDB | 8 | `0x01 MARKER`, `0x02 TIMESTAMP`, `0x03 COUNTER_READ` |

Opcodes not listed return `BAD_OPCODE`. Opcodes listed but not implemented by
the target return `NOT_SUPPORTED`. NXD-1 implements NMT, NDP, NSY, NDB, and the
NPR energy-query subset; NVX and NMX return `NOT_SUPPORTED`.

### 4.5 Element and precision codes

`elem_type`:

| Value | Type |
| ---: | --- |
| 0 | none |
| 1 | u8 |
| 2 | s8 |
| 3 | u16 |
| 4 | s16 |
| 5 | u32 |
| 6 | s32 |
| 7 | u64 |
| 8 | s64 |
| 9 | f16 |
| 10 | bf16 |
| 11 | f32 |
| 12 | f64 |

`precision`: 0 default, 1 int4, 2 int8, 3 int16, 4 fp16, 5 bf16, 6 fp32,
7 fp64.

`layout`: 0 linear, 1 tiled, 2 blocked, 3 sparse-CSR.

`reduction`: 0 none, 1 sum, 2 max, 3 min.

`activation`: 0 none, 1 ReLU, 2 GELU, 3 sigmoid, 4 tanh.

### 4.6 Engine mask

| Bit | Engine |
| ---: | --- |
| 0 | NUL-E |
| 1 | NUL-P |
| 2 | NUL-D |
| 3 | NUL-V |
| 4 | NUL-N |
| 5 | DMA |
| 6 | NUL-R fallback |
| 7-31 | reserved |

NXD-1 supports bits 2 and 5 (`0x0000_0024`). A descriptor whose mask is not a
subset of the context's allowed mask is rejected with `BAD_PERMISSION`.

### 4.7 Dependencies

`dep_list_addr` points to an array of `dep_count` 64-bit descriptor IDs. The
array must be readable in the context and must not overlap the descriptor
itself. `dep_count` is limited to 64. Dependencies refer to descriptors in the
same context.

A descriptor is eligible only when all dependencies have completed
successfully. A failed dependency propagates a fault and cancels dependents
unless the descriptor is marked as an error handler in a future revision.

The command processor must detect duplicate in-flight descriptor IDs and
dependency cycles. A duplicate or cycle returns `BAD_DEPENDENCY` and no
dependent descriptor is dispatched.

### 4.8 Class semantics

The following field usage is normative for v1.0. A field not listed for an
opcode must be zero unless this specification says otherwise. All addresses
are validated against the context windows before dispatch.

| Class/opcode | Field usage |
| --- | --- |
| NGR CREATE | `src0_addr` = graph header; `graph_id` = 0; NUL-XE allocates a 32-bit graph ID and writes it to the first four bytes at `dst0_addr` |
| NGR DESTROY | `graph_id`; no data addresses |
| NGR QUERY | `graph_id`; `dst0_addr` = 32-byte graph status record |
| NDP LAUNCH | `src0_addr` = graph header; `graph_id` and `context_id` must match the descriptor and launching context; graph completion goes to the header's `completion_addr` |
| NDP CANCEL | `graph_id`; cancellation is cooperative at a safe point |
| NDP QUERY | `graph_id`; `dst0_addr` = 32-byte graph status record |
| NDP SIGNAL | `graph_id`, `stream_id`; `dim0` = event value |
| NVX/NMX | `src0_addr`, `src1_addr`, `dst0_addr`, dimensions, strides, element type, precision, layout, reduction, activation |
| NMT COPY | `src0_addr` -> `dst0_addr`; `dim0` = byte count; `elem_type` = 0 or `u8` |
| NMT FILL | `dst0_addr`; `dim0` = byte count; `src0_addr` = 64-bit fill pattern |
| NMT PREFETCH | `src0_addr`; `dim0` = byte count |
| NMT FENCE | `fence_flags`; no data addresses |
| NPR SET_BUDGET | `energy_budget_uJ`, `power_hint`, `dvfs_class` |
| NPR QUERY_ENERGY | `dst0_addr` = 32-byte energy snapshot |
| NPR MODE_REQUEST | `dim0` = requested mode |
| NSY FENCE | `fence_flags`; no data addresses |
| NSY BARRIER | `dim0` = barrier ID; `dim1` = participant count |
| NSY SEM_POST / SEM_WAIT | `src0_addr` = semaphore address; `dim0` = count or timeout |
| NSY EVENT_SIGNAL | `src0_addr` = event address; `dim0` = value |
| NDB MARKER | `src0_addr` = string; `dim0` = length |
| NDB TIMESTAMP | `dst0_addr` = 8-byte timestamp |
| NDB COUNTER_READ | `dim0` = counter ID; `dst0_addr` = 8-byte value |

For NDP LAUNCH, NUL-D writes the 32-byte graph completion record to the
header's `completion_addr` and then signals NUL-XE. NUL-XE writes the standard
32-byte descriptor completion record to the CQ. `NO_COMPLETION` suppresses only
the CQ success record; the graph completion record is still written so that the
graph's statistics are not lost. A graph fault is reported in both records.

An NDP LAUNCH descriptor is complete only when the graph has completed and all
of its output writes are visible. NUL-XE must not publish `OK` before the graph
completion record is visible.

An implementation that does not provide NGR (NXD-1) uses a software-assigned,
non-zero `graph_id`. NUL-XE rejects a launch whose `graph_id` is already active
in the same context with `BAD_DEPENDENCY`.

For NDP LAUNCH, NUL-XE is the isolation boundary. Before dispatch it reads the
graph header, checks that its `graph_id` and `context_id` match the descriptor
and launching context, and validates `node_table_addr`, `edge_table_addr`,
`token_pool_addr`, and `completion_addr`, each node's `config_addr` and
`config_size`, and every declared memory range against the launching context's
windows. The header, tables, and config blocks must be readable; the completion
record must be writable. A failure returns `BAD_ADDRESS` or `BAD_PERMISSION` and
no graph is admitted. NUL-D may re-check ranges for scheduling, but it is not
trusted to enforce context isolation.

The graph header, node table, edge table, and config blocks are immutable from
the doorbell write until the graph completes. Software must not modify them
while the graph is active; doing so is a programming error and the result is
unspecified. This closes the race between NUL-XE validation and NUL-D reads. The
token pool is mutable and is owned by NUL-D for the duration of the graph.

## 5. Queue model

### 5.1 Rings

Each context has one submission queue (SQ) and one completion queue (CQ).

| Property | SQ | CQ |
| --- | --- | --- |
| Entry size | 128 bytes | 32 bytes |
| Entries | 16-4096 (power of two) | 16-4096 (power of two) |
| NXD-1 entries | 16 | 16 |
| Producer | Software | NUL-XE |
| Consumer | NUL-XE | Software |
| Index width | 32-bit free-running | 32-bit free-running |

Indices are monotonically increasing and wrap modulo the ring size. Software
must use `(tail - head) mod 2^32`, not a signed comparison.

The SQ base must be 128-byte aligned and the CQ base 32-byte aligned. The entry
count must be a power of two. In NXD-1, both rings must reside in shared SRAM,
which is non-cacheable. A product implementation may place rings in cacheable
memory only if it defines and verifies the required cache maintenance.

### 5.2 Ownership

- SQ: producer owns `[head, tail)`, consumer owns `[tail, head)`.
- CQ: consumer owns `[head, tail)`, producer owns `[tail, head)`.
- The producer must not overwrite an entry still owned by the consumer.
- The consumer must not read an entry before the producer publishes it.

### 5.3 Submission sequence

1. Read `SQ_HEAD` to check free space.
2. Write the 128-byte descriptor.
3. Execute a release fence covering the descriptor writes.
4. Write the new tail value to `SQ_TAIL`.
5. Optionally wait for completion or interrupt.

The tail write is a doorbell. Writing the same value twice is idempotent.
Writing a tail that exceeds the free space sets `QUEUE_FULL` and does not
advance the queue.

### 5.4 Completion sequence

1. NUL-XE writes the 32-byte completion record.
2. NUL-XE executes a release fence.
3. NUL-XE writes the new `CQ_TAIL`.
4. Software observes `CQ_TAIL`, executes an acquire fence, and reads records
   from `CQ_HEAD` to `CQ_TAIL`.
5. Software writes `CQ_HEAD` to return slots.

A completion record must be written exactly once. A descriptor with
`NO_COMPLETION` produces no success record; errors always produce one. A
doorbell rejected before descriptor acceptance produces no completion record;
its error is reported in `ERROR_STATUS`.

### 5.5 Overflow and empty behaviour

- SQ full: producer stops; a doorbell beyond capacity is rejected with
  `QUEUE_FULL`. Because the descriptor was not accepted, this error is reported
  in the context `ERROR_STATUS` and the context error interrupt, not as a CQ
  completion record.
- CQ full: NUL-XE stops completing descriptors and asserts backpressure. It
  must not overwrite unread records. If the CQ remains full past the context
  timeout, the context enters `ERROR_STALLED`.
- A successful `NO_COMPLETION` descriptor does not consume a CQ slot and is not
  blocked by a full CQ. An error still requires a CQ slot.
- Empty queue: a doorbell equal to `SQ_HEAD` is a no-op.
- Invalid tail (more than one ring ahead): `QUEUE_FULL`; the tail is not
  accepted.

### 5.6 Interrupts

- A completion interrupt is raised only when the descriptor's `COMPLETION_IRQ`
  flag, `CTRL` bit 1, and `IRQ_ENABLE` bit 0 are all set. It is raised after the
  record is visible.
- An error interrupt is raised only when `CTRL` bit 2 and `IRQ_ENABLE` bit 1 are
  set. An error record is still written when interrupts are disabled.
- A CQ threshold interrupt is raised when CQ occupancy reaches the `CQ_CTRL`
  threshold, `CQ_CTRL` bit 16 is set, and `IRQ_ENABLE` bit 2 is set.
- Interrupt status is write-one-to-clear.
- Interrupts are level-sensitive at the PLIC boundary and must be cleared by
  the handler.

### 5.7 Register map

The NUL-XE block occupies 64 KiB at `0x1002_0000` in NXD-1. Context register
blocks start at `0x0000` and are 4 KiB apart; four contexts occupy
`0x0000-0x3FFF`. Global registers start at `0xF000`. Offsets between the context
area and the global area are reserved.

All registers are 32-bit, little-endian, and word-aligned. A 64-bit field is
split into a low and high word. Software writes the high word first and the low
word last; the low-word write commits the pair. Reads return the current value.
Reserved offsets return `SLVERR`; reserved bits read as zero and ignore writes.

#### 5.7.1 Global registers

| Offset | Name | Access | Description |
| ---: | --- | --- | --- |
| `0xF000` | `VERSION` | RO | Bits 7:0 major, 15:8 minor |
| `0xF004` | `CAPABILITIES0` | RO | Bit 0 NGR, 1 NDP, 2 NVX, 3 NMX, 4 NMT, 5 NPR, 6 NSY, 7 NDB |
| `0xF008` | `CAPABILITIES1` | RO | Supported engine mask, encoded as descriptor `engine_mask` |
| `0xF00C` | `CAPABILITIES2` | RO | Bit 0 range checker, 1 IOMMU, 2 secure contexts, 3 preemption |
| `0xF010` | `CONTEXT_COUNT` | RO | Number of contexts |
| `0xF014` | `QUEUE_MAX_ENTRIES` | RO | Maximum entries per ring |
| `0xF018` | `GLOBAL_CTRL` | RW | Bit 0 enable, bit 1 freeze |
| `0xF01C` | `GLOBAL_STATUS` | RO | Bit 0 ready, 1 busy, 2 fault |
| `0xF020` | `GLOBAL_IRQ_STATUS` | RW1C | Bit 0 context error summary, 1 fatal |
| `0xF024` | `GLOBAL_IRQ_ENABLE` | RW | Same bits as status |
| `0xF028` | `GLOBAL_ERROR_STATUS` | RW1C | Bit 0 internal, 1 queue memory, 2 fabric |
| `0xF02C` | `GLOBAL_ERROR_INFO` | RO | Block-specific detail |
| `0xF030` | `COUNTER_CONTROL` | RW | Bit 0 enable, 1 clear |
| `0xF040` | `DESCRIPTOR_COUNT_LO` | RO | Accepted descriptors, low word |
| `0xF044` | `DESCRIPTOR_COUNT_HI` | RO | High word |
| `0xF048` | `COMPLETION_COUNT_LO` | RO | Published completions, low word |
| `0xF04C` | `COMPLETION_COUNT_HI` | RO | High word |
| `0xF050` | `ERROR_COUNT_LO` | RO | Fault records, low word |
| `0xF054` | `ERROR_COUNT_HI` | RO | High word |

`GLOBAL_CTRL`, `GLOBAL_IRQ_ENABLE`, `GLOBAL_IRQ_STATUS`, and
`GLOBAL_ERROR_STATUS` are writable only by NUL-R M-mode firmware or a secure
monitor. An authenticated debug agent may
read global status but must not program global control. Writes from any other
agent return `SLVERR`.

#### 5.7.2 Per-context registers

Context `n` starts at `0x1002_0000 + 0x1000 * n`.

| Offset | Name | Access | Description |
| ---: | --- | --- | --- |
| `0x000` | `CTRL` | RW | Bit 0 enable, 1 completion IRQ, 2 error IRQ, 3 abort on error, 4 reset queues (self-clearing) |
| `0x004` | `STATUS` | RO | Bits 7:5 state (0 disabled, 1 idle, 2 busy, 3 stalled, 4 fault); bits 0-4 are decoded flags derived from the state (enabled, busy, idle, stalled, fault); bits 31:8 reserved |
| `0x008` | `ERROR_STATUS` | RW1C | Bit 0 bad config, 1 queue full, 2 bad descriptor, 3 address, 4 permission, 5 dependency, 6 timeout, 7 engine fault, 8 internal, 9 stalled |
| `0x00C` | `ERROR_INFO` | RO | Bits 15:0 status, 31:16 detail |
| `0x010` | `SQ_BASE_LO` | RW | SQ base low word |
| `0x014` | `SQ_BASE_HI` | RW | SQ base high word |
| `0x018` | `SQ_SIZE` | RW | SQ entries, power of two |
| `0x01C` | `SQ_HEAD` | RO | Consumer index |
| `0x020` | `SQ_TAIL` | RW | Producer index; write is the doorbell |
| `0x024` | `CQ_BASE_LO` | RW | CQ base low word |
| `0x028` | `CQ_BASE_HI` | RW | CQ base high word |
| `0x02C` | `CQ_SIZE` | RW | CQ entries, power of two |
| `0x030` | `CQ_HEAD` | RW | Consumer index; software returns slots |
| `0x034` | `CQ_TAIL` | RO | Producer index |
| `0x038` | `CQ_CTRL` | RW | Bits 15:0 threshold, bit 16 threshold IRQ enable |
| `0x03C` | `CQ_STATUS` | RO | Bits 15:0 occupancy, 16 full, 17 empty |
| `0x040` | `IRQ_STATUS` | RW1C | Bit 0 completion, 1 error, 2 threshold |
| `0x044` | `IRQ_ENABLE` | RW | Same bits as status |
| `0x048` | `TIMEOUT_MS` | RW | Context watchdog; 0 disables |
| `0x04C` | `SEQUENCE` | RO | Last accepted sequence; resets to `0xFFFF_FFFF` (none accepted) |
| `0x050` | `INFLIGHT_COUNT` | RO | Accepted descriptors not yet completed, including queued but undispatched entries |
| `0x060` | `WINDOW0` | RW | Window 0, 32 bytes |
| `0x080` | `WINDOW1` | RW | Window 1, 32 bytes |
| `0x0A0` | `WINDOW2` | RW | Window 2, 32 bytes |
| `0x0C0` | `WINDOW3` | RW | Window 3, 32 bytes |
| `0x0E0` | `ASID` | RW | Address-space identifier |
| `0x0E4` | `SEC_DOMAIN` | RW | Security domain |
| `0x0E8` | `PRIVILEGE` | RW | 0=U, 1=S, 2=M, 3=secure |
| `0x0EC` | `ENGINE_MASK` | RW | Allowed engines |
| `0x0F0` | `CONTEXT_ID` | RO | Context number |
| `0x0F4` | `CAPABILITIES` | RO | Same class bits as `CAPABILITIES0` |
| `0x0F8` | `ACTIVE_GRAPH_COUNT` | RO | Active NUL-D graphs |
| `0x0FC` | reserved | — | Must read zero |

Window register layout, relative to the window base:

| Offset | Name | Description |
| ---: | --- | --- |
| `+0x00` | `BASE_LO` | Base low word |
| `+0x04` | `BASE_HI` | Base high word |
| `+0x08` | `LIMIT_LO` | Limit low word, exclusive |
| `+0x0C` | `LIMIT_HI` | Limit high word |
| `+0x10` | `PERMISSIONS` | Bit 0 read, 1 write, 2 execute, 3 privileged, 4 secure |
| `+0x14` | `ENABLE` | Bit 0 enable |
| `+0x18` | reserved | Must be zero through `+0x1F` |

Window base and limit must be 4 KiB aligned. `LIMIT` must be greater than
`BASE`. A window with `ENABLE=0` is ignored. In NXD-1, the high words must be
zero.

#### 5.7.3 Access rules

- `CTRL.ENABLE` may be written at any time. Clearing it stops accepting
  doorbells and dispatching new descriptors for that context. Descriptors
  already executing may complete; accepted-but-not-dispatched descriptors
  remain queued. Software must cancel or drain them before reprogramming the
  context.
- `CTRL` bits other than `ENABLE`, queue base/size, windows, `ASID`,
  `SEC_DOMAIN`, `PRIVILEGE`, and `ENGINE_MASK` may be written only while
  `CTRL.ENABLE=0`. A write while enabled is ignored and sets
  `ERROR_STATUS.BAD_CONFIG`.
- `CTRL.RESET_QUEUES` is writable only while `CTRL.ENABLE=0`. Writing 1 resets
  `SQ_HEAD`, `SQ_TAIL`, `CQ_HEAD`, and `CQ_TAIL` to zero, clears queue state,
  and sets `SEQUENCE` to `0xFFFF_FFFF`. The bit is self-clearing. A write while
  `INFLIGHT_COUNT != 0` or
  `ACTIVE_GRAPH_COUNT != 0` is ignored and sets `ERROR_STATUS.BAD_CONFIG`.
- `CQ_HEAD` is writable in both enabled and disabled states so software can
  drain completions after disabling. `SQ_TAIL` is a doorbell and follows the
  acceptance rule below.
- A doorbell is accepted only when `GLOBAL_CTRL.ENABLE=1`,
  `GLOBAL_CTRL.FREEZE=0`, and `CTRL.ENABLE=1`; otherwise it is ignored and sets
  `ERROR_STATUS.BAD_CONFIG`.
- `SQ_TAIL` must be within `[SQ_HEAD, SQ_HEAD + SQ_SIZE]`. A value outside that
  range sets `ERROR_STATUS.QUEUE_FULL` and is not accepted.
- `CQ_HEAD` may advance up to `CQ_TAIL`. A value beyond `CQ_TAIL` is ignored and
  sets `ERROR_STATUS.BAD_CONFIG`.
- `ERROR_STATUS` and `IRQ_STATUS` are write-one-to-clear. Writing zero has no
  effect.
- `TIMEOUT_MS` is a 32-bit millisecond count. A write while a descriptor is in
  flight takes effect at the next descriptor boundary.
- Global registers are accessible only to NUL-R M-mode firmware or a secure
  monitor. An authenticated debug agent may read global status but must not
  program global control.
- Context 0 is M-mode firmware only. Contexts 1 through `CONTEXT_COUNT-1` may be
  programmed by an S-mode kernel driver when PMP permits access to the NUL-XE
  register block and the context is not marked secure. A context with
  `PRIVILEGE=3` or a secure `SEC_DOMAIN` is M-mode/secure-monitor only.
- A userspace doorbell mapping, if provided, exposes only `SQ_TAIL`.
- `GLOBAL_CTRL.ENABLE=0` stops accepting doorbells and stops dispatching new
  descriptors for all contexts. Descriptors already executing may complete;
  accepted-but-not-dispatched descriptors remain queued. Software must disable
  individual contexts and drain them before clearing the global enable.
  `ENABLE=0` takes precedence over `FREEZE=1`.
- `GLOBAL_CTRL.FREEZE=1` stops accepting new doorbells but continues dispatching
  already-accepted descriptors until the queues are empty. It does not reset
  queue or context state.
- `STATUS` bits 7:5 state values: 0 disabled, 1 idle, 2 busy, 3 stalled, 4 fault.
  Bits 0-4 are decoded flags, not independent state.

## 6. Completion record

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 64 | `descriptor_id` |
| `0x08` | 32 | `sequence` |
| `0x0C` | 16 | `status` |
| `0x0E` | 8 | `engine_id` |
| `0x0F` | 8 | `flags` |
| `0x10` | 64 | `timestamp` |
| `0x18` | 16 | `fault_code` |
| `0x1A` | 16 | `fault_info` |
| `0x1C` | 32 | `bytes_done` |

`timestamp` is a free-running platform counter. Its frequency is a platform
constant. `bytes_done` is meaningful for memory operations and zero otherwise.

### 6.1 Status codes

| Code | Name | Meaning |
| ---: | --- | --- |
| 0 | `OK` | Completed successfully |
| 1 | `BAD_VERSION` | Unsupported major or minor version |
| 2 | `BAD_CLASS` | Unknown class |
| 3 | `BAD_OPCODE` | Unknown opcode for the class |
| 4 | `BAD_LENGTH` | Descriptor length or dimensions invalid |
| 5 | `BAD_ADDRESS` | Address outside the context window or misaligned |
| 6 | `BAD_PERMISSION` | Permission, privilege, or engine mask violation |
| 7 | `BAD_DEPENDENCY` | Missing, cyclic, or cross-context dependency |
| 8 | `NO_RESOURCE` | No engine, buffer, or internal work-queue capacity; SQ/CQ full is reported in `ERROR_STATUS`, not here |
| 9 | `TIMEOUT` | Deadline or watchdog expired |
| 10 | `CANCELED` | Canceled by software or context teardown |
| 11 | `FAULT` | Engine fault; `fault_code` carries detail |
| 12 | `NOT_SUPPORTED` | Class, opcode, or precision not implemented |
| 13 | reserved | Former `QUEUE_FULL`; never appears in a completion record |
| 14 | `INTERNAL` | Internal consistency error |

`fault_code` values are engine-specific and defined in the engine
specification. `fault_info` carries an engine-specific detail word.

### 6.2 Query records

`NDP QUERY` and `NGR QUERY` write a 32-byte graph status record:

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 32 | `graph_id` |
| `0x04` | 16 | `state` |
| `0x06` | 16 | `flags` |
| `0x08` | 32 | `completed_nodes` |
| `0x0C` | 32 | `total_nodes` |
| `0x10` | 64 | `cycles` |
| `0x18` | 32 | `energy_uJ` |
| `0x1C` | 32 | reserved |

Graph states: 0 unknown, 1 admitted, 2 running, 3 complete, 4 faulted,
5 canceled. `completed_nodes`, `cycles`, and `energy_uJ` are snapshots and may
be stale by the time software reads them.

`NPR QUERY_ENERGY` writes a 32-byte energy snapshot:

| Offset | Width | Field |
| --- | ---: | --- |
| `0x00` | 32 | `energy_uJ` |
| `0x04` | 32 | `average_power_mW` |
| `0x08` | 64 | `cycles` |
| `0x10` | 64 | `timestamp` |
| `0x18` | 64 | reserved |

A platform without calibrated energy measurement reports zero in `energy_uJ`
and `average_power_mW`. It must not fabricate a value.

## 7. Contexts

A context is an isolated NUL-XE execution domain. It owns:

- one SQ and one CQ,
- an address-space identifier (ASID),
- a set of address windows and permissions,
- an allowed engine mask,
- a security domain and privilege level,
- error and timeout state,
- a queue of in-flight descriptors.

NXD-1 supports four contexts. Product NUL-X supports at least eight. Context 0
is reserved for firmware/boot use in NXD-1.

### 7.1 Address windows

Each context has four windows. A window has:

- 64-bit base, 4 KiB aligned,
- 64-bit limit (exclusive), 4 KiB aligned and greater than base,
- permissions: read (bit 0), write (bit 1), execute (bit 2), privileged
  (bit 3), secure (bit 4),
- enable bit.

All descriptor addresses, dependency arrays, and queue rings must fall inside a
window with the required permission. NXD-1 checks that upper address bits are
zero and that base/limit do not overflow.

### 7.2 Context creation

The kernel driver:

1. allocates and pins SQ/CQ memory,
2. programs `SQ_BASE`, `SQ_SIZE`, `CQ_BASE`, `CQ_SIZE`,
3. programs address windows, ASID, security domain, and engine mask,
4. writes `CTRL.RESET_QUEUES=1` and waits for it to clear,
5. enables the context.

The context must be disabled during programming. Writes to queue base or size
while enabled are ignored and set `ERROR_STATUS.BAD_CONFIG`.

### 7.3 Context switch

1. Stop accepting doorbells (`CTRL.ENABLE=0`).
2. Wait for `STATUS.BUSY=0` and `INFLIGHT_COUNT=0`, or issue `CANCEL` and wait
   for completion. A queued but undispatched descriptor must be canceled or
   drained; it is not visible in the CQ.
3. Drain or acknowledge all CQ records.
4. Ensure no in-flight DMA remains, or route its completion to the old context.
5. Release pinned buffers.
6. Program the new context, including `CTRL.RESET_QUEUES=1`.
7. Flush the address checker's translation/range cache.
8. Re-enable.

NXD-1 does not support switching a context with an in-flight descriptor. The
driver must cancel and drain first.

## 8. Cancellation, timeout, and preemption

### 8.1 Cancellation

- `NDP CANCEL` targets a graph ID and cancels its in-flight descriptors.
  Driver-level cancellation may target a 32-bit sequence. Descriptor-ID
  cancellation is deferred to a later revision.
- Cancellation is cooperative: the command processor stops dispatching new
  work and asks the engine to stop at a safe point.
- A canceled descriptor produces `CANCELED` unless it already completed.
- If cancellation occurs after a partial memory write, the record still says
  `CANCELED` and `bytes_done` is non-zero; software must treat the output as
  invalid. If the engine cannot stop safely, it reports `FAULT` instead.
- Cancellation is idempotent. A second cancel for the same graph or sequence
  has no additional effect.
- NXD-1 cancels at descriptor boundaries only. A long DMA may be aborted at a
  burst boundary.

### 8.2 Timeout

- `TIMEOUT` is a per-context watchdog in milliseconds; 0 disables it.
- `deadline_ms` is a per-descriptor hint; missing it produces `TIMEOUT` only if
  the context watchdog is enabled and the descriptor has not completed.
- A timeout stops the descriptor, records the fault, and may reset the target
  engine if it cannot be quiesced.

### 8.3 Preemption and priority

- `priority` is 0-255; higher values are serviced first.
- NXD-1 uses fixed priority with round-robin aging within a priority.
- Product NUL-X may add time-slicing.
- Preemption points are descriptor boundaries, graph-node boundaries, and
  long-memory-operation chunk boundaries.
- No preemption is allowed while an engine is in an unrecoverable state.
- A preempted descriptor may be re-queued with its original sequence and ID
  only if it has not modified memory. Otherwise it completes with `CANCELED`
  and `bytes_done`, and software must retry from a clean output buffer.

## 9. Memory ordering

- A descriptor fetch is a read. After validation, the descriptor is immutable.
- `FENCE_BEFORE` orders prior memory operations before the descriptor's
  operations.
- `FENCE_AFTER` orders the descriptor's writes before its completion record.
- Doorbell writes use release semantics.
- Completion observation uses acquire semantics.
- Same-`stream_id` descriptors with `ORDERED` execute in sequence order.
- Different streams may execute concurrently.
- Memory operations from different contexts are isolated by address windows and
  must not be ordered unless a shared synchronization object is used.
- The fabric may reorder responses; the descriptor's fences define the
  software-visible order.

## 10. Versioning and capabilities

- `version_major` must match the implementation's supported major version.
- `version_minor` may be lower than or equal to the implementation's minor
  version.
- Capability registers report supported classes, opcodes, precisions, queue
  sizes, context count, and features.
- Unknown classes/opcodes return `NOT_SUPPORTED`.
- A future extension must use a new class or opcode, not a reinterpretation of
  an existing field.
- Reserved bits must be zero; a non-zero reserved field returns
  `BAD_VERSION` in v1.0.

## 11. Driver and runtime interface

### 11.1 Kernel driver

Responsibilities:

- create/destroy contexts,
- allocate and pin queue memory,
- program base/size/window registers,
- map a doorbell page or provide an ioctl,
- handle completion/error interrupts,
- enforce process isolation,
- cancel and drain on teardown,
- expose capabilities.

Proposed ioctls:

| ioctl | Purpose |
| --- | --- |
| `NULXE_GET_CAPS` | Return class/opcode/precision capabilities |
| `NULXE_CTX_CREATE` | Create a context with windows and engine mask |
| `NULXE_CTX_DESTROY` | Quiesce, cancel, and destroy |
| `NULXE_QUEUE_SETUP` | Program SQ/CQ base and size |
| `NULXE_SUBMIT` | Doorbell with a tail value |
| `NULXE_WAIT` | Wait for completion or timeout |
| `NULXE_CANCEL` | Cancel a sequence or descriptor |
| `NULXE_GET_ERROR` | Read the last fault record |

### 11.2 Userspace runtime

- builds descriptors,
- manages buffer lifetimes,
- submits work,
- waits on completion,
- translates errors into runtime status,
- falls back to CPU execution when a capability is missing.

Userspace must not program queue base registers directly. It may map a
doorbell page only if the kernel explicitly allows it; the default is an ioctl.

## 12. Security and validation

Every descriptor is validated before dispatch:

1. version and descriptor length,
2. class and opcode,
3. `context_id` must match the queue context; `graph_id` is checked for
   validity; `sequence` must be strictly newer than the context's `SEQUENCE`
   register using modulo-2^32 comparison,
4. all addresses and lengths against windows,
5. alignment and overflow,
6. permissions, privilege, and security domain; descriptor privilege must not
   exceed the context privilege, and the security domain must match,
7. engine mask,
8. dependency existence, context, duplicate ID, and cycle,
9. queue slot; `completion_slot` must be zero in v1.0,
10. reserved bits.

An address field is validated only when the operation uses it. An unused address
field must be zero and is not treated as a window violation. A zero
`dep_list_addr` is valid when `dep_count=0`.

A duplicate or older `sequence` is rejected with `BAD_DEPENDENCY` and does not
advance `SEQUENCE`. A 32-bit wrap is handled by serial arithmetic, not by a
signed comparison. `SEQUENCE` resets to `0xFFFF_FFFF`, so sequence 0 is the
conventional first value.

The descriptor itself must be inside the context's SQ window. A descriptor
whose data addresses overlap the SQ or CQ ring is rejected unless the class is
an explicit queue operation; this prevents an engine from corrupting queue
state.

Validation is fail-closed: an invalid descriptor is not partially executed.
The command processor writes a fault record and does not dispatch to the
engine.

A descriptor cannot:

- access memory outside its context windows,
- program another context's queues,
- change its own security domain,
- bypass a secure monitor,
- use an engine not in its allowed mask,
- create a dependency cycle,
- make the command processor write outside the CQ.

## 13. Verification requirements

- Descriptor field encode/decode tests for every class and boundary value.
- Queue wrap, full, empty, and simultaneous doorbell tests.
- Invalid descriptor tests for every status code.
- Address-window violation and overflow tests.
- Dependency ordering and cycle rejection tests.
- Cancellation and timeout tests at each safe point.
- Context switch with in-flight and drained queues.
- Interrupt coalescing and clear tests.
- Memory-ordering litmus tests for doorbell and completion.
- Randomized descriptor fuzzing against a reference model.
- Formal properties for queue ownership, no overwrite, and no out-of-window
  access.

The system-level matrix is in
[`VERIFICATION_REQUIREMENTS.md`](../specifications/VERIFICATION_REQUIREMENTS.md).

## 14. Open issues

- The exact hardware cost of descriptor fetch and validation is unmodelled.
- `completion_slot` is ignored in v1.0 and may be removed in a later revision.
- The dependency list format is an array of IDs; a token-based form may be
  better for large graphs.
- Doorbell overhead versus a custom instruction is unmeasured.
- NXD-1 has no IOMMU; range checking is weaker than page-level isolation.
- Preemption is descriptor-boundary only in NXD-1.
- The driver ioctl names are provisional.
