# NUL-X security architecture

Revision 1.0, 2026-12-02.

This document defines the security boundaries, trust model, boot chain,
privilege architecture, accelerator and DMA isolation, debug policy, and the
NXD-1 security subset. It does not claim that NXD-1 is a secure product.

## 1. Security goals

NUL-X must eventually provide:

- authenticated boot,
- isolation between firmware, OS, applications, and accelerators,
- memory protection for every agent,
- DMA and accelerator confinement,
- authenticated debug,
- fault containment and reporting,
- a path to attestation and secure update.

NXD-1 provides a **security baseline**, not a production security stack. The
distinction is explicit in Section 10.

## 2. Threat model

### 2.1 Assets

- boot firmware and root-of-trust keys,
- operating-system kernel and drivers,
- application data and cryptographic material,
- NUL-XE queue and descriptor state,
- DMA and accelerator configuration,
- debug and test interfaces,
- power/thermal safety controls.

### 2.2 Adversaries

| Adversary | Capability |
| --- | --- |
| Malicious user process | Can execute U-mode code, submit allowed NUL-XE work |
| Compromised accelerator context | Can issue descriptors within its context |
| Malicious or buggy DMA device | Can attempt arbitrary memory writes |
| External debugger | Can attempt JTAG access |
| Fault injector | Can glitch voltage, clock, or memory |
| Network/IO attacker | Can supply untrusted data or firmware images |
| Insufficient privilege escalation | Can exploit a kernel or firmware bug |

### 2.3 Trust boundaries

1. U-mode application vs S-mode OS.
2. S-mode OS vs M-mode firmware/secure monitor.
3. NUL-XE context vs NUL-XE context.
4. CPU vs accelerator/NUL-D.
5. Debug agent vs the system.
6. On-chip vs external memory and I/O.

## 3. Boot trust model

### 3.1 Production chain

1. Immutable boot ROM executes at reset in M-mode.
2. ROM verifies the first-stage firmware signature with a public key stored in
   one-time-programmable (OTP) memory or a protected region.
3. First-stage firmware verifies the next stage and the OS payload.
4. The secure monitor configures PMP, IOMMU, debug lock, and NUL-XE contexts.
5. The OS starts in S-mode with U-mode available.
6. Secure services run in M-mode or a dedicated secure partition.

The signature algorithm and key hierarchy are product decisions. A candidate is
SHA-256 with ECDSA P-256 or Ed25519, but no algorithm is claimed until it is
implemented and verified.

### 3.2 Anti-rollback and recovery

Production must define:

- firmware version counters,
- anti-rollback policy,
- recovery image authentication,
- key revocation,
- failure behavior when verification fails.

A failed verification must not fall through to unverified code. It must halt,
enter a recovery path, or boot a verified recovery image.

### 3.3 NXD-1 boot

NXD-1 uses:

- an immutable 64 KiB boot ROM,
- a CRC integrity check over the boot image,
- a debug-lock strap,
- no cryptographic signature verification,
- no OTP key store,
- no secure update.

The CRC detects accidental corruption, not a deliberate attacker. NXD-1 must
not be described as securely booting.

## 4. Privilege and memory protection

NUL-R:

- M/S/U modes,
- PMP with 16 entries and 4 KiB granularity,
- Sv39 page tables,
- W^X enforced by page permissions where the OS chooses,
- M-mode firmware locks its own code and the boot ROM before entering S-mode.

NUL-E0 in NXD-1:

- M-mode only,
- no MMU,
- PMP or a fixed address window restricts it to its code/data region,
- it cannot access NUL-R private SRAM or NUL-XE registers.

NUL-XE:

- context ID and ASID,
- four address windows with read/write/execute permissions,
- privilege and security-domain fields,
- engine mask,
- queue base/size registers writable only by the kernel or firmware.

NUL-D:

- graph belongs to one context,
- all graph addresses are validated by NUL-XE before admission,
- the fabric range checker enforces the context windows on NUL-D traffic,
- no access to another context's token pool or completion record.

## 5. Accelerator access control

A descriptor is accepted only if:

- the context is enabled and the queue is valid,
- the descriptor version, class, and opcode are supported,
- every address is inside a permitted window,
- the requested engine is in the context's allowed mask,
- the privilege level is sufficient,
- the security domain matches,
- dependencies are in the same context,
- the descriptor does not overflow a length or stride calculation.

The command processor must validate before dispatch. An engine must not be
asked to validate a descriptor it cannot fully inspect.

An accelerator cannot:

- program another context's queue,
- change its own security domain,
- read the CPU's page tables unless explicitly mapped,
- access debug registers,
- disable PMP, IOMMU, or the EPM safety interlocks.

## 6. DMA isolation

NXD-1:

- DMA descriptors carry a context ID,
- source and destination are checked against the context windows,
- the DMA engine cannot access NUL-R private SRAM,
- a violation aborts the transfer and raises an error,
- completion reports `bytes_done`.

The NXD-1 checker is range-based. It does not provide page-level isolation
within a window. A malicious context that shares a window with another context
could access it; therefore contexts must not share writable windows in NXD-1.

Product:

- RISC-V IOMMU with per-device context,
- two-stage translation,
- page-level permissions,
- IOTLB invalidation,
- fault queue,
- interaction with CPU page tables and cache maintenance.

## 7. Debug and test security

- NXD-1 samples a debug-lock strap at reset.
- When locked, JTAG debug access is denied; only a power-on reset with the
  unlock strap restores it.
- Debug memory accesses are subject to PMP and context windows.
- Debug cannot bypass NUL-XE isolation.
- Trace is disabled or filtered in secure contexts.
- Production uses authenticated debug with a challenge-response protocol and a
  lifecycle state (open, closed, RMA).
- Test modes that bypass security must be disabled or authenticated before
  shipment.

## 8. Fault handling and error containment

- A fault is recorded with context, descriptor, address, and cause.
- A faulty context is stopped without corrupting other contexts.
- An uncorrectable memory error is fatal to the affected transaction and
  reported to the EPM and NUL-R.
- A security violation raises a non-maskable error path where available.
- Error records must not leak another context's data.
- A fault must not be silently converted into a successful completion.

## 9. Side channels

Production must consider:

- cache timing,
- branch predictor timing,
- power/EM leakage,
- speculative execution,
- shared accelerator buffers,
- debug and trace.

NXD-1 does not implement cache partitioning, constant-time crypto, or
speculative-execution mitigations. These are product requirements. No
side-channel resistance is claimed for NXD-1.

## 10. NXD-1 security subset

| Feature | NXD-1 | Production |
| --- | --- | --- |
| M/S/U privilege | Yes | Yes |
| PMP | Yes, 16 entries | Yes |
| Sv39 | Yes | Yes |
| W^X | OS policy | Enforced policy |
| NUL-XE context windows | Yes, range-based | IOMMU, page-based |
| DMA isolation | Range checker | IOMMU |
| Debug lock | Strap | Authenticated lifecycle |
| Secure boot | CRC only | Signed chain, anti-rollback |
| Crypto accelerator | No | Required |
| OTP/key store | No | Required |
| Attestation | No | Required |
| Side-channel mitigation | No | Required |
| Secure update | No | Required |
| Fault injection detection | No | Required |

NXD-1 is a functional and architectural demonstrator. It must not be used to
claim production security.

## 11. Firmware trust

- Boot ROM is immutable and ideally mask ROM.
- First-stage firmware is small, reviewed, and measured.
- M-mode firmware has the highest privilege; it must be minimized.
- SBI services are narrow and validated.
- NUL-XE queue programming is a privileged operation.
- Firmware update must be authenticated and power-fail safe.
- Debug unlock must be a deliberate physical action, not a software write.

## 12. Verification requirements

- PMP and page-table permission tests, including negative cases.
- Privilege escalation tests from U to S and S to M.
- Descriptor address-window and overflow tests.
- DMA out-of-window and cross-context tests.
- Debug locked/unlocked access tests.
- Fault record isolation tests.
- Boot image corruption and signature failure tests (production).
- IOMMU fault and invalidation tests (product).
- Formal properties: no user write to M-mode CSRs, no DMA outside its window,
  no context reads another context's queue.
- Penetration testing and threat-model review before a production claim.

## 13. Open issues

- Production root of trust, key hierarchy, and crypto algorithms are not
  selected.
- NXD-1 has no cryptographic secure boot or IOMMU.
- The debug authentication protocol is not defined.
- Side-channel resistance is not designed.
- Fault-injection response is not specified.
- The security lifecycle and manufacturing provisioning process are not
  defined.
