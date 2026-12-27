/* Portable user library interface. The system call layer (ulib.c) and the flag values (uflags.h) belong to each OS. */
#include "uflags.h"
int sys(int n, int a, int b, int c);
extern int errno;
int read(int fd, char *buf, int n);
int write(int fd, char *buf, int n);
int open(char *path, int flags);
int close(int fd);
int fork(void);
int execve(char *path, char **argv);
int waitpid(int pid, int *status);
void exit(int code);
int getpid(void);
int pipe(int *fds);
int dup2(int a, int b);
int lseek(int fd, int off, int whence);
int unlink(char *path);
int getdents(int fd, char *buf, int n);
int sbrk(int n);
int yield(void);
int freepages(void);
void osname(char *buf);
/* common code (ucommon.c) */
int strlen(char *s);
int strcmp(char *a, char *b);
char *strcpy(char *d, char *s);
void *memset(void *d, int c, int n);
void *memcpy(void *d, void *s, int n);
char *strstr(char *h, char *n);
void fputs(int fd, char *s);
void puts(char *s);
void putn(int v);
int readfile(char *path, char *buf, int max);
int atoi(char *s);
