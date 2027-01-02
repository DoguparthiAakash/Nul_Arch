"""Functional model of the NXD-1 peripherals for the reference simulator (rtl/nxd1_soc.v is the cycle-accurate version).
Register layout is the same as the RTL; engines finish instantly (busy always reads 0). Accessible from kernel mode only.
Core(..).mmio = Nxd1Devices(core) attaches it; addresses 0xF0000000..0xF0001FFF."""
import zlib
M32 = 0xFFFFFFFF
BASE = 0xF0000000


def sx8(b): return b - 256 if b & 0x80 else b


class Nxd1Devices:
    def __init__(self, core, gpio_in=0x3C):
        self.core = core; self.gpio_in = gpio_in; self.gpio_out = 0; self.console = []
        self.crc = 0; self.dma = [0, 0, 0]; self.mac = [0, 0, 0]; self.mac_done = 0; self.wdt = [0, 0]; self.dma_copies = 0; self.mac_tiles = 0

    def hit(self, a): return BASE <= a < BASE + 0x2000

    # memory helpers (physical RAM)
    def _rw(self, a): o = a - 0x80000000; return int.from_bytes(self.core.mem[o:o + 4], "little")
    def _ww(self, a, v): o = a - 0x80000000; self.core.mem[o:o + 4] = (v & M32).to_bytes(4, "little")

    def read(self, a, size):
        off = a - BASE; dev = off >> 8; r = off & 0xF
        if off >= 0x1000: return 0
        if dev == 0: v = {0x8: self.crc}.get(r, 0)                               # CRC result
        elif dev == 1: v = self.wdt[0] if r == 0 else self.wdt[1] if r == 4 else 0
        elif dev == 2: v = self.dma[r >> 2] if r < 12 else 0                           # SRC, DST, LEN; status 0 (never busy)
        elif dev == 3: v = {0: self.gpio_out, 4: self.gpio_in, 8: 0, 0xC: self.core.n & M32}.get(r, 0)
        elif dev == 4: v = self.mac[r >> 2] if r < 12 else self.mac_done << 1
        else: v = 0
        return v & ((1 << 8 * size) - 1)

    def write(self, a, v, size):
        off = a - BASE; dev = off >> 8; r = off & 0xF
        if off >= 0x1000: self.console.append(v & M32); return
        if dev == 0:
            if r == 0 and v & 1: self.crc = 0
            elif r in (4, 0xC):
                data = (v & M32).to_bytes(4, "little") if r == 4 else bytes([v & 0xFF])
                self.crc = zlib.crc32(data, self.crc)          # self.crc holds the final (inverted) value; the engine's start state gives 0
        elif dev == 1:
            if r == 0: self.wdt[0] = v & M32
            elif r == 4: self.wdt[1] = v & M32
        elif dev == 2:
            if r < 12: self.dma[r >> 2] = v & M32
            elif v & 1:
                s, d, n = self.dma
                for i in range(n): self._ww(d + 4 * i, self._rw(s + 4 * i))
                self.dma_copies += 1
        elif dev == 3:
            if r == 0: self.gpio_out = v & 0xFF
        elif dev == 4:
            if r < 12: self.mac[r >> 2] = v & M32
            elif v & 1: self._mac_run()

    def _mac_run(self):
        A, B, C = self.mac
        arow = [self._rw(A + 4 * i) for i in range(4)]; bcol = [self._rw(B + 4 * j) for j in range(4)]
        for i in range(4):
            for j in range(4):
                s = sum(sx8((arow[i] >> 8 * k) & 0xFF) * sx8((bcol[j] >> 8 * k) & 0xFF) for k in range(4))
                self._ww(C + 4 * (4 * i + j), s)
        self.mac_done = 1; self.mac_tiles += 1
