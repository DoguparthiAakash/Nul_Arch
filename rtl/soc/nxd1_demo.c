/* NXD-1 demo application (called by the firmware nxd1_fw.c). Prints over the console engine; uses CRC-32, DMA, GPIO and the watchdog. */
int buf[8];
int dst[8];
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
    sys[0] = 0xA5;
    print(sys[1]);                                        /* gpio_in */
    wdt[1] = 300; wdt[0] = 1;                             /* arm the watchdog and never kick it */
    while (1) { }
    return 0;
}
