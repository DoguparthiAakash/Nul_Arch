unsigned steps(unsigned n) {
    unsigned c = 0;
    while (n != 1) {
        if (n & 1) n = 3 * n + 1; else n = n >> 1;
        c++;
    }
    return c;
}

int main() {
    unsigned best = 0, who = 0;
    for (unsigned n = 1; n < 60; n++) {
        unsigned s = steps(n);
        if (s > best) { best = s; who = n; }
    }
    print(who);     // 54
    print(best);    // 112
    return best;
}
