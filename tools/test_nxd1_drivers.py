#!/usr/bin/env python3
"""Boots NUL-Linux and NUL-BSD on the reference simulator with the NXD-1 peripheral model attached, runs `devtest` (gpio, crc32, mac4 through
/dev files), forks to exercise the DMA page-copy path, and checks the output and the device counters. Also boots without the peripherals
to check that the kernels fall back (no /dev/gpio, fork still works)."""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/tools")
from concurrent.futures import ProcessPoolExecutor
import mkos
RC = "devtest\nforktest\necho rc done\n"


def run(args):
    osn, plat = args
    out, c, prog = mkos.boot(osn, extra_files={"/etc/rc": RC}, nxd1=plat)
    return osn, plat, out, c.halted, (c.mmio.dma_copies if c.mmio else 0), (c.mmio.mac_tiles if c.mmio else 0), (c.mmio.gpio_out if c.mmio else 0)


if __name__ == "__main__":
    jobs = [(o, p) for o in ("nulinux", "nubsd") for p in (True, False)]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(run, jobs))
    bad = []
    for osn, plat, out, halted, dmac, tiles, gout in res:
        tag = f"{osn} {'with' if plat else 'without'} NXD-1"
        print(f"{tag}: halted={halted} dma page copies={dmac} mac tiles={tiles} gpio out=0x{gout:02x}")
        if not halted: bad.append(f"{tag}: did not halt")
        if "forktest: children exited with sum 110" not in out or "rc done" not in out: bad.append(f"{tag}: forktest/rc failed")
        if plat:
            for w in ["devtest: gpio pins 0x0000003c (read 1 byte)", "devtest: crc32 of 123456789 = 0xcbf43926", "devtest: mac4 read 64 bytes, mismatches 0", "devtest: done"]:
                if w not in out: bad.append(f"{tag}: missing {w!r}")
            if gout != 0x5A: bad.append(f"{tag}: gpio output {gout:#x}, wanted 0x5a")
            if dmac < 1 or tiles != 1: bad.append(f"{tag}: dma copies {dmac}, mac tiles {tiles}")
        else:
            if "no /dev/gpio" not in out or dmac: bad.append(f"{tag}: fallback path wrong")
    for b in bad: print("FAIL", b)
    print("ALL OK" if not bad else f"{len(bad)} FAILURE(S)"); sys.exit(1 if bad else 0)
