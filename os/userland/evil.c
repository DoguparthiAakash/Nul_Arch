#include "ucommon.h"
int main(int argc, char **argv) {
    int which = argc > 1 ? atoi(argv[1]) : 0;
    int *p;
    if (which == 1) { p = (int *)main; puts("evil: writing to my own code page\n"); *p = 0; }
    else if (which == 2) { p = (int *)0x80000000; puts("evil: reading kernel memory\n"); which = *p; }
    else if (which == 3) { void (*f)(void); int a = 0x00500000; f = (void *)a; puts("evil: jumping to my data page\n"); f(); }
    puts("evil: not reached\n");
    return 0;
}
