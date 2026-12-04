# NUL-X ISA specification

Revision 1.0, 2026-12-02.

This is the normative index for NUL-X instruction-set and command-interface
compliance. It does not reproduce the ratified RISC-V specifications. Those
specifications are incorporated by reference.

## 1. Layers

| Layer | Name | Nature |
| --- | --- | --- |
| 1 | NUL-R | Ratified RISC-V RV64 user and privileged architecture |
| 2 | NUL-XE | Memory-mapped descriptor and queue interface |
| 3 | NUL-D | Graph and token execution model |

Only Layer 1 is an instruction set. Layer 2 is a command ABI. Layer 3 is an
execution model. The three layers have separate version numbers.

## 2. NUL-R profile

**Profile:** `NUL-R64GC-1.0`

Required:

- RV64I 2.1,
- M 2.0,
- A 2.1,
- F 2.2,
- D 2.2,
- C 2.0,
- Zicsr 2.0,
- Zifencei 2.0,
- Zicntr 2.0,
- Zihpm 2.0,
- Machine and Supervisor privileged architecture 1.13,
- Sv39,
- PMP, 16 entries, 4 KiB granularity,
- RVWMO 2.0,
- CLINT and PLIC 1.0.0,
- RISC-V Debug 1.0 (implementation compliance to be audited),
- LP64D ABI.

Optional, not in v1.0:

- Zicbom, Zicboz,
- Sstc,
- AIA,
- Sv48, Sv57,
- H,
- V,
- B,
- Ztso.

The normative reference is the RISC-V ISA Manual, version 20260120, and the
Privileged Architecture 1.13. A copy of the exact ratified documents used for a
release must be recorded in the release manifest.

## 3. NUL-XE ABI

**ABI:** `NUL-XE-1.0`

- 128-byte descriptor, 128-byte aligned, little-endian.
- 32-byte completion record, 32-byte aligned.
- SQ/CQ rings with 32-bit free-running indices.
- Doorbell and completion registers are memory-mapped.
- Version major 1, minor 0.
- No instruction encoding in v1.0.

The normative definition is
[`NUL_XE_SPEC.md`](NUL_XE_SPEC.md).

## 4. Custom instruction policy

NUL-XE v1.0 has no custom CPU instruction. A future revision may add custom
instructions in the RISC-V custom opcode space. Any custom instruction must:

- be optional for correctness,
- have a memory-mapped fallback,
- be discoverable through a capability register or device-tree property,
- not overlap a standard encoding,
- be specified with exact encoding, exceptions, and ordering,
- be verified against the fallback,
- be disabled by default in a profile that does not include it.

No custom instruction encoding is reserved or finalized in Phase 1.

## 5. CSR and ABI rules

- Standard CSRs keep their ratified numbers and behaviour.
- NUL-specific platform information uses standard discovery mechanisms where
  possible: `mvendorid`, `marchid`, `mimpid`, `mconfigptr`, device tree.
- NUL-specific CSRs, if added, use the ratified custom CSR space and a
  documented allocation.
- The LP64D ABI is the only required NUL-R ABI.
- NUL-XE arguments are passed in memory, not in custom registers.
- The SBI is the standard RISC-V SBI with optional NUL extensions.

## 6. Versioning

| Component | Version | Compatibility rule |
| --- | --- | --- |
| NUL-R profile | 1.0 | New extensions require a new profile revision |
| NUL-XE ABI | 1.0 | Major mismatch rejected; minor backward compatible |
| NUL-D graph format | 0.1 | Simulator format; not yet a stable compiler ABI |
| NUL-Fabric | 1.0 | Field widths and handshake are normative |
| NUL-EPM register ABI | 1.0 | Modes and transitions are normative |

A version is not a claim of implementation. The status of each layer is tracked
in [`STATUS.md`](../STATUS.md).

## 7. Compliance

### 7.1 NUL-R

An implementation may call itself NUL-R64GC-1.0 compliant only if it:

- passes the ratified RISC-V architectural tests for the required extensions,
- implements the required privilege modes and CSRs,
- implements Sv39 and PMP as specified,
- passes the NUL trap, interrupt, atomics, and memory-ordering tests,
- documents any optional extension and any known deviation,
- passes the NUL boot and S-mode handoff tests.

CVA6 is an implementation vehicle, not automatically compliant. Its
configuration and test results must be recorded.

### 7.2 NUL-XE

An implementation may call itself NUL-XE-1.0 compliant only if it:

- implements the descriptor layout and queue ABI,
- validates every descriptor field,
- implements the required status codes,
- passes the queue, error, isolation, and ordering tests,
- reports unsupported classes/opcodes as `NOT_SUPPORTED`,
- documents its implemented subset.

NXD-1 is a subset implementation, not full NUL-XE-1.0 compliance.

### 7.3 NUL-D

NUL-D v0.1 compliance requires:

- DAG admission and cycle rejection,
- token lifecycle correctness,
- guarded firing,
- memory-range conflict handling,
- completion and error records,
- cancellation at safe points,
- randomized graph equivalence with the reference model.

## 8. Out of scope

- Final NUL-XE instruction encodings.
- A NUL-specific scalar ISA.
- A binary application ABI for NUL-D.
- A compiler IR.
- A virtual ISA for vector/matrix engines.
- A hypervisor or secure partition ABI.
- A production security profile.

## 9. Open issues

- The NUL-R profile may need `Zicbom`/`Zicboz` for product cache maintenance.
- The exact CVA6 debug compliance is unverified.
- The custom CSR allocation, if any, is not defined.
- NUL-D graph format versioning is provisional.
- The NUL-XE capability discovery mechanism is not final.
