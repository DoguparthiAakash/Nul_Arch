/* nulibc: the tiny C library shared by nush and every package. It is pasted in front of each source file by tools/build_nul_os.py.
   The terminal is two ring buffers in ordinary RAM, so it works on the simulators and the RTL without a device.
   Output  at 0x80039000: word 0 = characters written so far, then 512 one-word slots.
   Input   at 0x8003A000: word 0 = characters consumed, word 1 = characters typed, word 2 = idle flag, then 512 one-word slots. */
int putc(int c) { int *w = (int*)0x80039000; int n = *w; w[1 + (n & 511)] = c; *w = n + 1; return c; }
void puts(char *s) { while (*s) { putc(*s); s++; } }
void putuint(unsigned v) {
    char b[12]; int n = 0;
    if (v == 0) { putc('0'); return; }
    while (v) { b[n] = '0' + v % 10; v = v / 10; n++; }
    while (n) { n--; putc(b[n]); }
}
void putint(int v) { if (v < 0) { putc('-'); putuint(0 - (unsigned)v); } else putuint(v); }
int getc() {                                  /* next typed character, or -1 when there is none */
    int *w = (int*)0x8003A000; int h = w[0];
    if (h == w[1]) return -1;
    int c = w[3 + (h & 511)]; w[0] = h + 1; return c;
}
void idle() { int *w = (int*)0x8003A000; w[2] = 1; }   /* tells the host nothing will happen until a key is typed */
int streq(char *a, char *b) { while (*a && *a == *b) { a++; b++; } return *a == *b; }
int strlen(char *s) { int n = 0; while (s[n]) n++; return n; }
int atoi(char *s) {
    int neg = 0, v = 0;
    if (*s == '-') { neg = 1; s++; }
    while (*s >= '0' && *s <= '9') { v = v * 10 + (*s - '0'); s++; }
    return neg ? 0 - v : v;
}
char *argv_at(int av, int i) { int *a = (int*)av; return (char*)a[i]; }
