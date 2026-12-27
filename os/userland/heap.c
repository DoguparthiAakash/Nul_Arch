#include "ucommon.h"
int main(void) {
    int *p, i, sum = 0, n = 3 * 1024;
    p = (int *)sbrk(n * 4);
    if ((int)p < 0) { puts("heap: sbrk failed\n"); return 1; }
    for (i = 0; i < n; i++) p[i] = i;
    for (i = 0; i < n; i++) sum += p[i];
    puts("heap: 12 KiB from sbrk, checksum "); putn(sum); puts("\n");
    return 0;
}
