# NUL-X interface specification

Revision 1.0, 2026-12-02.

This document defines the common signal conventions and the block-level
interfaces of NUL-X. Every interface has a clock, reset, protocol, latency
expectation, backpressure rule, error path, interrupt path, power behaviour,
security metadata, and verification requirement.

No block may assume a signal or ordering that is not defined here or in its
block specification.

## 1. Common conventions

### 1.1 Clock and reset

| Signal | Direction | Width | Meaning |
| --- | --- | ---: | --- |
| `clk_i` | Input | 1 | Block clock |
| `rst_ni` | Input | 1 | Asynchronous assert, synchronous de-assert, active low |
| `clk_en_i` | Input | 1 | Clock enable from EPM; 0 gates the block clock |
| `pwr_ok_i` | Input | 1 | Power domain is stable |
| `isolate_i` | Input | 1 | Outputs are isolated; block must not drive the fabric |
| `retain_i` | Input | 1 | Retain state across a power transition (product only) |
| `test_mode_i` | Input | 1 | Test mode; disables normal security checks only under test |
| `scan_en_i` | Input | 1 | Scan enable (Phase 7 DFT) |

A block must not emit `valid` while `rst_ni=0`, `pwr_ok_i=0`, or
`isolate_i=1`. A block must tolerate `clk_en_i=0` without losing architectural
state unless it is being power-gated.

### 1.2 Valid/ready

- `valid` is asserted by the sender and held until `ready`.
- `ready` may be asserted independently.
- Payload is stable while `valid=1` and `ready=0`.
- A transfer occurs when `valid=1` and `ready=1`.
- A receiver must not assert `ready` for a response it cannot store.
- A sender must not wait for a response before accepting a new request unless
  its outstanding limit is reached.

### 1.3 Fault and error

| Signal | Direction | Width | Meaning |
| --- | --- | ---: | --- |
| `fault_valid_o` | Output | 1 | A fault event is valid |
| `fault_code_o` | Output | 16 | Fault code |
| `fault_info_o` | Output | 32 | Block-specific detail |
| `fault_ready_i` | Input | 1 | Fault record accepted |
| `fatal_o` | Output | 1 | Unrecoverable fault |

A fault event is a single-cycle pulse or a valid/ready record, as specified by
the block. A fatal fault must reach the EPM and NUL-R error path.

### 1.4 Interrupts

| Signal | Direction | Width | Meaning |
| --- | --- | ---: | --- |
| `irq_o` | Output | 1 | Level-sensitive interrupt |
| `irq_ack_i` | Input | 1 | Controller has claimed the interrupt |
| `irq_id_o` | Output | 8 | Source ID where needed |

An interrupt source remains asserted until its cause is cleared. A controller
must not lose an interrupt that asserts while masked; it becomes pending.

### 1.5 Security metadata

| Signal | Direction | Width | Meaning |
| --- | --- | ---: | --- |
| `priv_i` | Input | 2 | 0=U, 1=S, 2=M, 3=secure |
| `sec_domain_i` | Input | 8 | Security domain |
| `secure_boot_done_i` | Input | 1 | Boot chain completed |
| `debug_auth_i` | Input | 1 | Debug is authenticated |
| `access_fault_o` | Output | 1 | Security violation detected |

Metadata travels with a request. The receiver enforces it; the sender does not
self-authorize.

### 1.6 Power quiesce

| Signal | Direction | Width | Meaning |
| --- | --- | ---: | --- |
| `quiesce_req_i` | Input | 1 | Stop accepting new work and drain |
| `quiesce_ack_o` | Output | 1 | Block is idle and safe to gate/isolate |
| `idle_o` | Output | 1 | No outstanding work |
| `pwr_state_o` | Output | 2 | 0=off, 1=on, 2=retained, 3=transition |

A block must assert `quiesce_ack_o` only when it has no outstanding requests,
responses, or internal state that would be lost.

## 2. NUL-Fabric master interface

| Signal | Direction | Width | Notes |
| --- | --- | ---: | --- |
| `m_req_valid_o` | Output | 1 | Request valid |
| `m_req_ready_i` | Input | 1 | Slave/crossbar ready |
| `m_req_addr_o` | Output | 32/64 | Byte address |
| `m_req_write_o` | Output | 1 | 1=write |
| `m_req_wdata_o` | Output | 64 | Write data |
| `m_req_wstrb_o` | Output | 8 | Byte enables |
| `m_req_id_o` | Output | 4/8 | Transaction ID |
| `m_req_len_o` | Output | 8 | Beats minus one |
| `m_req_qos_o` | Output | 2/3 | QoS |
| `m_req_ctx_o` | Output | 4/8 | NUL-XE context; 0 for non-XE masters |
| `m_req_sec_o` | Output | 8 | Security domain |
| `m_req_priv_o` | Output | 2 | Privilege |
| `m_req_cache_o` | Output | 2/3 | Cacheability |
| `m_rsp_valid_i` | Input | 1 | Response valid |
| `m_rsp_ready_o` | Output | 1 | Master can accept |
| `m_rsp_rdata_i` | Input | 64 | Read data |
| `m_rsp_id_i` | Input | 4/8 | Matching ID |
| `m_rsp_status_i` | Input | 2 | OKAY/SLVERR/DECERR |
| `m_rsp_last_i` | Input | 1 | Last beat |

A master must not issue a request with an ID that is still outstanding. A
master must accept every response it is offered when `m_rsp_ready_o=1`.

## 3. NUL-Fabric slave interface

The slave interface is the mirror of the master interface:

- `s_req_valid_i`, `s_req_ready_o`, `s_req_*`,
- `s_rsp_valid_o`, `s_rsp_ready_i`, `s_rsp_*`.

A slave must return exactly one response per request. A slave must not assert
`s_rsp_valid_o` without a request. A slave may backpressure requests
indefinitely but must not deadlock the response channel.

## 4. NUL-R subsystem interface

| Signal | Direction | Width | Notes |
| --- | --- | ---: | --- |
| `clk_i`, `rst_ni` | Input | 1 | Core clock/reset |
| `boot_addr_i` | Input | 64 | Reset vector |
| `hart_id_i` | Input | 64 | 0 |
| `time_i` | Input | 64 | CLINT time |
| `irq_m_ext_i` | Input | 1 | Machine external |
| `irq_m_timer_i` | Input | 1 | Machine timer |
| `irq_m_soft_i` | Input | 1 | Machine software |
| `irq_s_ext_i` | Input | 1 | Supervisor external |
| `irq_s_timer_i` | Input | 1 | Supervisor timer |
| `irq_s_soft_i` | Input | 1 | Supervisor software |
| `debug_req_i` | Input | 1 | Debug request |
| `debug_auth_i` | Input | 1 | Debug authenticated |
| `debug_rsp_o` | Output | 1 | Debug response |
| `m_*` | Both | — | Fabric master |
| `fault_*` | Output | — | Fault event |
| `wfi_o` | Output | 1 | Core is in WFI |
| `idle_o` | Output | 1 | No outstanding transactions |
| `quiesce_req_i` / `quiesce_ack_o` | Input/Output | 1 | Power quiesce |

Latency: the core may stall on instruction or data memory. The wrapper must
not assume a fixed latency. Backpressure: the fabric may hold `ready` low
indefinitely. Error: a fabric error becomes a load/store access fault.

## 5. NUL-E0 interface

Same as NUL-R minus MMU/FPU/debug signals:

- `boot_addr_i`, `time_i`, `irq_m_timer_i`, `irq_m_soft_i`,
- fabric master,
- `fault_*`, `idle_o`, `quiesce_*`,
- `reset_i` from EPM.

NUL-E0 has no PLIC context and no external interrupt in NXD-1.

## 6. NUL-XE interface

### 6.1 Register slave

The NUL-XE register block is a fabric slave at `0x1002_0000`. It accepts
32-bit reads/writes, returns `SLVERR` for invalid access, and never blocks the
fabric indefinitely.

### 6.2 Descriptor master

NUL-XE has a fabric master for:

- descriptor fetch (128-byte reads),
- dependency list reads,
- completion writes (32-byte writes),
- optional graph metadata reads.

The master uses the same NUL-Fabric protocol. Descriptor fetch may be split
into 16 64-bit beats; the command processor must tolerate interleaving with
other masters.

### 6.3 Engine command interface

| Signal | Direction | Width | Notes |
| --- | --- | ---: | --- |
| `cmd_valid_o` | Output | 1 | Command valid |
| `cmd_ready_i` | Input | 1 | Engine ready |
| `cmd_class_o` | Output | 8 | NUL-XE class |
| `cmd_opcode_o` | Output | 8 | Opcode |
| `cmd_descriptor_id_o` | Output | 64 | Descriptor ID |
| `cmd_graph_addr_o` | Output | 64 | Graph address for NDP |
| `cmd_completion_addr_o` | Output | 64 | Completion address |
| `cmd_context_o` | Output | 16 | Context |
| `cmd_engine_mask_o` | Output | 32 | Target engines |
| `cmd_done_i` | Input | 1 | Engine completed |
| `cmd_status_i` | Input | 16 | Completion status |
| `cmd_fault_i` | Input | 32 | Fault detail |

The command interface is a simple valid/ready transfer. A command is accepted
only when the engine can guarantee a completion or fault response.

### 6.4 Interrupts

- `irq_completion_o`: level-sensitive, set when a completion record is
  published and `COMPLETION_IRQ` or CQ threshold is active.
- `irq_error_o`: level-sensitive, set on any fault record.
- Both are cleared by the handler through the register block.

### 6.5 Power

- `idle_o` when no descriptor is in flight.
- `quiesce_req_i` stops new doorbells and drains.
- `quiesce_ack_o` when all queues are quiescent.

## 7. NUL-D interface

| Signal | Direction | Width | Notes |
| --- | --- | ---: | --- |
| `cmd_*` | Input | — | From NUL-XE |
| `m_*` | Both | — | Fabric master |
| `done_o` | Output | 1 | Graph completed |
| `status_o` | Output | 16 | Completion status |
| `fault_*` | Output | — | Fault event |
| `perf_*` | Output | — | Counters |
| `idle_o` | Output | 1 | No active graph |
| `quiesce_*` | Both | 1 | Power quiesce |

NUL-XE validates the graph header, tables, config blocks, and completion address
against the context windows before issuing `cmd_*`; NUL-D does not receive window
registers and is not the isolation boundary.

NUL-D does not take interrupts. It reports through NUL-XE completion records.

## 8. DMA interface

| Signal | Direction | Width | Notes |
| --- | --- | ---: | --- |
| `reg_*` | Both | — | Register slave at `0x1006_0000` |
| `m_*` | Both | — | Fabric master |
| `cmd_*` | Input | — | NMT command from NUL-XE |
| `done_o` | Output | 1 | Transfer complete |
| `error_o` | Output | 1 | Transfer error |
| `irq_done_o` | Output | 1 | Completion interrupt |
| `irq_error_o` | Output | 1 | Error interrupt |
| `idle_o` | Output | 1 | No active channel |
| `quiesce_*` | Both | 1 | Power quiesce |

A DMA channel must not start a transfer until its descriptor has been validated
against the context window.

## 9. Memory interface

SRAM and ROM slaves use the NUL-Fabric slave interface. Additional signals:

| Signal | Direction | Width | Notes |
| --- | --- | ---: | --- |
| `ecc_corrected_o` | Output | 1 | Corrected error |
| `ecc_uncorrected_o` | Output | 1 | Uncorrectable error |
| `ecc_addr_o` | Output | 32/64 | Error address |
| `ecc_syndrome_o` | Output | 8 | Syndrome |

An uncorrectable error returns `SLVERR` and raises a fault. A corrected error
returns `OKAY` and increments a counter.

## 10. EPM interface

| Signal | Direction | Width | Notes |
| --- | --- | ---: | --- |
| `reg_*` | Both | — | Register slave |
| `clk_en_o` | Output | N | Per-block clock enables |
| `pwr_req_o` | Output | N | Per-domain power requests |
| `pwr_ack_i` | Input | N | Power state acknowledged |
| `quiesce_req_o` | Output | N | Per-block quiesce |
| `quiesce_ack_i` | Input | N | Per-block quiesce |
| `reset_ctrl_o` | Output | N | Per-block reset |
| `thermal_i` | Input | — | Temperature sensor |
| `fault_*` | Output | — | Fault event |
| `irq_o` | Output | 1 | Thermal/error interrupt |

The EPM must not remove a clock or power until the corresponding quiesce
acknowledgement is received.

## 11. CLINT and PLIC interfaces

CLINT:

- register slave,
- `mtime_i` or internal counter,
- `irq_m_timer_o`, `irq_m_soft_o`, `irq_s_timer_o`, `irq_s_soft_o`.

PLIC:

- register slave,
- `irq_src_i[31:0]`,
- `irq_m_ext_o`, `irq_s_ext_o`,
- claim/complete handshake through registers.

Interrupt sources are level-sensitive. A source that remains asserted after
completion re-pends.

NXD-1 PLIC source assignment:

| Source | Source | Destination |
| ---: | --- | --- |
| 1 | UART | NUL-R M/S |
| 2 | NUL-XE completion | NUL-R M/S |
| 3 | NUL-XE error | NUL-R M |
| 4 | DMA completion | NUL-R M/S |
| 5 | DMA error | NUL-R M |
| 6 | EPM thermal (optional) | NUL-R M |
| 7 | EPM error | NUL-R M |
| 8 | NUL-D fatal hardware error | NUL-R M |
| 9-31 | Reserved | — |

A NUL-D descriptor or graph error is reported through the NUL-XE error source
(3). Source 8 is reserved for a fatal NUL-D hardware error that cannot be
reported through a completion record.

## 12. Debug interface

| Signal | Direction | Width | Notes |
| --- | --- | ---: | --- |
| `jtag_tck_i`, `jtag_tms_i`, `jtag_tdi_i`, `jtag_tdo_o` | Both | 1 | JTAG |
| `debug_auth_i` | Input | 1 | Debug lock state |
| `debug_req_o` | Output | 1 | Request to NUL-R |
| `debug_rsp_i` | Input | 1 | Response |
| `trace_valid_o` | Output | 1 | Trace record valid |
| `trace_data_o` | Output | 64 | Trace payload |
| `trace_ready_i` | Input | 1 | Trace sink ready |

Debug accesses are subject to PMP and context windows. A locked debug port must
not drive `debug_req_o`.

Trace is optional. If the selected NUL-R implementation has no trace interface,
`trace_valid_o` is tied low and `trace_data_o` is zero; trace is then
simulation-only.

## 13. Latency and backpressure expectations

| Path | Expectation |
| --- | --- |
| NUL-R to private SRAM | Lowest latency; implementation-defined |
| NUL-R to shared SRAM | Fabric latency plus SRAM latency |
| NUL-XE descriptor fetch | 16 beats of 64-bit data; may be interleaved |
| NUL-XE completion write | 4 beats of 64-bit data |
| DMA burst | Up to 16 beats; may be split by the fabric |
| MMIO | Device-defined; may be slow |
| Interrupt | Asynchronous; no fixed latency |

No block may assume a zero-wait response. Every block must tolerate
backpressure indefinitely and must not create a combinational path from
`ready` to `valid` that forms a loop.

## 14. Verification requirements

- Protocol assertions for every valid/ready interface.
- Reset and isolation behavior.
- Quiesce with outstanding traffic.
- Error response and fault propagation.
- Interrupt set/clear/claim.
- Security metadata propagation.
- CDC assertions for every asynchronous crossing.
- Latency/backpressure stress tests.
- Formal checks for no response loss and no combinational loop.

## 15. Open issues

- Exact port lists for the CVA6 wrapper depend on the selected CVA6 release.
- NUL-E0 and NUL-D interfaces are architectural, not RTL.
- Product fabric widths and virtual channels are not fixed.
- Debug transport details depend on the selected DTM.
