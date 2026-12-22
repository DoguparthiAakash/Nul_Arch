int popcount_c(unsigned x) {
    int n = 0;
    while (x) { n += x & 1; x >>= 1; }
    return n;
}

int main() {
    unsigned v = 0xF0F0A5u;
    print(__popcnt(v));          // one instruction
    print(popcount_c(v));        // a loop in plain C: same answer
    print(31 - __clz(v));        // index of the highest set bit
    print(__bswap(0x11223344u)); // byte swap
    print(__ctz(0x500u));        // trailing zeros
    return __popcnt(v);
}
