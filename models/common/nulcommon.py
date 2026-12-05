"""Shared primitives for the NUL-X Phase 2a reference models.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).
These are executable reference models, not RTL, not calibrated models, and not
evidence of performance, power, area, thermal, or security properties.

SPEC: docs/specifications/NUL_XE_SPEC.md §6.1, §7.1
SPEC: docs/specifications/MEMORY_SPEC.md §1, §2
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# NUL-XE status codes. SPEC: docs/specifications/NUL_XE_SPEC.md §6.1
# Code 13 was formerly QUEUE_FULL and must never appear in a completion record.
# ---------------------------------------------------------------------------
OK = 0
BAD_VERSION = 1
BAD_CLASS = 2
BAD_OPCODE = 3
BAD_LENGTH = 4
BAD_ADDRESS = 5
BAD_PERMISSION = 6
BAD_DEPENDENCY = 7
NO_RESOURCE = 8
TIMEOUT = 9
CANCELED = 10
FAULT = 11
NOT_SUPPORTED = 12
RESERVED_QUEUE_FULL = 13  # never emitted
INTERNAL = 14

STATUS_NAMES: Dict[int, str] = {
    OK: "OK",
    BAD_VERSION: "BAD_VERSION",
    BAD_CLASS: "BAD_CLASS",
    BAD_OPCODE: "BAD_OPCODE",
    BAD_LENGTH: "BAD_LENGTH",
    BAD_ADDRESS: "BAD_ADDRESS",
    BAD_PERMISSION: "BAD_PERMISSION",
    BAD_DEPENDENCY: "BAD_DEPENDENCY",
    NO_RESOURCE: "NO_RESOURCE",
    TIMEOUT: "TIMEOUT",
    CANCELED: "CANCELED",
    FAULT: "FAULT",
    NOT_SUPPORTED: "NOT_SUPPORTED",
    RESERVED_QUEUE_FULL: "RESERVED_13",
    INTERNAL: "INTERNAL",
}


# ---------------------------------------------------------------------------
# Descriptor classes and opcodes. SPEC: NUL_XE_SPEC §4.4
# ---------------------------------------------------------------------------
CLASS_NGR = 1
CLASS_NDP = 2
CLASS_NVX = 3
CLASS_NMX = 4
CLASS_NMT = 5
CLASS_NPR = 6
CLASS_NSY = 7
CLASS_NDB = 8

CLASS_NAMES = {
    CLASS_NGR: "NGR",
    CLASS_NDP: "NDP",
    CLASS_NVX: "NVX",
    CLASS_NMX: "NMX",
    CLASS_NMT: "NMT",
    CLASS_NPR: "NPR",
    CLASS_NSY: "NSY",
    CLASS_NDB: "NDB",
}

OPCODES: Dict[int, Dict[int, str]] = {
    CLASS_NGR: {0x01: "CREATE", 0x02: "DESTROY", 0x03: "QUERY"},
    CLASS_NDP: {0x01: "LAUNCH", 0x02: "CANCEL", 0x03: "QUERY", 0x04: "SIGNAL"},
    CLASS_NVX: {
        0x01: "VADD",
        0x02: "VMUL",
        0x03: "VFMA",
        0x04: "PERMUTE",
        0x05: "REDUCE",
        0x06: "MASK",
    },
    CLASS_NMX: {
        0x01: "GEMM",
        0x02: "CONV",
        0x03: "ATTENTION",
        0x04: "QUANTIZE",
        0x05: "DEQUANTIZE",
    },
    CLASS_NMT: {0x01: "COPY", 0x02: "FILL", 0x03: "PREFETCH", 0x04: "FENCE"},
    CLASS_NPR: {0x01: "SET_BUDGET", 0x02: "QUERY_ENERGY", 0x03: "MODE_REQUEST"},
    CLASS_NSY: {
        0x01: "FENCE",
        0x02: "BARRIER",
        0x03: "SEM_POST",
        0x04: "SEM_WAIT",
        0x05: "EVENT_SIGNAL",
    },
    CLASS_NDB: {0x01: "MARKER", 0x02: "TIMESTAMP", 0x03: "COUNTER_READ"},
}

CLASS_CAPABILITY_BITS = {
    CLASS_NGR: 1 << 0,
    CLASS_NDP: 1 << 1,
    CLASS_NVX: 1 << 2,
    CLASS_NMX: 1 << 3,
    CLASS_NMT: 1 << 4,
    CLASS_NPR: 1 << 5,
    CLASS_NSY: 1 << 6,
    CLASS_NDB: 1 << 7,
}


# ---------------------------------------------------------------------------
# Descriptor flags and engine mask. SPEC: NUL_XE_SPEC §4.3, §4.6
# ---------------------------------------------------------------------------
FLAG_FENCE_BEFORE = 1 << 0
FLAG_FENCE_AFTER = 1 << 1
FLAG_COMPLETION_IRQ = 1 << 2
FLAG_ORDERED = 1 << 3
FLAG_NO_COMPLETION = 1 << 4
FLAG_PRIVILEGED = 1 << 5
FLAG_SECURE = 1 << 6
FLAG_ERROR_ABORT = 1 << 7
FLAG_RESERVED_MASK = 0xFF00

ENGINE_NUL_E = 1 << 0
ENGINE_NUL_P = 1 << 1
ENGINE_NUL_D = 1 << 2
ENGINE_NUL_V = 1 << 3
ENGINE_NUL_N = 1 << 4
ENGINE_DMA = 1 << 5
ENGINE_NUL_R = 1 << 6
ENGINE_RESERVED_MASK = 0xFFFFFF80

NXD1_ENGINE_MASK = ENGINE_NUL_D | ENGINE_DMA  # 0x0000_0024


# ---------------------------------------------------------------------------
# NUL-D constants. SPEC: docs/architecture/DATAFLOW_ARCHITECTURE.md §3
# ---------------------------------------------------------------------------
GRAPH_MAGIC = 0x474C554E  # "NULG" little-endian
GRAPH_VERSION = 0x0001
GRAPH_HEADER_SIZE = 96
NODE_RECORD_SIZE = 64
EDGE_RECORD_SIZE = 32
TOKEN_RECORD_SIZE = 32
GRAPH_COMPLETION_SIZE = 32

GRAPH_FLAG_ALLOW_PARTIAL = 1 << 0

NODE_FLAG_SIDE_EFFECT = 1 << 0
NODE_FLAG_IDEMPOTENT = 1 << 1
NODE_FLAG_NO_CANCEL = 1 << 2
NODE_FLAG_RESERVED_MASK = 0xFFF8

EDGE_FLAG_ORDERED = 1 << 0
EDGE_FLAG_POISON_PROPAGATE = 1 << 1
EDGE_FLAG_RESERVED_MASK = 0xFC

TOKEN_EMPTY = 0
TOKEN_READY = 1
TOKEN_CONSUMED = 2
TOKEN_POISON = 3
TOKEN_CANCELED = 4

TOKEN_TYPE_NONE = 0
TOKEN_TYPE_SCALAR = 1
TOKEN_TYPE_BUFFER = 2
TOKEN_TYPE_COMPLETION = 3
TOKEN_TYPE_CONTROL = 4

NODE_CONST = 0x0001
NODE_ADD = 0x0002
NODE_MUL = 0x0003
NODE_MAC = 0x0004
NODE_RELU = 0x0005
NODE_COPY = 0x0006
NODE_LOAD = 0x0007
NODE_STORE = 0x0008
NODE_DMA = 0x0009
NODE_BARRIER = 0x000A
NODE_SUBGRAPH = 0x000B
NODE_SINK = 0x000C
NODE_SOURCE = 0x000D
NODE_CONTROL = 0x000E
NODE_FENCE = 0x000F

NODE_NAMES = {
    NODE_CONST: "CONST",
    NODE_ADD: "ADD",
    NODE_MUL: "MUL",
    NODE_MAC: "MAC",
    NODE_RELU: "RELU",
    NODE_COPY: "COPY",
    NODE_LOAD: "LOAD",
    NODE_STORE: "STORE",
    NODE_DMA: "DMA",
    NODE_BARRIER: "BARRIER",
    NODE_SUBGRAPH: "SUBGRAPH",
    NODE_SINK: "SINK",
    NODE_SOURCE: "SOURCE",
    NODE_CONTROL: "CONTROL",
    NODE_FENCE: "FENCE",
}

NXD1_NODE_LIMIT = 96
NXD1_EDGE_LIMIT = 192
NXD1_TOKEN_LIMIT = 192
NXD1_INPUT_LIMIT = 8
NXD1_OUTPUT_LIMIT = 8
NXD1_DEPENDENCY_LIMIT = 8


# ---------------------------------------------------------------------------
# NXD-1 memory map. SPEC: docs/specifications/MEMORY_SPEC.md §2
# ---------------------------------------------------------------------------
MEM_BOOT_ROM = 0x0000_0000
MEM_R_PRIVATE = 0x0001_0000
MEM_SHARED = 0x0002_0000
MEM_D_SCRATCH = 0x0003_0000
MEM_CLINT = 0x1000_0000
MEM_PLIC = 0x1001_0000
MEM_NULXE = 0x1002_0000
MEM_UART = 0x1003_0000
MEM_DEBUG = 0x1004_0000
MEM_EPM = 0x1005_0000
MEM_DMA = 0x1006_0000
MEM_DCTRL = 0x1007_0000
MEM_COUNTERS = 0x1008_0000
MEM_DRAM = 0x2000_0000
MEM_SPI = 0x4000_0000

REGION_BOOT_ROM = "boot_rom"
REGION_R_PRIVATE = "r_private"
REGION_SHARED = "shared"
REGION_D_SCRATCH = "d_scratch"
REGION_CLINT = "clint"
REGION_PLIC = "plic"
REGION_NULXE = "nulxe"
REGION_UART = "uart"
REGION_DEBUG = "debug"
REGION_EPM = "epm"
REGION_DMA = "dma"
REGION_DCTRL = "dctrl"
REGION_COUNTERS = "counters"
REGION_DRAM = "dram"
REGION_SPI = "spi"

# (base, size, name, writable)
NXD1_REGIONS: Tuple[Tuple[int, int, str, bool], ...] = (
    (MEM_BOOT_ROM, 64 * 1024, REGION_BOOT_ROM, False),
    (MEM_R_PRIVATE, 64 * 1024, REGION_R_PRIVATE, True),
    (MEM_SHARED, 64 * 1024, REGION_SHARED, True),
    (MEM_D_SCRATCH, 32 * 1024, REGION_D_SCRATCH, True),
    (MEM_CLINT, 64 * 1024, REGION_CLINT, True),
    (MEM_PLIC, 64 * 1024, REGION_PLIC, True),
    (MEM_NULXE, 64 * 1024, REGION_NULXE, True),
    (MEM_UART, 4 * 1024, REGION_UART, True),
    (MEM_DEBUG, 64 * 1024, REGION_DEBUG, True),
    (MEM_EPM, 4 * 1024, REGION_EPM, True),
    (MEM_DMA, 4 * 1024, REGION_DMA, True),
    (MEM_DCTRL, 4 * 1024, REGION_DCTRL, True),
    (MEM_COUNTERS, 4 * 1024, REGION_COUNTERS, True),
    (MEM_DRAM, 256 * 1024 * 1024, REGION_DRAM, True),
    (MEM_SPI, 16 * 1024 * 1024, REGION_SPI, False),
)

NXD1_MEMORY_MAP = {name: (base, size) for base, size, name, _ in NXD1_REGIONS}


class MemFault(Exception):
    """Raised on an unmapped, read-only, or out-of-range memory access."""

    def __init__(self, addr: int, n: int, reason: str):
        self.addr = addr
        self.n = n
        self.reason = reason
        super().__init__(f"MemFault at 0x{addr:x} ({n} bytes): {reason}")


class WindowFault(Exception):
    """Raised when an address range is not contained in one permitted window."""

    def __init__(self, addr: int, n: int, perm: int):
        self.addr = addr
        self.n = n
        self.perm = perm
        super().__init__(
            f"WindowFault at 0x{addr:x} ({n} bytes) perm=0x{perm:x}"
        )


class Memory:
    """Little-endian sparse-region memory for the NXD-1 map.

    The model raises MemFault instead of wrapping or silently dropping an
    access. Optional regions (DRAM, SPI) are present by default so that the
    model can represent the full NXD-1 map.

    SPEC: MEMORY_SPEC §1, §2
    """

    def __init__(self, regions: Optional[Iterable[Tuple[int, int, str, bool]]] = None):
        # Region storage is lazy: large optional regions (DRAM/SPI) do not
        # allocate until first written. Reads of unwritten storage return zero.
        self.regions: List[Tuple[int, int, str, bool, Optional[bytearray]]] = []
        self.access_log: List[Tuple[str, int, int, Optional[str]]] = []
        # Optional pre-access observer used by invariant tests. It runs before
        # storage is read or changed; raising from the callback aborts the access.
        self.access_observer: Optional[
            Callable[[str, int, int, Optional[str]], None]
        ] = None
        for base, size, name, writable in (regions if regions is not None else NXD1_REGIONS):
            if size <= 0:
                raise ValueError(f"region {name} has non-positive size")
            if base % 4096 != 0:
                raise ValueError(f"region {name} is not 4 KiB aligned")
            self.regions.append((base, size, name, writable, None))
        self.regions.sort(key=lambda r: r[0])
        self._check_overlaps()

    def _check_overlaps(self) -> None:
        for i in range(1, len(self.regions)):
            prev_base, prev_size, prev_name, _, _ = self.regions[i - 1]
            base, _, name, _, _ = self.regions[i]
            if prev_base + prev_size > base:
                raise ValueError(f"regions {prev_name} and {name} overlap")

    def _region_for(self, addr: int, n: int) -> Tuple[int, int, str, bool, Optional[bytearray]]:
        if n < 0:
            raise MemFault(addr, n, "negative length")
        if addr < 0 or addr > 0xFFFF_FFFF:
            raise MemFault(addr, n, "outside NXD-1 32-bit physical map")
        if n == 0:
            # A zero-length access is valid only at a mapped address.
            for region in self.regions:
                base, size, name, writable, data = region
                if base <= addr < base + size:
                    return region
            raise MemFault(addr, n, "unmapped address")
        end = addr + n
        if end > 0x1_0000_0000:
            raise MemFault(addr, n, "address overflow")
        for region in self.regions:
            base, size, name, writable, data = region
            if base <= addr and end <= base + size:
                return region
        raise MemFault(addr, n, "unmapped or crosses region boundary")

    def _log(self, op: str, addr: int, n: int, agent: Optional[str]) -> None:
        # SPEC: MEMORY_SPEC §6 (the model must not silently perform an access
        # outside a context's permitted range). The observer is a test hook;
        # default model behavior is unchanged when it is None.
        if self.access_observer is not None:
            self.access_observer(op, addr, n, agent)
        self.access_log.append((op, addr, n, agent))

    def read(self, addr: int, n: int, agent: Optional[str] = None) -> bytes:
        base, size, name, writable, data = self._region_for(addr, n)
        self._log("read", addr, n, agent)
        if n == 0:
            return b""
        off = addr - base
        if data is None:
            return b"\x00" * n
        return bytes(data[off : off + n])

    def write(self, addr: int, n: int, value: bytes, agent: Optional[str] = None) -> None:
        if len(value) != n:
            raise ValueError("write length does not match n")
        base, size, name, writable, data = self._region_for(addr, n)
        if not writable:
            raise MemFault(addr, n, f"region {name} is read-only")
        self._log("write", addr, n, agent)
        if n == 0:
            return
        if data is None:
            data = bytearray(size)
            for i, region in enumerate(self.regions):
                if region[0] == base and region[2] == name:
                    self.regions[i] = (region[0], region[1], region[2], region[3], data)
                    break
        off = addr - base
        data[off : off + n] = value

    def read_u8(self, addr: int, agent: Optional[str] = None) -> int:
        return self.read(addr, 1, agent)[0]

    def read_u16(self, addr: int, agent: Optional[str] = None) -> int:
        return int.from_bytes(self.read(addr, 2, agent), "little")

    def read_u32(self, addr: int, agent: Optional[str] = None) -> int:
        return int.from_bytes(self.read(addr, 4, agent), "little")

    def read_u64(self, addr: int, agent: Optional[str] = None) -> int:
        return int.from_bytes(self.read(addr, 8, agent), "little")

    def write_u8(self, addr: int, value: int, agent: Optional[str] = None) -> None:
        self.write(addr, 1, bytes([value & 0xFF]), agent)

    def write_u16(self, addr: int, value: int, agent: Optional[str] = None) -> None:
        self.write(addr, 2, int(value & 0xFFFF).to_bytes(2, "little"), agent)

    def write_u32(self, addr: int, value: int, agent: Optional[str] = None) -> None:
        self.write(addr, 4, int(value & 0xFFFF_FFFF).to_bytes(4, "little"), agent)

    def write_u64(self, addr: int, value: int, agent: Optional[str] = None) -> None:
        self.write(addr, 8, int(value & 0xFFFF_FFFF_FFFF_FFFF).to_bytes(8, "little"), agent)

    def contains(self, addr: int, n: int) -> bool:
        try:
            self._region_for(addr, n)
            return True
        except MemFault:
            return False

    def zero_fill(self, addr: int, n: int, agent: Optional[str] = None) -> None:
        self.write(addr, n, b"\x00" * n, agent)


# Window permission bits. SPEC: NUL_XE_SPEC §7.1
PERM_R = 1 << 0
PERM_W = 1 << 1
PERM_X = 1 << 2
PERM_PRIV = 1 << 3
PERM_SECURE = 1 << 4
PERM_VALID_MASK = 0x1F

WINDOW_BASE_ALIGN = 0x1000
WINDOW_LIMIT_ALIGN = 0x1000


@dataclass
class Window:
    """One NUL-XE context address window.

    SPEC: NUL_XE_SPEC §7.1
    """

    base: int
    limit: int
    perms: int = PERM_R | PERM_W
    enabled: bool = True
    index: int = 0

    def __post_init__(self) -> None:
        if self.base < 0 or self.limit < 0:
            raise ValueError("window base/limit must be non-negative")
        if self.base > 0xFFFF_FFFF or self.limit > 0x1_0000_0000:
            raise ValueError("NXD-1 window exceeds 32-bit physical range")
        if self.base % WINDOW_BASE_ALIGN != 0:
            raise ValueError("window base must be 4 KiB aligned")
        if self.limit % WINDOW_LIMIT_ALIGN != 0:
            raise ValueError("window limit must be 4 KiB aligned")
        if self.limit <= self.base:
            raise ValueError("window limit must be greater than base")
        if self.perms & ~PERM_VALID_MASK:
            raise ValueError("window permissions contain reserved bits")

    def contains(self, addr: int, n: int, perm: int = 0) -> bool:
        if not self.enabled:
            return False
        if perm & ~self.perms:
            return False
        if n < 0:
            return False
        if addr < self.base:
            return False
        if n == 0:
            return addr <= self.limit
        # Avoid addr + n overflow by comparing n against the remaining room.
        return n <= self.limit - addr

    def to_regs(self) -> Tuple[int, int, int, int, int, int]:
        """Return (base_lo, base_hi, limit_lo, limit_hi, perms, enable)."""
        return (
            self.base & 0xFFFF_FFFF,
            (self.base >> 32) & 0xFFFF_FFFF,
            self.limit & 0xFFFF_FFFF,
            (self.limit >> 32) & 0xFFFF_FFFF,
            self.perms,
            1 if self.enabled else 0,
        )

    @classmethod
    def from_regs(
        cls,
        base_lo: int,
        base_hi: int,
        limit_lo: int,
        limit_hi: int,
        perms: int,
        enable: int,
        index: int = 0,
    ) -> "Window":
        if base_hi != 0 or limit_hi != 0:
            raise ValueError("NXD-1 window high words must be zero")
        return cls(
            base=base_lo,
            limit=limit_lo,
            perms=perms,
            enabled=bool(enable & 1),
            index=index,
        )


def window_check(windows: Sequence[Window], addr: int, n: int, perm: int) -> bool:
    """True iff the whole [addr, addr+n) range is inside one enabled window.

    Zero-length ranges are accepted at a window's inclusive limit. The check is
    overflow-safe and never combines multiple windows.

    SPEC: NUL_XE_SPEC §7.1; MEMORY_SPEC §6
    """
    if n < 0:
        return False
    if addr < 0:
        return False
    for w in windows:
        if w.contains(addr, n, perm):
            return True
    return False


def require_window(windows: Sequence[Window], addr: int, n: int, perm: int) -> None:
    if not window_check(windows, addr, n, perm):
        raise WindowFault(addr, n, perm)


def align_up(value: int, align: int) -> int:
    if align <= 0 or (align & (align - 1)) != 0:
        raise ValueError("alignment must be a positive power of two")
    return (value + align - 1) & ~(align - 1)


def is_power_of_two(value: int) -> bool:
    return value > 0 and (value & (value - 1)) == 0


def status_name(code: int) -> str:
    return STATUS_NAMES.get(code, f"UNKNOWN_{code}")


def serial_newer(candidate: int, reference: int, width: int = 32) -> bool:
    """True iff candidate is strictly newer than reference in serial arithmetic.

    SPEC: NUL_XE_SPEC §12 (modulo-2^32 comparison)
    """
    mask = (1 << width) - 1
    candidate &= mask
    reference &= mask
    delta = (candidate - reference) & mask
    return 0 < delta < (1 << (width - 1))


def crc32_ieee(data: bytes) -> int:
    """IEEE 802.3 CRC32, as used by the NUL boot image and graph checksum."""
    import zlib

    return zlib.crc32(data) & 0xFFFF_FFFF
