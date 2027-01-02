/* devtest: exercises the NXD-1 drivers through the normal file interface: /dev/gpio, /dev/crc, /dev/mac. */
#include "ucommon.h"
static void puthex(int v) { int i; char c[2]; c[1] = 0; for (i = 28; i >= 0; i -= 4) { int d = (v >> i) & 15; c[0] = d < 10 ? '0' + d : 'a' + d - 10; puts(c); } }
int main(void) {
    int fd, n, i, j, k, bad = 0, e;
    char b[64];
    int a[8], c[16];
    fd = open("/dev/gpio", 1);
    if (fd < 0) { puts("devtest: no /dev/gpio (platform has no NXD-1 peripherals)\n"); return 1; }
    b[0] = 0x5A; write(fd, b, 1); close(fd);
    fd = open("/dev/gpio", 0); n = read(fd, b, 1); close(fd);
    puts("devtest: gpio pins 0x"); puthex(b[0] & 255); puts(" (read "); putn(n); puts(" byte)\n");
    fd = open("/dev/crc", 1); write(fd, "123456789", 9);
    n = read(fd, b, 4); close(fd);
    puts("devtest: crc32 of 123456789 = 0x"); puthex((b[0] & 255) | ((b[1] & 255) << 8) | ((b[2] & 255) << 16) | ((b[3] & 255) << 24)); puts("\n");
    for (i = 0; i < 8; i++) a[i] = 0;
    for (i = 0; i < 32; i++) b[i] = (i * 7 + 3) & 127;              /* small positive bytes; row/column words, low byte first */
    for (i = 0; i < 32; i++) a[i >> 2] |= (b[i] & 255) << (8 * (i & 3));
    fd = open("/dev/mac", 1); write(fd, b, 32); close(fd);
    fd = open("/dev/mac", 0);
    n = 0; while (n < 64) { int m = read(fd, (char *)c + n, 64 - n); if (m <= 0) break; n += m; }
    close(fd);
    for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) {
        e = 0;
        for (k = 0; k < 4; k++) e += ((a[i] >> (8 * k)) & 255) * ((a[4 + j] >> (8 * k)) & 255);
        if (c[4 * i + j] != e) bad++;
    }
    puts("devtest: mac4 read "); putn(n); puts(" bytes, mismatches "); putn(bad); puts("\n");
    puts("devtest: done\n");
    return 0;
}
