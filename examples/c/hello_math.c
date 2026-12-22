// Arithmetic on 32-bit integers
int square(int x) { return x * x; }

int main() {
    int a = 7, b = 3;
    print(a + b);          // 10
    print(a - b);          // 4
    print(square(a));      // 49
    print(a / b);          // 2
    print(a % b);          // 1
    print(-a / b);         // -2, rounds toward zero like C
    print((a << 4) | b);   // 115
    return square(a) + b;  // main's return value is shown as the result
}
