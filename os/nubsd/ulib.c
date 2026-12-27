/* NUL-BSD system call wrappers: numbers per os/nubsd/os.c, failure is r1 = -1 with errno set by the stub in ucrt0.nul. */
#include "ucommon.h"
int errno;
extern int sys_r2;
int read(int fd, char *b, int n) { return sys(3, fd, (int)b, n); }
int write(int fd, char *b, int n) { return sys(4, fd, (int)b, n); }
int open(char *p, int f) { return sys(5, (int)p, f, 0); }
int close(int fd) { return sys(6, fd, 0, 0); }
int fork(void) { return sys(2, 0, 0, 0); }
int execve(char *p, char **argv) { return sys(59, (int)p, (int)argv, 0); }
int waitpid(int pid, int *st) { return sys(7, pid, (int)st, 0); }
void exit(int c) { sys(1, c, 0, 0); for (;;) ; }
int getpid(void) { return sys(20, 0, 0, 0); }
int pipe(int *fds) { int r = sys(42, 0, 0, 0); if (r < 0) return -1; fds[0] = r; fds[1] = sys_r2; return 0; }
int dup2(int a, int b) { return sys(90, a, b, 0); }
int lseek(int fd, int o, int w) { return sys(199, fd, o, w); }
int unlink(char *p) { return sys(10, (int)p, 0, 0); }
int getdents(int fd, char *b, int n) { return sys(196, fd, (int)b, n); }
int sbrk(int n) { int old = sys(17, 0, 0, 0); if (sys(17, old + n, 0, 0) != old + n) return -1; return old; }
int yield(void) { return sys(331, 0, 0, 0); }
int sysctl(char *name, char *buf, int n) { return sys(202, (int)name, (int)buf, n); }
void osname(char *buf) { sysctl("kern.ostype", buf, 32); }
int freepages(void) { char b[16]; if (sysctl("vm.pages_free", b, 16) < 0) return -1; return atoi(b); }
