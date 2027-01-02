/* NUL Unix kernel library: processes, paging, files, pipes, exec, scheduler hooks. Written for NUL-N1; shared by NUL-Linux and NUL-BSD.
   Each OS supplies: os_errno.h (error numbers), os_syscall(), os_pick(), os_tick(), os_boot(), os_special(). */
#include "../hal/kvm.h"
#include "os_errno.h"
#define NPROC 12
#define NFD 12
#define NFILE 40
#define NINODE 48
#define NPIPE 6
#define PIPESZ 256
#define SLICE 300
#define P_FREE 0
#define P_RUN 1
#define P_BLOCK 2
#define P_ZOMBIE 3
#define K_FILE 1
#define K_EXEC 2
#define F_INODE 1
#define F_PIPER 2
#define F_PIPEW 3
#define F_CONS 4
#define F_NULL 5
#define F_ZERO 6
#define F_BUF 7
#define F_DIR 8
#define F_DEV 9
#define RET_NONE 0x7FFFFFF0
#define NARG 10
#define ARGLEN 48

struct inode { char name[24]; int kind; int size; char *data; int ro; int entry; int ntext; int ndata; int nbss; };
struct pipe { char buf[PIPESZ]; int r; int w; int n; int readers; int writers; int used; };
struct file { int refs; int kind; struct inode *ino; int off; struct pipe *pipe; int wr; int append; char *buf; int len; char path[24]; };
struct proc {
    int pid; int state; int ppid; int status; int killed; int *root; int frame[34];
    struct file *fd[NFD]; int wchan; int brk; int ticks; int cpu; int prio; int usage; int dispatched; int yield; int idx; char name[16];
};
extern struct proc proctab[NPROC];
extern struct proc *cur;
extern struct inode inodes[NINODE];
extern int ninodes;
extern int nticks;
extern int nswitch;
extern int nsyscalls;
extern int initrd[];

struct inode *ino_find(char *path);
struct inode *ino_create(char *path);
int is_dir(char *path);
struct file *file_alloc(int kind);
void file_close(struct file *f);
int fd_install(struct proc *p, struct file *f);
int k_open(struct proc *p, char *path, int flags);
int k_close(struct proc *p, int fd);
int k_read(struct proc *p, int fd, int uva, int n);
int k_write(struct proc *p, int fd, int uva, int n);
int k_lseek(struct proc *p, int fd, int off, int whence);
int k_pipe(struct proc *p, int uva);
int k_dup(struct proc *p, int fd);
int k_dup2(struct proc *p, int fd, int nfd);
int k_getdents(struct proc *p, int fd, int uva, int n);
int k_unlink(struct proc *p, char *path);
int k_fork(struct proc *p);
int k_exec(struct proc *p, char *path, int uargv);
void k_exit(struct proc *p, int status);
int k_wait(struct proc *p, int pid, int ustatus);
int k_brk(struct proc *p, int addr);
int k_kill(int pid, int sig);
int k_block(struct proc *p, int chan);
void k_wake(int chan);
struct proc *proc_find(int pid);
struct file *buf_file(void);
void bputs(struct file *f, char *s);
void bputn(struct file *f, int v);
int os_syscall(struct proc *p);
int os_pick(int curidx);
void os_tick(struct proc *p);
void os_boot(void);
void os_setret(struct proc *p, int r);
struct file *os_special(char *path);
char *os_name(void);
int os_creat(int flags);
int os_trunc(int flags);
int os_append(int flags);
int os_sigstatus(int sig);
void trap_c(void);
void kmain(void);
