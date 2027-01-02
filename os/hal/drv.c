/* NXD-1 platform drivers for NUL-Linux and NUL-BSD: GPIO, CRC-32 engine, MAC4 matrix engine, DMA engine (used to copy pages on fork).
   The drivers are used only when the boot loader says the NXD-1 peripherals are present (word 0x4E584431 at 0x80037FF0); otherwise the
   devices do not exist and the kernel falls back to software. Register layout: docs/architecture/NUL_NXD1.md. */
#include "kvm.h"
#define PLATADDR 0x80037FF0
int *R(int a) { return (int *)a; }     /* device register access: *R(addr) */
#define GPIO 0xF0000300
#define CRC  0xF0000000
#define DMA  0xF0000200
#define MAC  0xF0000400
int nxd1;
static int mac_in[8];
static int mac_out[16];
static int mac_ready;

void drv_init(void) { nxd1 = (*R(PLATADDR) == 0x4E584431); }

/* id: 1 gpio, 2 crc, 3 mac; 0 = no such device */
int drv_lookup(char *path) {
    if (!nxd1) return 0;
    if (!strcmp(path, "/dev/gpio")) return 1;
    if (!strcmp(path, "/dev/crc")) return 2;
    if (!strcmp(path, "/dev/mac")) return 3;
    return 0;
}
void drv_open(int id) {
    if (id == 2) (*R(CRC)) = 1;              /* restart the checksum */
}
/* read up to m bytes at offset off into tmp; returns the byte count (0 = end of file) */
int drv_read(int id, int off, char *tmp, int m) {
    int v, i;
    if (id == 1) { if (off >= 1) return 0; tmp[0] = (*R(GPIO + 4)); return 1; }
    if (id == 2) {
        if (off >= 4) return 0;
        v = (*R(CRC + 8));
        if (m > 4 - off) m = 4 - off;
        for (i = 0; i < m; i++) tmp[i] = (v >> (8 * (off + i))) & 255;
        return m;
    }
    if (id == 3) {
        if (!mac_ready || off >= 64) return 0;
        if (m > 64 - off) m = 64 - off;
        for (i = 0; i < m; i++) tmp[i] = (mac_out[(off + i) >> 2] >> (8 * ((off + i) & 3))) & 255;
        return m;
    }
    return 0;
}
/* write m bytes at offset off from tmp; returns the byte count */
int drv_write(int id, int off, char *tmp, int m) {
    int i;
    if (id == 1) { (*R(GPIO)) = tmp[m - 1] & 255; return m; }
    if (id == 2) { for (i = 0; i < m; i++) (*R(CRC + 12)) = tmp[i] & 255; return m; }
    if (id == 3) {
        /* 32 bytes in: 4 row words of A, then 4 column words of B (B transposed); the 16 results are read back after the last byte */
        if (off == 0) mac_ready = 0;              /* a new tile starts with the first byte written */
        for (i = 0; i < m && off + i < 32; i++) {
            int w = (off + i) >> 2, sh = 8 * ((off + i) & 3);
            mac_in[w] = (mac_in[w] & ~(255 << sh)) | ((tmp[i] & 255) << sh);
        }
        if (off + m >= 32) {
            (*R(MAC)) = (int)mac_in; (*R(MAC + 4)) = (int)(mac_in + 4); (*R(MAC + 8)) = (int)mac_out; (*R(MAC + 12)) = 1;
            while ((*R(MAC + 12)) & 1) { }
            mac_ready = 1;
        }
        return m;
    }
    return m;
}
/* copy one page; the DMA engine does it when present */
void page_copy(void *dst, void *src) {
    if (!nxd1) { memcpy(dst, src, PG); return; }
    (*R(DMA)) = (int)src; (*R(DMA + 4)) = (int)dst; (*R(DMA + 8)) = PG / 4; (*R(DMA + 12)) = 1;
    while ((*R(DMA + 12)) & 1) { }
}
