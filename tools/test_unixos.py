#!/usr/bin/env python3
"""Boots NUL-Linux and NUL-BSD (from-scratch kernels, os/) on the reference simulator, runs each OS's /etc/rc script through the C shell
and checks the console output: processes, fork/exec/wait, pipes, redirection, files, brk, paging protection (4 faulting programs are killed,
the system keeps running), process table limit, and that no memory pages leak. Both OSes run in parallel (about a minute)."""
import sys, os, re
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/tools")
import mkos

COMMON = ["hello from the shell", "written from scratch for the NUL-N1 processor", "1 3 14", "needle in haystack", "abc", "def", "2 2 8",
          "forktest: children exited with sum 110, parent x still 100", "pingpong: 10 round trips through two pipes, letter is now k",
          "heap: 12 KiB from sbrk, checksum 4717056", "hello from a user program", "segv: about to read address 0", "evil: writing to my own code page",
          "evil: reading kernel memory", "evil: jumping to my data page", "the shell still runs after the segmentation fault",
          "sh: nosuchcommand: not found", "sh: nosuchcommand exit status 127", "forkmax: process table full after 9 children", "forkmax: reaped 9",
          "spin: done 250008", "init: shell exited with status 0", "init: no more processes", "kernel: no runnable processes, halting"]
PER = {"nulinux": ["NUL-Linux 0.1", "NUL-Linux version 0.1", "model name : NUL-N1", "Name: /bin/cat", "errno 11"],
       "nubsd": ["NUL-BSD 0.1", "kern.ostype: NUL-BSD", "kern.osrelease: 0.1", "hw.machine: nul-n1", "vm.pages_free:", "errno 35"]}


def run(osn):
    out, c, prog = mkos.boot(osn)
    return osn, out, c.halted, c.n, c.traps, c.walks, len(prog.words)


def check(osn, out, halted, n, traps, walks, ksize):
    bad = []
    pos = 0
    for want in COMMON + PER[osn]:                                       # expected lines, in order (per-OS ones are checked anywhere)
        i = out.find(want, pos if want in COMMON else 0)
        if i < 0: bad.append(f"{osn}: missing or out of order: {want!r}")
        elif want in COMMON: pos = i
    if not halted: bad.append(f"{osn}: did not halt")
    if out.count("segmentation fault at") != 4: bad.append(f"{osn}: expected 4 segmentation faults, got {out.count('segmentation fault at')}")
    if out.count("killed by signal 11") != 4: bad.append(f"{osn}: shell should report 4 kills")
    m = re.findall(r"free pages (\d+)", out)
    if len(m) != 2 or m[0] != m[1]: bad.append(f"{osn}: page leak or missing report {m}")
    if "not reached" in out or "deadlock" in out: bad.append(f"{osn}: protection or scheduling failure")
    if walks < 1000: bad.append(f"{osn}: paging does not look active ({walks} walks)")
    print(f"{osn}: halted={halted} instructions={n} traps={traps} page walks={walks} kernel text={4 * ksize} bytes, free pages {m}")
    return bad


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: res = list(ex.map(run, ["nulinux", "nubsd"]))
    bad = []
    for r in res: bad += check(*r)
    la, ba = res[0][1], res[1][1]
    if "errno 11" in ba or "errno 35" in la: bad.append("error numbers must differ between the two OSes")
    for b in bad: print("FAIL", b)
    print("ALL OK" if not bad else f"{len(bad)} FAILURE(S)"); sys.exit(1 if bad else 0)
