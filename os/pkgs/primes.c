// Package: primes
// Version: 1.0
// Depends:
// Description: primes N lists the primes up to N (at most 500)
int main(int argc, int av) {
    char sieve[501];
    int n = argc > 1 ? atoi(argv_at(av, 1)) : 50, i, j, count = 0;
    if (n > 500) n = 500;
    for (i = 0; i <= n; i++) sieve[i] = 1;
    for (i = 2; i <= n; i++) {
        if (!sieve[i]) continue;
        putint(i); putc(32); count++;
        for (j = i * i; j <= n; j += i) sieve[j] = 0;
    }
    puts("\n("); putint(count); puts(" primes)\n");
    return count;
}
