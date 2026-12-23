// Package: fib
// Version: 1.0
// Depends:
// Description: fib N prints the Nth Fibonacci number
int main(int argc, int av) {
    int n = argc > 1 ? atoi(argv_at(av, 1)) : 10, a = 0, b = 1, t, i;
    for (i = 0; i < n; i++) { t = a + b; a = b; b = t; }
    puts("fib("); putint(n); puts(") = "); putuint(a); putc(10);
    return a;
}
