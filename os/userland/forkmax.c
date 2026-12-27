#include "ucommon.h"
int main(void) {
    int n = 0, pid, st, reaped = 0;
    for (;;) {
        pid = fork();
        if (pid == 0) { yield(); exit(0); }
        if (pid < 0) break;
        n++;
    }
    puts("forkmax: process table full after "); putn(n); puts(" children, errno "); putn(errno); puts("\n");
    while (waitpid(-1, &st) > 0) reaped++;
    puts("forkmax: reaped "); putn(reaped); puts("\n");
    return 0;
}
