#!/usr/bin/env python3
"""NUL-P1 cluster coherence model: 4 cores, private write-back caches, MESI, atomic snooping bus, shared memory.
MODELED protocol (not RTL). Checks: every load returns the last value stored to that word (sequential consistency on an atomic bus),
and the MESI invariants after every operation. Fault-injection variants prove the checker can fail."""
import random, sys
LINE = 16; SETS = 4; WAYS = 2           # 16-byte lines (4 words), 4 sets x 2 ways = 128 B per core: small on purpose so evictions happen
I, S, E, M = "I", "S", "E", "M"

class Line:
    def __init__(s): s.tag = None; s.st = I; s.data = [0] * (LINE // 4); s.age = 0

class Cluster:
    def __init__(s, n=4, bug=None):
        s.n = n; s.mem = {}; s.c = [[[Line() for _ in range(WAYS)] for _ in range(SETS)] for _ in range(n)]; s.t = 0; s.bug = bug
        s.stats = dict(hit=0, miss=0, inval=0, wb=0, c2c=0, mem_rd=0)
    def idx(s, a): b = a // LINE; return b % SETS, b // SETS
    def find(s, k, a):
        st, tag = s.idx(a)
        for l in s.c[k][st]:
            if l.st != I and l.tag == tag: return l
    def mread(s, base): return [s.mem.get(base + 4 * i, 0) for i in range(LINE // 4)]
    def evict(s, k, a):
        st, tag = s.idx(a); ways = s.c[k][st]
        for l in ways:
            if l.st == I: return l
        v = min(ways, key=lambda l: l.age)
        if v.st == M:
            base = (v.tag * SETS + st) * LINE
            for i, w in enumerate(v.data): s.mem[base + 4 * i] = w
            s.stats["wb"] += 1
        v.st = I; return v
    def fill(s, k, a, for_write):
        """bus read (BusRd) or read-for-ownership (BusRdX); snoop the other caches"""
        base = a // LINE * LINE; data = None; shared = False
        for j in range(s.n):
            if j == k: continue
            l = s.find(j, a)
            if not l: continue
            if l.st == M:
                data = list(l.data)
                for i, w in enumerate(data): s.mem[base + 4 * i] = w      # supplier also updates memory
                s.stats["c2c"] += 1
            if for_write:
                if s.bug != "no_invalidate": l.st = I; s.stats["inval"] += 1
            else:
                if s.bug != "m_stays_m": l.st = S
                shared = True
        if data is None: data = s.mread(base); s.stats["mem_rd"] += 1
        v = s.evict(k, a); st, tag = s.idx(a)
        v.tag, v.data = tag, data
        v.st = M if for_write else (S if shared else E)
        return v
    def touch(s, l): s.t += 1; l.age = s.t
    def load(s, k, a):
        l = s.find(k, a)
        if l: s.stats["hit"] += 1
        else: s.stats["miss"] += 1; l = s.fill(k, a, False)
        s.touch(l); return l.data[(a % LINE) // 4]
    def store(s, k, a, v):
        l = s.find(k, a)
        if l and l.st in (M, E): s.stats["hit"] += 1; l.st = M
        elif l and l.st == S:                                              # upgrade: invalidate the other sharers
            s.stats["hit"] += 1
            for j in range(s.n):
                if j != k:
                    o = s.find(j, a)
                    if o and s.bug != "no_invalidate": o.st = I; s.stats["inval"] += 1
            l.st = M
        else: s.stats["miss"] += 1; l = s.fill(k, a, True)
        l.data[(a % LINE) // 4] = v & 0xFFFFFFFF; s.touch(l)
    def invariants(s):
        seen = {}
        for k in range(s.n):
            for st in range(SETS):
                for l in s.c[k][st]:
                    if l.st == I: continue
                    seen.setdefault((l.tag, st), []).append((k, l))
        for key, ls in seen.items():
            owners = [x for x in ls if x[1].st in (M, E)]
            if owners and len(ls) > 1: return f"line {key}: M/E copy coexists with another copy"
            if len(owners) > 1: return f"line {key}: two owners"
            vals = {tuple(l.data) for _, l in ls if l.st == S}
            if len(vals) > 1: return f"line {key}: shared copies differ"
        return None

def stress(seed, ops=4000, bug=None, addrs=24):
    r = random.Random(seed); cl = Cluster(bug=bug); gold = {}
    for i in range(ops):
        k = r.randrange(cl.n); a = 0x1000 + 4 * r.randrange(addrs) + (LINE * 8 * r.randrange(4))
        if r.random() < .4:
            v = r.getrandbits(32); cl.store(k, a, v); gold[a] = v
        else:
            got = cl.load(k, a)
            if got != gold.get(a, 0): return f"seed {seed} op {i}: core {k} read {a:#x} = {got:#x}, last store was {gold.get(a, 0):#x}", cl
        m = cl.invariants()
        if m: return f"seed {seed} op {i}: {m}", cl
    return None, cl

if __name__ == "__main__":
    bad = 0
    tot = {}
    for sd in range(60):
        e, cl = stress(sd)
        if e: bad += 1; print("FAIL", e)
        for k, v in cl.stats.items(): tot[k] = tot.get(k, 0) + v
    print(f"60 random runs x 4000 operations, 4 cores: {tot}")
    for bug in ("no_invalidate", "m_stays_m"):
        caught = sum(1 for sd in range(10) if stress(sd, bug=bug)[0])
        print(f"fault injection '{bug}': caught in {caught}/10 runs")
        if caught < 10: bad += 1; print("FAIL fault injection not always caught")
    print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
