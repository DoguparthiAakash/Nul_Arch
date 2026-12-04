# NUL-Fabric interconnect architecture

Revision 1.0, 2026-12-02.

NUL-Fabric is the on-chip communication system for NUL-X. It carries memory
requests, responses, interrupts as sideband signals, and power/security
metadata. This document defines the protocol, NXD-1 topology, arbitration, flow
control, ordering, error handling, and verification requirements.

## 1. Design goals

- simple enough to verify for NXD-1,
- scalable to a product mesh without changing the agent interface,
- explicit request/response separation,
- bounded outstanding transactions,
- no combinational loops through agents,
- deadlock-free by construction,
- observable bandwidth, latency, and errors,
- isolation metadata carried with every request.

## 2. Topology

### 2.1 NXD-1

NXD-1 uses a 4x4 crossbar.

Masters:

1. NUL-R (instruction and data),
2. NUL-E0,
3. DMA,
4. NUL-XE/NUL-D.

The NUL-R wrapper merges the core's instruction and data ports into one fabric
master. NUL-XE and NUL-D share the fourth master port through a small arbiter:
NUL-XE has priority for descriptor fetch and completion writes, while NUL-D
uses the port for graph metadata and scratchpad traffic. The arbiter must not
allow continuous descriptor fetch to starve NUL-D indefinitely; it uses aging or
a bounded burst.

Slaves:

1. boot ROM,
2. SRAM (private and shared),
3. MMIO (CLINT, PLIC, XE, UART, debug, EPM, DMA, NUL-D, counters),
4. DRAM/SPI external window.

The crossbar is fully connected for the four masters and four slaves. Each
master has one request port and one response port. Each slave has one request
port and one response port. Arbitration is per slave.

### 2.2 Product

The product may use:

- a hierarchical crossbar for small configurations,
- a 2D mesh with XY routing for larger configurations,
- a ring for a small number of agents if modelling shows it is better.

The agent-facing protocol is the same. The topology is selected after modelling
bandwidth, latency, area, and wiring. A mesh is not automatically better than a
crossbar.

## 3. Protocol

### 3.1 Channels

Each master/slave connection has:

- a request channel (master to slave),
- a response channel (slave to master).

The channels are independent and may make progress concurrently.

### 3.2 Request fields

| Field | NXD-1 width | Product width | Meaning |
| --- | ---: | ---: | --- |
| `addr` | 32 | 64 | Byte address |
| `write` | 1 | 1 | 1 = write, 0 = read |
| `wdata` | 64 | 64/128 | Write data per beat |
| `wstrb` | 8 | 8/16 | Byte enables |
| `id` | 4 | 8 | Transaction ID |
| `len` | 8 | 8 | Beats minus one, max 15 |
| `qos` | 2 | 3 | Service class |
| `ctx` | 4 | 8 | NUL-XE context; 0 for non-XE masters |
| `sec` | 8 | 8 | Security domain |
| `priv` | 2 | 2 | 0=U, 1=S, 2=M, 3=secure |
| `cache` | 2 | 3 | Cacheability hint |
| `user` | 0 | 8 | Optional sideband |

`len=0` is a single beat. A burst must not cross a 4 KiB boundary unless the
slave explicitly supports it.

### 3.3 Response fields

| Field | NXD-1 width | Product width | Meaning |
| --- | ---: | ---: | --- |
| `rdata` | 64 | 64/128 | Read data per beat |
| `id` | 4 | 8 | Matches the request |
| `status` | 2 | 2 | OKAY, SLVERR, DECERR |
| `last` | 1 | 1 | Final beat of the response |
| `error_info` | 0 | 8 | Optional detail |

A response always corresponds to exactly one request. A slave must not drop a
request without a response.

### 3.4 Handshake

- `valid` is asserted by the sender and held until `ready`.
- `ready` may be asserted before `valid`.
- Payload fields must remain stable while `valid` is high and `ready` is low.
- A transfer occurs on the cycle where both `valid` and `ready` are high.
- A sender must not wait for a response before issuing another request unless
  its outstanding-transaction limit is reached.

### 3.5 Outstanding transactions

NXD-1:

- NUL-R: up to 8 outstanding reads and 8 outstanding writes,
- NUL-E0: up to 4 and 4,
- DMA: up to 4,
- NUL-XE/NUL-D: up to 8.

The crossbar tracks outstanding responses per master and ID. A master must not
reuse an ID while a transaction with that ID is outstanding.

## 4. Ordering

- Transactions with the same `id` from the same master are ordered.
- Transactions with different IDs may complete out of order.
- A write response means the write has reached the point of coherence defined
  by the slave. For MMIO, it means the device has accepted the write.
- Reads and writes to different slaves have no order unless a fence or
  completion rule establishes it.
- The fabric must not reorder two same-ID transactions.
- The fabric may interleave beats of different IDs.

## 5. Arbitration and QoS

### 5.1 NXD-1

Each slave arbitrates its request port using:

1. fixed priority for a small set of critical requests (debug, error),
2. round-robin among the remaining masters,
3. aging to prevent starvation.

QoS values:

| QoS | Class | Use |
| ---: | --- | --- |
| 0 | best effort | bulk DMA, background |
| 1 | normal | CPU data |
| 2 | latency | CPU instruction fetch, queue doorbell |
| 3 | critical | debug, error, safety |

QoS is a hint. It does not override a full queue or a security violation.

### 5.2 Product

The product adds:

- per-QoS credit pools,
- deadline-aware arbitration,
- bandwidth quotas,
- virtual channels where a single channel would deadlock or violate QoS.

No QoS scheme is claimed to meet a latency bound until it is modelled and
measured.

## 6. Flow control

### 6.1 NXD-1

- Ready/valid handshake with a one-entry skid buffer per channel.
- A slave may backpressure a master indefinitely; the master must not deadlock
  other agents.
- Response channel backpressure must not block request acceptance at the same
  slave if the response buffer has space.
- The crossbar must reserve response space before accepting a request, or
  guarantee that a response can always be returned.

### 6.2 Product

- Credit-based flow control per virtual channel.
- Credits are returned when a buffer slot is freed.
- A sender must not send a beat without a credit.
- Credit counters are sized so that a full round trip does not underflow.
- Credit initialization is part of reset.

## 7. Clock domains and CDC

NXD-1 has one `clk_sys` for the fabric and one `clk_io` for UART. The fabric is
synchronous; UART is behind an asynchronous bridge.

Product domains may include CPU, accelerator, memory, and always-on. Every
crossing uses:

- an async FIFO with Gray-coded pointers for data,
- a two-flop synchronizer for single-bit control,
- a reset synchronizer per domain,
- a documented latency and throughput.

No combinational path crosses a clock domain. No CDC path is left to synthesis
without a constraint and a verification assertion.

## 8. Reset

- Fabric reset is synchronous to `clk_sys`, asserted asynchronously.
- A reset must not corrupt a response already accepted by a master.
- Agents must drain or cancel outstanding transactions before a block reset.
- The reset controller asserts `isolate` before a power domain is removed.
- After reset, all credit counters, outstanding tables, and error registers are
  cleared.

## 9. Deadlock prevention

NUL-Fabric is designed to be deadlock-free:

1. Request and response channels are separate.
2. A response does not depend on a new request from the same agent.
3. The crossbar routes requests combinationally or through a single stage, not
   through a cycle of agents.
4. Each slave accepts a request only when it can eventually return a response.
5. A master with a full response queue stops issuing requests.
6. No agent holds a resource while waiting for a response that requires that
   resource.

For a product mesh:

- use XY routing with a fixed turn model,
- provide separate virtual channels for request and response if needed,
- prove that the routing function is deadlock-free,
- verify with a formal or randomized test.

A ring or mesh with a cycle in the dependency graph is not accepted without a
deadlock proof.

## 10. Errors

| Status | Meaning | Action |
| --- | --- | --- |
| `OKAY` | Success | None |
| `SLVERR` | Slave detected an error | Fault record, interrupt |
| `DECERR` | No slave or address decode error | Fault record, interrupt |

Error handling:

- An error response is delivered exactly once.
- The fabric records the master, address, ID, and security domain.
- A correctable error is counted; an uncorrectable error is fatal to the
  transaction.
- A slave must not return `OKAY` for a write it did not accept.
- A read error must not return stale data as valid.

## 11. Isolation and security

Every request carries `ctx`, `sec`, and `priv`. The slave or an address checker
selects the window set from `ctx` and enforces:

- the context is allowed to access the address,
- the security domain is allowed to access the address,
- the privilege level is sufficient,
- the request does not cross a protected window,
- a debug request is authenticated.

NXD-1 applies the range checker to NUL-XE, NUL-D, and DMA traffic in front of
shared SRAM and the NUL-D scratchpad. NUL-R and NUL-E0 rely on their PMP and the
firmware-locked partition instead; their requests are not subject to the NUL-XE
window table. A master that reaches the range checker without a NUL-XE context
uses `ctx=0` and is checked against the firmware window. Product NUL-X places
the IOMMU in front of accelerator/DMA traffic.

The fabric itself does not grant access; it transports the metadata. A slave
must not rely on the fabric to have checked it.

## 12. Performance counters

Per slave:

- accepted requests,
- accepted writes,
- read/write beats,
- stalled cycles,
- error responses,
- average latency (if a timestamp is available).

Per master:

- issued requests,
- outstanding peak,
- response stalls,
- QoS class distribution.

Counters are 64-bit or saturating 32-bit, readable through the counters block.
They must be clearable and must not overflow silently.

## 13. Verification requirements

- Protocol assertions: stable payload, valid/ready, response exactly once.
- Same-ID ordering and different-ID concurrency.
- Burst boundary and 4 KiB crossing tests.
- Arbitration fairness and starvation tests.
- Full/empty credit and backpressure tests.
- CDC formal checks and async FIFO tests.
- Reset with outstanding transactions.
- Decode error and slave error tests.
- Security metadata propagation tests.
- Deadlock freedom proof or exhaustive small-system test.
- Randomized traffic against a reference model.

## 14. Open issues

- Product topology and virtual-channel count are not selected.
- NXD-1 response buffering depth is not fixed.
- QoS is a hint; latency bounds are not proven.
- The 64-bit product data width may be widened for accelerators.
- The mesh routing and credit scheme require a Phase 2 model.
