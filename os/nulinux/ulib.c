/* NUL-Linux system call wrappers: numbers per os/nulinux/os.c, failure is -errno from the kernel. */
#include "ucommon.h"
int errno;
static int ret(int r) { if (r < 0 && r > -4096) { errno = -r; return -1; } return r; }
int read(int fd, char *b, int n) { return ret(sys(3, fd, (int)b, n)); }
int write(int fd, char *b, int n) { return ret(sys(4, fd, (int)b, n)); }
int open(char *p, int f) { return ret(sys(5, (int)p, f, 0)); }
int close(int fd) { return ret(sys(6, fd, 0, 0)); }
int fork(void) { return ret(sys(2, 0, 0, 0)); }
int execve(char *p, char **argv) { return ret(sys(11, (int)p, (int)argv, 0)); }
int waitpid(int pid, int *st) { return ret(sys(7, pid, (int)st, 0)); }
void exit(int c) { sys(1, c, 0, 0); for (;;) ; }
int getpid(void) { return sys(20, 0, 0, 0); }
int pipe(int *fds) { return ret(sys(42, (int)fds, 0, 0)); }
int dup2(int a, int b) { return ret(sys(63, a, b, 0)); }
int lseek(int fd, int o, int w) { return ret(sys(19, fd, o, w)); }
int unlink(char *p) { return ret(sys(10, (int)p, 0, 0)); }
int getdents(int fd, char *b, int n) { return ret(sys(141, fd, (int)b, n)); }
int sbrk(int n) { int old = sys(45, 0, 0, 0); if (sys(45, old + n, 0, 0) != old + n) return -1; return old; }
int yield(void) { return sys(158, 0, 0, 0); }
void osname(char *buf) { char u[80]; sys(122, (int)u, 0, 0); strcpy(buf, u); }
int freepages(void) {
    char b[128]; char *p;
    if (readfile("/proc/meminfo", b, 128) < 0) return -1;
    p = strstr(b, "MemFree: ");
    return p ? atoi(p + 9) / 4 : -1;
}
