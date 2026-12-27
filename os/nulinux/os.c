/* NUL-Linux: Linux-flavoured personality. Own implementation; system call numbers follow the 32-bit Linux table for the calls it has,
   results are -errno, /proc is generated on open, scheduler is plain round robin. No Linux source code is used and Linux programs cannot run on it. */
#include "../kern/kern.h"
int os_creat(int f) { return f & 0x40; }
int os_trunc(int f) { return f & 0x200; }
int os_append(int f) { return f & 0x400; }
int os_sigstatus(int sig) { return sig; }
void os_setret(struct proc *p, int r) { p->frame[1] = r; }
char *os_name(void) { return "NUL-Linux"; }
void os_tick(struct proc *p) { }
void os_boot(void) {
    kputs("NUL-Linux 0.1 (own kernel for NUL-N1, paging, round-robin scheduler)\n");
    kputs("mem: "); kputn(pages_free() * 4); kputs(" kB page pool\n");
}
int os_pick(int cur) {
    int i;
    for (i = 1; i <= NPROC; i++) { int j = (cur + i) % NPROC; if (proctab[j].state == P_RUN) return j; }
    return -1;
}
struct file *os_special(char *path) {
    struct file *f;
    char *n;
    if (strncmp(path, "/proc/", 6)) return 0;
    n = path + 6;
    f = buf_file();
    if (!f) return 0;
    if (!strcmp(n, "version")) bputs(f, "NUL-Linux version 0.1 (nul-n1) #1\n");
    else if (!strcmp(n, "uptime")) { bputn(f, nticks); bputs(f, " ticks "); bputn(f, hal_time()); bputs(f, " instructions\n"); }
    else if (!strcmp(n, "meminfo")) { bputs(f, "MemTotal: "); bputn(f, NPAGES * 4); bputs(f, " kB\nMemFree: "); bputn(f, pages_free() * 4); bputs(f, " kB\n"); }
    else if (!strcmp(n, "cpuinfo")) bputs(f, "processor : 0\nmodel name : NUL-N1\nisa : nul-isa 83 instructions\n");
    else if (!strcmp(n, "self/status")) {
        bputs(f, "Name: "); bputs(f, cur->name); bputs(f, "\nPid: "); bputn(f, cur->pid); bputs(f, "\nPPid: "); bputn(f, cur->ppid);
        bputs(f, "\nState: R (running)\nCpuInstr: "); bputn(f, cur->cpu); bputs(f, "\nTicks: "); bputn(f, cur->ticks); bputs(f, "\n");
    } else { file_close(f); return 0; }
    return f;
}
static char pathbuf[32];
int os_syscall(struct proc *p) {
    int n = p->frame[1], a = p->frame[2], b = p->frame[3], c = p->frame[4];
    switch (n) {
    case 1: k_exit(p, (a & 255) << 8); return RET_NONE;
    case 2: return k_fork(p);
    case 3: return k_read(p, a, b, c);
    case 4: return k_write(p, a, b, c);
    case 5: if (copyinstr(p->root, pathbuf, a, 32) < 0) return -E_FAULT; return k_open(p, pathbuf, b);
    case 6: return k_close(p, a);
    case 7: return k_wait(p, a <= 0 ? 0 : a, b);
    case 10: if (copyinstr(p->root, pathbuf, a, 32) < 0) return -E_FAULT; return k_unlink(p, pathbuf);
    case 11: if (copyinstr(p->root, pathbuf, a, 32) < 0) return -E_FAULT; return k_exec(p, pathbuf, b);
    case 13: return nticks;
    case 19: return k_lseek(p, a, b, c);
    case 20: return p->pid;
    case 37: return k_kill(a, b);
    case 41: return k_dup(p, a);
    case 42: return k_pipe(p, a);
    case 45: return k_brk(p, a);
    case 63: return k_dup2(p, a, b);
    case 64: return p->ppid;
    case 122: {
        char u[80];
        memset(u, 0, 80);
        strcpy(u, "NUL-Linux"); strcpy(u + 16, "nul"); strcpy(u + 32, "0.1"); strcpy(u + 48, "#1 own kernel"); strcpy(u + 64, "nul-n1");
        return copyout(p->root, a, u, 80) ? -E_FAULT : 0;
    }
    case 141: return k_getdents(p, a, b, c);
    case 158: p->yield = 1; return 0;
    }
    return -E_NOSYS;
}
