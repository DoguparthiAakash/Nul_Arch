int gcd(int a, int b) {
    while (b) {
        int t = a % b;
        a = b;
        b = t;
    }
    return a;
}

int is_prime(int n) {
    if (n < 2) return 0;
    for (int d = 2; d * d <= n; d++)
        if (n % d == 0) return 0;
    return 1;
}

int digit_sum(int n) {
    int s = 0;
    while (n > 0) { s += n % 10; n /= 10; }
    return s;
}

int main() {
    print(gcd(1071, 462));     // 21
    int primes = 0;
    for (int n = 1; n < 100; n++) primes += is_prime(n);
    print(primes);             // 25
    print(digit_sum(987654));  // 39
    return primes;
}
