/* libnul: a small C library for NUL programs, compiled by NULCC into libnul.o.
   Only what the compiler supports today: int, short, char, pointers, no structs. Not a libc; musl comes later. */

int strlen(char *s) { int n = 0; while (s[n]) n++; return n; }

int strcmp(char *a, char *b) {
    while (*a && *a == *b) { a++; b++; }
    return (*a & 255) - (*b & 255);
}

int strncmp(char *a, char *b, int n) {
    while (n > 0 && *a && *a == *b) { a++; b++; n--; }
    if (n == 0) return 0;
    return (*a & 255) - (*b & 255);
}

char *strcpy(char *d, char *s) { char *r = d; while (*s) { *d = *s; d++; s++; } *d = 0; return r; }

char *memcpy(char *d, char *s, int n) { char *r = d; while (n > 0) { *d = *s; d++; s++; n--; } return r; }

char *memset(char *d, int c, int n) { char *r = d; while (n > 0) { *d = c; d++; n--; } return r; }

int memcmp(char *a, char *b, int n) {
    while (n > 0) { if (*a != *b) return (*a & 255) - (*b & 255); a++; b++; n--; }
    return 0;
}

int abs(int x) { if (x < 0) return -x; return x; }

int atoi(char *s) {
    int sign = 1, v = 0;
    while (*s == ' ') s++;
    if (*s == '-') { sign = -1; s++; }
    while (*s >= '0' && *s <= '9') { v = v * 10 + (*s - '0'); s++; }
    return v * sign;
}
