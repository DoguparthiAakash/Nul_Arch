#include "ucommon.h"
int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 1000, i, s = 0, st;
    for (i = 0; i < n; i++) s += i & 255;
    puts("spin: done "); putn(s); puts("\n");
    return 0;
}
