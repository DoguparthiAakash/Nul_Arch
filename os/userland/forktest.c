#include "ucommon.h"
int main(void) {
    int i, pid, st, sum = 0, pids[5], n = 0;
    int x = 100;
    for (i = 0; i < 5; i++) {
        pid = fork();
        if (pid == 0) { x += i; exit(x - 100 + 10 * i); }       /* each child has its own copy of x */
        pids[n++] = pid;
    }
    for (i = 0; i < n; i++) { waitpid(pids[i], &st); sum += (st >> 8) & 255; }
    puts("forktest: children exited with sum "); putn(sum); puts(", parent x still "); putn(x); puts("\n");
    return 0;
}
