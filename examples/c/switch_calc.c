int apply(int op, int a, int b) {
    switch (op) {
        case 0: return a + b;
        case 1: return a - b;
        case 2: return a * b;
        case 3: return b ? a / b : 0;
        default: return -1;
    }
}

int main() {
    for (int op = 0; op < 5; op++) print(apply(op, 20, 6));
    int x = 5;
    print((x > 3 && x < 10) ? 100 : 200);
    print(x < 3 || x == 5);
    return apply(2, 6, 7);
}
