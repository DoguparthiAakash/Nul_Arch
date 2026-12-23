// Package: bench
// Version: 1.0
// Depends: fib
// Description: runs the fib package and reports instructions retired (needs fib)
int main(int argc, int av) {
    int av2[3], before, after;
    av2[0] = 0; av2[1] = (int)"20"; av2[2] = 0;
    before = __csrr(5);
    __call(FIB_LOAD, 2, (int)av2);
    after = __csrr(5);
    puts("fib 20 took "); putuint(after - before); puts(" instructions on the NUL core\n");
    return 0;
}
