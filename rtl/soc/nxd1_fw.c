/* NXD-1 firmware v0.1: runs from ROM at reset.
   1. power-on self-test: RAM pattern test, CRC-32 engine check, DMA engine check
   2. print a banner (NXD1 + version) and the self-test result over the console engine
   3. run the application (app_main, from nxd1_demo.c)
   4. idle with wfi (sleep pin high) until a timer tick, then halt
   Exit code of post(): 0 = all good, bit0 = RAM, bit1 = CRC, bit2 = DMA. */
#include "nxd1_demo.c"

void fw_sleep(int ticks);

int post(void) {
    int *crc = (int *)0xF0000000;
    int *dma = (int *)0xF0000200;
    int bad = 0, i;
    int *ram = (int *)0x80010000;
    for (i = 0; i < 16; i++) ram[i] = 0x55AA55AA ^ i;               /* pattern, then its complement */
    for (i = 0; i < 16; i++) if (ram[i] != (0x55AA55AA ^ i)) bad |= 1;
    for (i = 0; i < 16; i++) ram[i] = ~(0x55AA55AA ^ i);
    for (i = 0; i < 16; i++) if (ram[i] != ~(0x55AA55AA ^ i)) bad |= 1;
    crc[0] = 1;
    for (i = 0; i < 9; i++) crc[3] = 49 + i;
    if (crc[2] != 0xCBF43926) bad |= 2;
    for (i = 0; i < 4; i++) ram[i] = 100 + i;
    dma[0] = (int)ram; dma[1] = (int)(ram + 8); dma[2] = 4; dma[3] = 1;
    while (dma[3] & 1) { }
    for (i = 0; i < 4; i++) if (ram[8 + i] != 100 + i) bad |= 4;
    return bad;
}

int main(void) {
    int bad = post();
    print(0x4E584431);          /* "NXD1" */
    print(0x0001);              /* firmware version */
    print(bad);                 /* self-test result */
    if (bad) return bad;
    app_main();
    fw_sleep(200);              /* idle: wfi until the timer, then fall through to halt */
    return 0;
}
