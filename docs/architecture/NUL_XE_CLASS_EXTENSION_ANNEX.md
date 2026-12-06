# NUL-XE class-extension annex and unified-SoC boundary proposal

**Status:** Proposal, Draft 0.1. **Not part of the Phase 1 approval baseline and not normative.** No Phase 1 document was edited.
**Evidence label:** Specified (proposed text). Nothing here is Modeled, Implemented, Verified, Synthesized, Fabricated or Measured. No performance, power, area, security or capability claims.
**Date:** 2026-12-05
**Addresses:** the blockers listed against `NUL_X_PRODUCT_ARCHITECTURE.md` Part II: (1) NUL-N/NUL-G naming, (2) NUL-XE class extension, (3) NUL-S, (4) isolation and coherence layering, (5) product NUL-E, (6) NUL-V/NUL-T boundary.
**Depends on:** `NUL_XE_SPEC.md` rev 1.0, `DATAFLOW_ARCHITECTURE.md` rev 1.0, `SYSTEM_ARCHITECTURE.md` rev 1.0, `POWER_ARCHITECTURE.md`, `MEMORY_ARCHITECTURE.md`, `NUL_X_PRODUCT_ARCHITECTURE.md` Draft 0.4, and `docs/reports/SPEC_REVISION_PROPOSAL.md`.

## 1. Key observation: most new blocks need no new class

NUL-XE 1.0 already defines two accelerator classes that match the proposed blocks:

| NUL-XE 1.0 class | Opcodes | Owner in the unified SoC |
| --- | --- | --- |
| `NVX` (3) | `VADD`, `VMUL`, `VFMA`, `PERMUTE`, `REDUCE`, `MASK` | **NUL-V** (vector/SIMD, Phase 4) |
| `NMX` (4) | `GEMM`, `CONV`, `ATTENTION`, `QUANTIZE`, `DEQUANTIZE` | **NUL-T** (dense tensor, Part II) |

Proposed rule (**DR-24**): NUL-T is the engine behind `NMX`, and NUL-V is the engine behind `NVX`. This settles the NUL-V/NUL-T boundary: **vector element-wise, permute and reduction work goes to NUL-V; matrix and tensor contraction goes to NUL-T.** NUL-D remains the irregular dataflow engine reached through `NDP`. A graph node may target either engine through its `engine_class`.

Consequence: only three genuinely new command domains remain, GPU compute, media sessions and security operations. Those need new classes (section 4).

## 2. Block naming (resolves the NUL-N / NUL-G overload)

Phase 1 names **NUL-N** (neural complex) and **NUL-G** (graphics/media complex) but never specifies either (`NUL_XE_SPEC.md` §1 excludes their internal microarchitecture; NUL-N appears only as engine-mask bit 4 and dataflow engine class 4). Part II narrows them. Two options:

| Option | Change | Risk |
| --- | --- | --- |
| **A. Re-partition (recommended)** | Retire the unspecified NUL-N name in favour of NUL-T; narrow NUL-G to GPU; add NUL-M (media) and NUL-S (security). Edit `SYSTEM_ARCHITECTURE.md` §4, `NUL_XE_SPEC.md` §4.6, `DATAFLOW_ARCHITECTURE.md` §3.5, `POWER_ARCHITECTURE.md` §2.2. | Requires approval; edits a frozen name. Safe because the retired block was never specified or implemented. |
| B. Keep Phase 1 names, add new ones | Keep NUL-N and NUL-G; call the new blocks NUL-T, NUL-GPU, NUL-M, NUL-S. | NUL-N and NUL-G stay as empty placeholders and the two vocabularies coexist. |

Option A requires these exact edits (proposed text, not yet applied):

1. `SYSTEM_ARCHITECTURE.md` §4 product configuration list. Replace

   > - NUL-N neural complex,

   with `- NUL-T tensor complex (with NUL-D, the system NPU),` and replace

   > - NUL-G graphics/media complex,

   with `- NUL-G GPU complex, NUL-M media complex and NUL-S security complex,`.
2. `NUL_XE_SPEC.md` §4.6 engine mask: bit 4 name `NUL-N` becomes `NUL-T`; add bit 7 `NUL-G`, bit 8 `NUL-M`, bit 9 `NUL-S`; bits 10-31 remain reserved. Bit 4 keeps its position and meaning ("neural/matrix engine"), so this is a rename of an unspecified block, not a reinterpretation of an implemented field (`NUL_XE_SPEC.md` §10).
3. `DATAFLOW_ARCHITECTURE.md` §3.5 engine classes: class 4 `NUL-N` becomes `NUL-T`; classes 7 `NUL-G`, 8 `NUL-M` are reserved and return `NOT_SUPPORTED` in v0.1.
4. `POWER_ARCHITECTURE.md` §2.2: `PD_NPU` ("Neural/vector") splits into `PD_T` (tensor) and `PD_V` (vector); `PD_GPU` ("Graphics/media") becomes `PD_G` (GPU) with new `PD_M` (media) and `PD_S` (security, on or beside `PD_AON`). This is DR-21; its table revision should be written once, with these names.

Until approved, the Phase 1 names remain normative.

## 3. Class registry (resolves the NUL-XE extension gap)

`NUL_XE_SPEC.md` §10 says “a future extension must use a new class or opcode, not a reinterpretation of an existing field.” The `class` field is 8 bits, so the registry below fits without a layout change.

### 3.1 Class number ranges

| Range | Use |
| ---: | --- |
| `0x00` | Invalid; returns `BAD_CLASS` |
| `0x01-0x08` | Core classes defined by NUL-XE 1.0 (NGR, NDP, NVX, NMX, NMT, NPR, NSY, NDB) |
| `0x09-0x0F` | Reserved for core classes in a later NUL-XE revision |
| `0x10-0x7F` | **Registered extension classes**, allocated by this annex and its successors |
| `0x80-0xFF` | Implementation-private; never interoperable; returns `BAD_CLASS` unless the implementation defines them |

### 3.2 Proposed registrations

| Class | Value | Block | Engine mask bit | Payload model | Status |
| --- | ---: | --- | ---: | --- | --- |
| `NGX` | `0x10` | NUL-G (GPU compute) | 7 | Indirect | Proposed |
| `NMV` | `0x11` | NUL-M (media sessions) | 8 | Indirect | Proposed |
| `NSE` | `0x12` | NUL-S (security operations) | 9 | Direct, secure windows only | Proposed |

Opcodes (exploration level, to be frozen only after the block specifications exist):

| Class | Opcodes |
| --- | --- |
| `NGX` | `0x01 SUBMIT` (run a command buffer), `0x02 QUERY`, `0x03 CANCEL` |
| `NMV` | `0x01 SESSION_CREATE`, `0x02 SESSION_DESTROY`, `0x03 SUBMIT_FRAME`, `0x04 QUERY` |
| `NSE` | `0x01 QUERY_LIFECYCLE`, `0x02 VERIFY_IMAGE`, `0x03 DERIVE_KEY_HANDLE`, `0x04 ATTEST` |

### 3.3 Payload models

- **Direct:** the operation is fully described by the 128-byte descriptor fields, as for every NUL-XE 1.0 class.
- **Indirect:** `src0_addr` points to a block-specific **command buffer** and `dim0` is its byte length. NUL-XE validates the pointer and length against the context windows, treats the buffer as opaque, and passes it to the target block. The block's own command processor parses it. A GPU command stream, a media session description or a bitstream does not fit 128 bytes, so this is the only workable form for `NGX` and `NMV`.
- An Indirect payload is **not trusted** to carry addresses safely. Every memory access the block makes from it passes through the IOMMU (section 6); NUL-XE's coarse check is defence in depth, not the isolation boundary, for these classes.

### 3.4 Versioning and discovery

- **Version:** register classes in NUL-XE `1.1` (`version_minor = 1`, `version_major = 1`). `NUL_XE_SPEC.md` §10 already lets a descriptor carry a minor version lower than or equal to the implementation's, so a 1.0 driver keeps working on a 1.1 device.
- **Backward behaviour:** a 1.0 implementation returns `BAD_CLASS` for `0x10-0x7F`; a 1.1 implementation that lacks a given block returns `NOT_SUPPORTED` for that class (`NUL_XE_SPEC.md` §4.4, after the SF-3 wording fix).
- **Discovery:** `CAPABILITIES0` bits 0-7 cover classes 1-8 only. Add four read-only 32-bit registers `CLASS_CAP0..3` at global offsets `0xF100-0xF10C`, a 128-bit bitmap where bit *n* of the 128 set means class `0x10 + n` is implemented; add `OPCODE_CAP_<class>` at `0xF120 + 4*n` (one word per class `0x10 + n`, bit *k* = opcode *k+1*). Offsets between the context area and `0xF000` stay reserved, and `0xF100` lies in the global area (`NUL_XE_SPEC.md` §5.7).
- **Registration process:** a new class value is allocated only by a numbered decision record that names the block, its owner, its payload model, its isolation rules and its verification plan.

## 4. Command-processor architecture for the new classes

| Option | Description | Assessment |
| --- | --- | --- |
| A. NUL-XE parses everything | The central command processor understands every class | Rejected: NUL-XE becomes a GPU/media driver in hardware and its validation logic grows without bound |
| **B. NUL-XE front end, block-local command processors (recommended)** | NUL-XE validates the 128-byte descriptor, windows, privilege and dependencies, then forwards to the block, which parses an Indirect buffer itself | Keeps NUL-XE small and uniform; block parsers sit behind the IOMMU |
| C. Per-block queues, no NUL-XE | Each block has its own doorbell and rings | Rejected: loses the single command, isolation and completion model that Part II states |

Option B requires one fixed **block interface** (to be specified): descriptor handoff, completion/error return with the NUL-XE status codes, cancel at a safe point, and a quiesce/reset handshake used by `NUL_XE_SPEC.md` §8 and §7.3.

## 5. NUL-S: minimum architecture before any claim about CR-24

The Part II text names NUL-S but no design. Before NUL-S can support a claim that addresses the product counterpart of CR-24 (secure boot; NXD-1 stays open), it needs at least these specified items. Each is a checklist entry for a later `NUL_S_ARCHITECTURE.md`, not a design:

1. Root of trust: immutable boot ROM, its contents and the public-key or hash it anchors.
2. Key hierarchy: device root key, derived keys, who may derive, and which keys never leave NUL-S.
3. Key and fuse storage: OTP/e-fuse map, anti-rollback counters, and what is readable by which privilege.
4. Lifecycle state machine: states (for example blank, provisioned, secured, debug-open, returned) and the legal transitions with who authorizes each.
5. Boot chain: stages, signature format and algorithm, measured-boot register set, failure behaviour.
6. Debug authentication: how JTAG/debug is gated per lifecycle state (`SECURITY_ARCHITECTURE.md` debug rules).
7. Attestation format: what is measured, signing key, replay protection.
8. Secure-world boundary: which NUL-XE contexts and windows are secure, and how `NSE` descriptors are accepted (secure windows only, `SECURE` flag, privilege 3).
9. Side-channel and fault-injection scope: stated threat model and what is explicitly out of scope.
10. Random-number source and its health tests.

No security claim is permitted for NUL-S until items 1-8 are specified and verified.

## 6. Isolation, translation and coherence layering

Today three mechanisms overlap with no stated order. Proposed layering, from software down to memory (**DR-26**):

| Layer | Mechanism | Enforces | Keyed by | Trusted? |
| --- | --- | --- | --- | --- |
| 1 | NUL-XE context windows (`NUL_XE_SPEC.md` §7.1) | Declared descriptor addresses, privilege, security domain, engine mask: *coarse, early rejection* | `context_id` | Part of the command path |
| 2 | **IOMMU** (RISC-V IOMMU baseline; `CAPABILITIES2` bit 1) | **Every** DMA and block-initiated access: translation and per-page permission. *This is the isolation boundary on the product SoC* | device ID + process ID (PASID) | Hardware root |
| 3 | NUL-Fabric tagging | Carries block ID, `context_id` and security metadata on every request; the block's network interface, not the block's software, sets the tag | block ID | Hardware |
| 4 | System-level cache (SLC) | Coherence/caching behaviour only; never grants access | none | Not a security layer |

Rules:

1. **Address spaces.** With no IOMMU (NXD-1) descriptor and window addresses are physical. With an IOMMU they are IOVAs, and NUL-XE window checks run on IOVAs before translation.
2. **Context mapping.** Each NUL-XE context owns exactly one PASID, equal to its `ASID` register. The fabric tag (block ID, `context_id`) selects the IOMMU device/process context. A request whose tag does not match a programmed context faults and is dropped.
3. **Defence in depth.** For Direct classes layer 1 and layer 2 must agree; layer 2 always wins. For Indirect classes layer 2 alone is authoritative, because the command buffer is opaque to NUL-XE.
4. **Faults.** An IOMMU fault terminates the descriptor with `FAULT` (`fault_code` = IOMMU, `fault_info` = fault reason), cancels dependents, and never discloses another context's data (`DATAFLOW_ARCHITECTURE.md` §8).
5. **Coherence.** CPU cluster agents are hardware-coherent. Accelerator agents are **non-coherent unless a block specification states I/O-coherent** (U-30). For a non-coherent block the **driver** performs cache maintenance with the `Zicbom` instructions already in the NUL-P profile:
   1. before the doorbell: `cbo.clean` (or `cbo.flush`) every dirty line of every input range;
   2. after the completion is observed (acquire): `cbo.inval` every output range before the CPU reads it.
   `FENCE_BEFORE`/`FENCE_AFTER` order accelerator-side memory operations and the completion record only; they do **not** clean or invalidate CPU caches. Accelerator writes are non-allocating in the SLC unless the block is marked I/O-coherent.
6. **Reset and context switch.** The window/range cache flush in `NUL_XE_SPEC.md` §7.3 step 7 extends to an IOMMU PASID invalidation and a block quiesce before a PASID is reused.

## 7. Items outside this annex (recorded, not solved here)

| ID | Item | Why it matters |
| --- | --- | --- |
| U-37 | **Product NUL-E core.** Phase 1 specifies only the NUL-E0 demonstrator (`NXD1_SPEC.md`); the product configuration lists four NUL-E cores with a shared L2 but there is no product NUL-E microarchitecture, ISA profile or interface | The big/little pair in Part II has no little core |
| U-38 | **NUL-MC owner and spec.** The memory controller and SLC are listed in Part II with no owner, decision record or interface | Cache maintenance and IOMMU placement depend on it |
| U-39 | **VP9 patent status.** Part II calls AV1/VP9 “royalty-free”; treat VP9 as **unverified** until the legal review in U-35 | Contradicts the evidence rule if stated as fact |
| U-40 | **Block interface specification** between NUL-XE and a block-local command processor (section 4) | Needed before any `NGX`/`NMV` opcode is frozen |

## 8. Proposed decisions (to add to `docs/DECISIONS.md` if approved)

**DR-24: NUL-T is the NMX engine; NUL-V is the NVX engine.** *Context:* NUL-XE 1.0 already defines the NMX and NVX classes. *Decision:* no new class for tensor or vector work; the NUL-V/NUL-T boundary follows the class boundary. *Alternatives:* a separate `NTN` class. *Consequences:* smaller class space; NMX must be fully specified before NUL-T RTL. *Status:* Proposed.

**DR-25: Class registry and NUL-XE 1.1.** *Context:* the frozen 1.0 class space has no extension mechanism beyond the `class` byte. *Decision:* registered classes `0x10-0x7F`, minor version 1.1, `CLASS_CAP`/`OPCODE_CAP` discovery registers, allocation by decision record. *Alternatives:* a major-version bump; private classes only. *Consequences:* a 1.0 driver stays compatible; a registry must be maintained. *Status:* Proposed.

**DR-26: Isolation layering.** *Decision:* the IOMMU is the authoritative isolation boundary on the product SoC; NUL-XE windows are early rejection; fabric tags are set by hardware; the SLC grants nothing; non-coherent accelerators use driver-managed `Zicbom` maintenance. *Alternatives:* hardware-managed coherence for every block (DR-20 alternative). *Consequences:* simpler hardware, more driver responsibility. *Status:* Proposed.

**DR-27: Block-local command processors behind a NUL-XE front end.** *Decision:* Indirect command buffers for `NGX` and `NMV`; one fixed block interface (U-40). *Alternatives:* section 4 options A and C. *Status:* Proposed.

**DR-28: Block naming (option A).** *Decision:* NUL-N is retired in favour of NUL-T; NUL-G is the GPU; NUL-M and NUL-S are new; engine-mask bit 4 is renamed, bits 7-9 allocated, power domains `PD_T/PD_V/PD_G/PD_M/PD_S`. *Alternatives:* option B. *Status:* Proposed.

## 9. Application order if approved

1. Decide DR-28 (naming) first; every other edit uses its names.
2. Apply the `SPEC_REVISION_PROPOSAL.md` findings that change enums or layouts (SF-1, SF-11, SF-13) together with SF-17 from `SPEC_REVISION_REVIEW.md` as NUL-XE/NUL-D 1.1.
3. Add the class registry and discovery registers (DR-25), then the block interface (U-40).
4. Write `NUL_S_ARCHITECTURE.md` against section 5, and the NUL-E, NUL-MC and IOMMU specifications (U-37, U-38).
5. Update the models: engine-mask bit names, class registry, `NGX`/`NMV`/`NSE` returning `NOT_SUPPORTED` until their blocks are specified.
