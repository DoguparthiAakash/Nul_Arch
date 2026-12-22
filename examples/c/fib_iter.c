int fib_rec(int n) {
    if (n < 2) return n;
    return fib_rec(n - 1) + fib_rec(n - 2);
}

int main() {
    int a = 0, b = 1;
    for (int i = 0; i < 12; i++) {
        print(a);
        int t = a + b;
        a = b;
        b = t;
    }
    print(fib_rec(15));    // 610
    return fib_rec(10);    // 55
}
