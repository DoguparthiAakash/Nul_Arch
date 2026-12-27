#include "kvm.h"
static char used[NPAGES];
static int nfree = NPAGES;
static int hint = 0;
static int cptr = 0;

/* string and memory functions (the kernel does not link lib/libnul.c); word loops when everything is aligned */
void *memset(void *d, int c, int n) {
    char *p = (char *)d;
    if (c == 0 && !((int)p & 3) && !(n & 3)) { int *w = (int *)p; int i, m = n >> 2; for (i = 0; i < m; i++) w[i] = 0; return d; }
    while (n-- > 0) *p++ = c;
    return d;
}
void *memcpy(void *d, void *s, int n) {
    char *a = (char *)d, *b = (char *)s;
    if (!(((int)a | (int)b | n) & 3)) { int *x = (int *)a, *y = (int *)b; int i, m = n >> 2; for (i = 0; i < m; i++) x[i] = y[i]; return d; }
    while (n-- > 0) *a++ = *b++;
    return d;
}
int strlen(char *s) { int n = 0; while (s[n]) n++; return n; }
int strcmp(char *a, char *b) { while (*a && *a == *b) { a++; b++; } return (*a & 255) - (*b & 255); }
int strncmp(char *a, char *b, int n) {
    while (n > 0 && *a && *a == *b) { a++; b++; n--; }
    return n == 0 ? 0 : (*a & 255) - (*b & 255);
}
char *strcpy(char *d, char *s) { char *r = d; while ((*d++ = *s++)) ; return r; }

int *page_alloc(void) {
    int n, i;
    for (n = 0; n < NPAGES; n++) {
        i = (hint + n) % NPAGES;
        if (!used[i]) {
            used[i] = 1; nfree--; hint = i + 1;
            int *p = (int *)(POOL + i * PG);
            memset(p, 0, PG);
            return p;
        }
    }
    return 0;
}
void page_free(void *p) {
    int i = ((int)p - POOL) >> 12;
    if (i >= 0 && i < NPAGES && used[i]) { used[i] = 0; nfree++; }
}
int pages_free(void) { return nfree; }
int *vm_new(void) { return page_alloc(); }

int *vm_pte(int *root, int va, int create) {
    int *e = &root[(va >> 22) & 0x3FF];
    if (!(*e & PTE_V)) {
        if (!create) return 0;
        int *t = page_alloc();
        if (!t) return 0;
        *e = (int)t | PTE_V;
    }
    int *t2 = (int *)(*e & ~0xFFF);
    return &t2[(va >> 12) & 0x3FF];
}
int vm_map(int *root, int va, int flags) {
    int *pte = vm_pte(root, va, 1);
    if (!pte) return -1;
    if (*pte & PTE_V) return 0;
    int *pg = page_alloc();
    if (!pg) return -1;
    *pte = (int)pg | flags | PTE_V;
    return 0;
}
int vm_phys(int *root, int va, int need) {
    int *pte = vm_pte(root, va, 0);
    if (!pte || !(*pte & PTE_V) || (*pte & need) != need) return 0;
    return (*pte & ~0xFFF) | (va & 0xFFF);
}
int *vm_fork(int *root) {
    int *n = vm_new();
    int i, j;
    if (!n) return 0;
    for (i = 0; i < 1024; i++) {
        if (!(root[i] & PTE_V)) continue;
        int *t = (int *)(root[i] & ~0xFFF);
        for (j = 0; j < 1024; j++) {
            if (!(t[j] & PTE_V)) continue;
            int va = (i << 22) | (j << 12);
            int *np = vm_pte(n, va, 1);
            int *pg = page_alloc();
            if (!np || !pg) { vm_free(n); return 0; }
            memcpy(pg, (void *)(t[j] & ~0xFFF), PG);
            *np = (int)pg | (t[j] & 0xFFF);
        }
    }
    return n;
}
void vm_free(int *root) {
    int i, j;
    for (i = 0; i < 1024; i++) {
        if (!(root[i] & PTE_V)) continue;
        int *t = (int *)(root[i] & ~0xFFF);
        for (j = 0; j < 1024; j++) if (t[j] & PTE_V) page_free((void *)(t[j] & ~0xFFF));
        page_free(t);
    }
    page_free(root);
}
int copyin(int *root, char *dst, int uva, int n) {
    int i;
    for (i = 0; i < n; i++) {
        int pa = vm_phys(root, uva + i, PTE_R);
        if (!pa) return -1;
        dst[i] = *(char *)pa;
    }
    return 0;
}
int copyout(int *root, int uva, char *src, int n) {
    int i;
    for (i = 0; i < n; i++) {
        int pa = vm_phys(root, uva + i, PTE_W);
        if (!pa) return -1;
        *(char *)pa = src[i];
    }
    return 0;
}
int copyinstr(int *root, char *dst, int uva, int max) {
    int i;
    for (i = 0; i < max - 1; i++) {
        int pa = vm_phys(root, uva + i, PTE_R);
        if (!pa) return -1;
        dst[i] = *(char *)pa;
        if (!dst[i]) return i;
    }
    dst[i] = 0;
    return -1;
}
void kputc(int c) {
    if (cptr < CONSMAX) { *(int *)(CONS + 4 * cptr) = c; cptr++; }
}
void kputs(char *s) { while (*s) kputc(*s++); }
void kputn(int v) {
    char b[12]; int n = 0;
    if (v < 0) { kputc('-'); v = -v; }
    if (v == 0) kputc('0');
    while (v) { b[n++] = '0' + v % 10; v /= 10; }
    while (n) kputc(b[--n]);
}
