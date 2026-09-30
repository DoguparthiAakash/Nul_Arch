# HISTORICAL / SUPERSEDED: GISC proposal

> This proposal is not the active NUL architecture and is not used by the baseline core. Its statements about combining with or extending RISC-V are obsolete. The active ISA is documented in [`../../docs/NUL_ISA_V0.md`](../../docs/NUL_ISA_V0.md).

# Glacier Instruction Set Architecture (GISC) 

## Overview

**GISC** (Glacier Instruction Set Computing) is a hybrid CISC/RISC ISA designed to run complex and heavy software with maximum efficiency. It extends RISC-V with powerful complex instructions for:

- **AI/ML Operations** (tensor, matrix, neural network primitives)
- **Cryptography** (AES, SHA, RSA hardware acceleration)
- **String Processing** (compare, search, transform)
- **Scientific Computing** (transcendentals, complex arithmetic)
- **System Management** (context switch, memory management)

---

## Design Principles

1. **CISC Power, RISC Performance**: Complex ops decode into micro-ops internally
2. **Memory Operands**: Direct memory-to-register operations (like x86)
3. **Variable Instruction Length**: 16/32/48/64-bit encodings
4. **Backward Compatible**: Base RV32/64 instructions retained

---

## Instruction Categories

### 1. AI/ML Instructions (0x00-0x1F)

| Opcode | Mnemonic | Description |
|--------|----------|-------------|
| `0x00` | `VMACC` | Vector multiply-accumulate (512-bit) |
| `0x01` | `MATMUL` | Matrix multiply (8x8 tiles) |
| `0x02` | `SOFTMAX` | Softmax activation (16 elements) |
| `0x03` | `RELU` | ReLU activation (vector) |
| `0x04` | `GELU` | GELU approximation |
| `0x05` | `LAYERNORM` | Layer normalization |
| `0x06` | `ATTENTION` | Self-attention QKV compute |
| `0x07` | `CONV2D` | 2D convolution kernel |
| `0x08` | `POOL` | Max/Avg pooling |
| `0x09` | `QUANTIZE` | FP32 to INT8 quantization |
| `0x0A` | `DEQUANT` | INT8 to FP32 conversion |
| `0x0B` | `TRANSPOSE` | Matrix transpose |
| `0x0C` | `REDUCE` | Vector reduction (sum/max/min) |
| `0x0D` | `SCATTER` | Scatter elements |
| `0x0E` | `GATHER` | Gather elements |
| `0x0F` | `EMBEDDING` | Embedding table lookup |

### 2. Cryptography Instructions (0x20-0x3F)

| Opcode | Mnemonic | Description |
|--------|----------|-------------|
| `0x20` | `AES.ENC` | AES single-round encrypt |
| `0x21` | `AES.DEC` | AES single-round decrypt |
| `0x22` | `AES.KEY` | AES key schedule |
| `0x23` | `SHA256` | SHA-256 compression |
| `0x24` | `SHA512` | SHA-512 compression |
| `0x25` | `SHA3` | SHA-3/Keccak permutation |
| `0x26` | `POLY1305` | Poly1305 MAC |
| `0x27` | `CHACHA20` | ChaCha20 quarter-round |
| `0x28` | `RSA.MUL` | Montgomery multiplication |
| `0x29` | `EC.ADD` | Elliptic curve point add |
| `0x2A` | `EC.DOUBLE` | Elliptic curve point double |
| `0x2B` | `RANDOM` | Cryptographic random |
| `0x2C` | `CRC32` | CRC-32 calculation |
| `0x2D` | `HMAC` | HMAC computation |

### 3. String/Memory Instructions (0x40-0x5F)

| Opcode | Mnemonic | Description |
|--------|----------|-------------|
| `0x40` | `STRCMP` | String compare (0-terminated) |
| `0x41` | `STRCPY` | String copy |
| `0x42` | `STRLEN` | String length |
| `0x43` | `STRCAT` | String concatenate |
| `0x44` | `STRCHR` | Find character |
| `0x45` | `STRSTR` | Find substring |
| `0x46` | `MEMCPY` | Memory copy (hardware DMA) |
| `0x47` | `MEMSET` | Memory fill |
| `0x48` | `MEMCMP` | Memory compare |
| `0x49` | `MEMMOVE` | Overlapping move |
| `0x4A` | `REGEX` | Hardware regex match |
| `0x4B` | `COMPRESS` | LZ77 compression |
| `0x4C` | `DECOMPRESS` | LZ77 decompression |
| `0x4D` | `BASE64.ENC` | Base64 encode |
| `0x4E` | `BASE64.DEC` | Base64 decode |
| `0x4F` | `UTF8.DECODE` | UTF-8 to codepoint |

### 4. Mathematical Instructions (0x60-0x7F)

| Opcode | Mnemonic | Description |
|--------|----------|-------------|
| `0x60` | `FSIN` | Sine (FP64) |
| `0x61` | `FCOS` | Cosine (FP64) |
| `0x62` | `FTAN` | Tangent |
| `0x63` | `FEXP` | Exponential (e^x) |
| `0x64` | `FLOG` | Natural logarithm |
| `0x65` | `FLOG2` | Base-2 logarithm |
| `0x66` | `FPOW` | Power (x^y) |
| `0x67` | `FSQRT` | Square root |
| `0x68` | `FRSQRT` | Reciprocal sqrt |
| `0x69` | `FABS` | Absolute value |
| `0x6A` | `FFLOOR` | Floor |
| `0x6B` | `FCEIL` | Ceiling |
| `0x6C` | `FROUND` | Round to nearest |
| `0x6D` | `FTRUNC` | Truncate |
| `0x6E` | `COMPLEX.MUL` | Complex multiply |
| `0x6F` | `FFT` | Fast Fourier Transform |

### 5. System Instructions (0x80-0x9F)

| Opcode | Mnemonic | Description |
|--------|----------|-------------|
| `0x80` | `CTXSAVE` | Full context save |
| `0x81` | `CTXRESTORE` | Full context restore |
| `0x82` | `TLBFLUSH` | Flush TLB entry |
| `0x83` | `CACHEFLUSH` | Flush cache line |
| `0x84` | `PREFETCH` | Data prefetch |
| `0x85` | `MFENCE` | Memory fence |
| `0x86` | `LFENCE` | Load fence |
| `0x87` | `SFENCE` | Store fence |
| `0x88` | `ATOMIC.CAS` | Compare-and-swap |
| `0x89` | `ATOMIC.FETCH.ADD` | Atomic fetch-add |
| `0x8A` | `ATOMIC.FETCH.OR` | Atomic fetch-or |
| `0x8B` | `SPIN.LOCK` | Hardware spinlock |
| `0x8C` | `SPIN.UNLOCK` | Release spinlock |
| `0x8D` | `SYSCALL` | System call |
| `0x8E` | `SYSRET` | Return from syscall |
| `0x8F` | `HLT` | Halt until interrupt |
| `0x90` | `VMRUN` | Launch Virtual Machine |
| `0x91` | `VMLOAD` | Load VM State |
| `0x92` | `VMSAVE` | Save VM State |
| `0x93` | `SLAT_ON` | Enable 2nd Level Address Translation |
| `0x94` | `CC.ENCRYPT` | Set Hardware Page Encryption Key (Glacier-CC) |
| `0x95` | `CC.DECRYPT` | Clear Page Encryption Key |
| `0x96` | `XBEGIN` | Start HTM Transaction |
| `0x97` | `XEND` | Commit HTM Transaction |
| `0x98` | `XABORT` | Explicitly Abort HTM Transaction |

### 6. Graphics/DSP Instructions (0xA0-0xBF)

| Opcode | Mnemonic | Description |
|--------|----------|-------------|
| `0xA0` | `BLEND` | Alpha blending |
| `0xA1` | `RASTERIZE` | Triangle rasterization |
| `0xA2` | `TEXSAMPLE` | Texture sampling |
| `0xA3` | `COLORSPACE` | Color space conversion |
| `0xA4` | `BLIT` | Block image transfer |
| `0xA5` | `FILTER` | Image filtering |
| `0xA6` | `RESAMPLE` | Image resampling |
| `0xA7` | `HISTOGRAM` | Compute histogram |
| `0xA8` | `FIR` | FIR filter |
| `0xA9` | `IIR` | IIR filter |
| `0xAA` | `DOWNSAMPLE` | 2x downsampling |
| `0xAB` | `UPSAMPLE` | 2x upsampling |

### 7. Scalable Tensor Extensions (STE) (0xE0-0xEF)
*Hardware-agnostic vector lengths. Execution width determined by processor `VL` register.*

| Opcode | Mnemonic | Description |
|--------|----------|-------------|
| `0xE0` | `VSETVL` | Set Vector Length |
| `0xE1` | `VLD` | Vector Load (VL elements) |
| `0xE2` | `VST` | Vector Store (VL elements) |
| `0xE3` | `VADD` | Vector Add |
| `0xE4` | `VMUL` | Vector Multiply |
| `0xE5` | `VMAC` | Vector Multiply-Accumulate |
| `0xE6` | `VPRED` | Set Predicate Mask (M0-M7) |

---

## Instruction Encoding

### Format A: Short (16-bit)
```
[15:12] Opcode  [11:8] Rd  [7:4] Rs1  [3:0] Rs2/Imm
```

### Format B: Standard (32-bit)
```
[31:24] Opcode  [23:19] Rd  [18:14] Rs1  [13:9] Rs2  [8:0] Funct/Imm
```

### Format C: Extended (48-bit)
```
[47:40] Opcode  [39:32] Rd  [31:24] Rs1  [23:16] Rs2  [15:0] Displacement
```

### Format D: Long (64-bit)
```
[63:56] Opcode  [55:48] Rd  [47:40] Rs1  [39:32] Rs2  [31:0] Immediate
```

---

## Memory Addressing Modes

1. **Immediate**: `ADD r1, #100`
2. **Register Direct**: `ADD r1, r2`
3. **Register Indirect**: `LOAD r1, [r2]`
4. **Base+Displacement**: `LOAD r1, [r2 + 0x100]`
5. **Base+Index**: `LOAD r1, [r2 + r3]`
6. **Scaled Index**: `LOAD r1, [r2 + r3*8]`
7. **PC-Relative**: `LOAD r1, [PC + 0x1000]`
8. **Auto-Increment**: `LOAD r1, [r2]+` (post-increment)
9. **Auto-Decrement**: `LOAD r1, -[r2]` (pre-decrement)

---

## Register File

| Range | Name | Purpose |
|-------|------|---------|
| r0 | ZERO | Always 0 |
| r1-r15 | GPR | General Purpose |
| r16-r23 | ARG | Argument passing |
| r24-r27 | TMP | Temporaries |
| r28 | SP | Stack Pointer |
| r29 | FP | Frame Pointer |
| r30 | LR | Link Register |
| r31 | PC | Program Counter |
| v0-v31 | VEC | 512-bit Vector Regs |
| f0-f31 | FPR | FP64 Registers |
| m0-m7 | MAT | Predicate / Matrix Mask Regs |
| VL | CSR | Vector Length (STE current width) |

---

## Comparison with Other ISAs

| Feature | x86-64 | ARM64 | RISC-V | GISC |
|---------|--------|-------|--------|------|
| Instruction Count | ~1500 | ~1000 | ~300 | 200+ |
| Max Encoding | 15 bytes | 4 bytes | 4 bytes | 8 bytes |
| Memory Operands | Yes | Limited | No | Yes |
| Vector Width | 512-bit | Scalable | Scalable | **Scalable (128-2048)** |
| AI Instructions | AMX | SME | None | 16+ |
| Crypto Accel | AES-NI | Crypto | Zkn | 14+ |
| String Ops | REP* | None | None | 16+ |

---

## Example: LLM Inference Loop

```asm
; Attention computation for transformer
    EMBEDDING v0, [r1]          ; Load token embedding
    MATMUL    m0, v0, [r2]      ; Q = Wq * embedding
    MATMUL    m1, v0, [r3]      ; K = Wk * embedding  
    MATMUL    m2, v0, [r4]      ; V = Wv * embedding
    ATTENTION v1, m0, m1, m2    ; Self-attention
    LAYERNORM v2, v1            ; Normalize
    GELU      v3, v2            ; Activation
    STORE     [r5], v3          ; Store output
```
