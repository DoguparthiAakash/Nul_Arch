// Package: calc
// Version: 1.0
// Depends:
// Description: calc A OP B with OP one of + - x / % (uses the hardware divider)
int main(int argc, int av) {
    int a, b, r = 0; char *op;
    if (argc < 4) { puts("usage: calc A OP B   (OP: + - x / %)\n"); return 1; }
    a = atoi(argv_at(av, 1)); op = argv_at(av, 2); b = atoi(argv_at(av, 3));
    if (op[0] == '+') r = a + b;
    else if (op[0] == '-') r = a - b;
    else if (op[0] == 'x') r = a * b;
    else if (op[0] == '/') { if (b == 0) { puts("division by zero\n"); return 1; } r = a / b; }
    else if (op[0] == '%') { if (b == 0) { puts("division by zero\n"); return 1; } r = a % b; }
    else { puts("unknown operator\n"); return 1; }
    putint(r); putc(10);
    return r;
}
