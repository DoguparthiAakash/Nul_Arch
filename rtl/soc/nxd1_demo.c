/* NXD-1 demo application (called by the firmware nxd1_fw.c). Prints over the console engine; uses CRC-32, DMA, GPIO and the watchdog. */
int buf[8];
int dst[8];
int ma[4];
int mb_[4];
int mc[16];
int app_main(void) {
    int *crc = (int *)0xF0000000;
    int *wdt = (int *)0xF0000100;
    int *dma = (int *)0xF0000200;
    int *sys = (int *)0xF0000300;
    int i, s;
    if (sys[2] & 1) { print(0x57445421); return 0; }      /* watchdog reset seen: "WDT!" */
    print(6 * 7);
    print(1000 / 7);
    print(1000 % 7);
    crc[0] = 1;                                           /* CRC-32 of "123456789" */
    for (i = 0; i < 9; i++) crc[3] = 49 + i;
    print(crc[2]);                                        /* expect 0xCBF43926 */
    for (i = 0; i < 8; i++) buf[i] = i * i + 1;
    dma[0] = (int)buf; dma[1] = (int)dst; dma[2] = 8; dma[3] = 1;
    while (dma[3] & 1) { }
    s = 0;
    for (i = 0; i < 8; i++) s += dst[i];
    print(s);                                             /* expect 1+2+5+10+17+26+37+50 = 148 */
    {   /* 4x4 int8 matrix tile on the MAC4 engine, checked against a software loop */
        int *mac = (int *)0xF0000400; int j, k, ok = 1, e, v, w;
        ma[0] = 0x04030201; ma[1] = 0xFFFE0100; ma[2] = 0x7F800102; ma[3] = 0x01010101;
        mb_[0] = 0x01020304; mb_[1] = 0x05FA0301; mb_[2] = 0x80017F00; mb_[3] = 0x10F0100F;
        mac[0] = (int)ma; mac[1] = (int)mb_; mac[2] = (int)mc; mac[3] = 1;
        while (mac[3] & 1) { }
        for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) {
            e = 0;
            for (k = 0; k < 4; k++) { v = (ma[i] << (24 - 8 * k)) >> 24; w = (mb_[j] << (24 - 8 * k)) >> 24; e += v * w; }
            if (mc[4 * i + j] != e) ok = 0;
        }
        print(ok);                                        /* expect 1 */
    }
    sys[0] = 0xA5;
    print(sys[1]);                                        /* gpio_in */
    wdt[1] = 300; wdt[0] = 1;                             /* arm the watchdog and never kick it */
    while (1) { }
    return 0;
}
