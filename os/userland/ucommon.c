#include "ucommon.h"
int strlen(char *s) { int n = 0; while (s[n]) n++; return n; }
int strcmp(char *a, char *b) { while (*a && *a == *b) { a++; b++; } return (*a & 255) - (*b & 255); }
char *strcpy(char *d, char *s) { char *r = d; while ((*d++ = *s++)) ; return r; }
void *memset(void *d, int c, int n) { char *p = (char *)d; while (n-- > 0) *p++ = c; return d; }
void *memcpy(void *d, void *s, int n) { char *a = (char *)d, *b = (char *)s; while (n-- > 0) *a++ = *b++; return d; }
char *strstr(char *h, char *n) {
    int l = strlen(n), i;
    if (!l) return h;
    for (i = 0; h[i]; i++) { int j = 0; while (j < l && h[i + j] == n[j]) j++; if (j == l) return h + i; }
    return 0;
}
void fputs(int fd, char *s) { write(fd, s, strlen(s)); }
void puts(char *s) { fputs(1, s); }
void putn(int v) {
    char b[12]; int n = 0, i = 0; char o[12];
    if (v < 0) { o[i++] = '-'; v = -v; }
    if (v == 0) b[n++] = '0';
    while (v) { b[n++] = '0' + v % 10; v /= 10; }
    while (n) o[i++] = b[--n];
    write(1, o, i);
}
int readfile(char *path, char *buf, int max) {
    int fd = open(path, O_RDONLY), n, t = 0;
    if (fd < 0) return -1;
    while (t < max - 1 && (n = read(fd, buf + t, max - 1 - t)) > 0) t += n;
    close(fd); buf[t] = 0; return t;
}
int atoi(char *s) { int v = 0; while (*s >= '0' && *s <= '9') v = v * 10 + *s++ - '0'; return v; }
