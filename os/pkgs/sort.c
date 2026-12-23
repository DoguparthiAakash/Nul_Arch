// Package: sort
// Version: 1.0
// Depends:
// Description: sort N1 N2 ... prints the numbers in ascending order
int main(int argc, int av) {
    int v[8], n = 0, i, j, t;
    for (i = 1; i < argc && n < 8; i++) { v[n] = atoi(argv_at(av, i)); n++; }
    for (i = 0; i < n; i++) for (j = 0; j + 1 < n - i; j++) if (v[j] > v[j + 1]) { t = v[j]; v[j] = v[j + 1]; v[j + 1] = t; }
    for (i = 0; i < n; i++) { putint(v[i]); putc(32); }
    putc(10);
    return n;
}
