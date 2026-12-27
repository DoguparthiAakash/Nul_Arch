/* NUL-BSD: BSD-flavoured personality. Own implementation; numbering follows the traditional BSD table where the call exists, failures return
   -1 with errno in r2, pipe() returns both descriptors in registers, configuration is read through sysctl names, the scheduler is a
   multilevel feedback priority scheduler (CPU usage raises the priority number, usage decays). No BSD source code is used; BSD programs cannot run on it. */
#include "../kern/kern.h"
int os_creat(int f) { return f & 0x200; }
int os_trunc(int f) { return f & 0x400; }
int os_append(int f) { return f & 8; }
int os_sigstatus(int sig) { return sig; }
void os_setret(struct proc *p, int r) {
    if (r < 0) { p->frame[1] = -1; p->frame[2] = -r; } else p->frame[1] = r;
}
char *os_name(void) { return "NUL-BSD"; }
void os_boot(void) {
    kputs("NUL-BSD 0.1 (own kernel for NUL-N1, paging, multilevel feedback scheduler)\n");
    kputs("real memory = "); kputn(pages_free() * 4096); kputs(" bytes\n");
}
void os_tick(struct proc *p) {
    int i;
    p->usage++;
    if (nticks % 16 == 0) for (i = 0; i < NPROC; i++) proctab[i].usage = proctab[i].usage * 2 / 3;
}
int os_pick(int cur) {
    int i, best = -1, bp = 1000;
    for (i = 1; i <= NPROC; i++) {
        int j = (cur + i) % NPROC;
        if (proctab[j].state != P_RUN) continue;
        proctab[j].prio = proctab[j].usage / 4;
        if (proctab[j].prio < bp) { bp = proctab[j].prio; best = j; }
    }
    return best;
}
struct file *os_special(char *path) { return 0; }
static char pathbuf[32];
static char sbuf[48];
static int sysctl_get(char *name, char *out) {
    out[0] = 0;
    if (!strcmp(name, "kern.ostype")) strcpy(out, "NUL-BSD");
    else if (!strcmp(name, "kern.osrelease")) strcpy(out, "0.1");
    else if (!strcmp(name, "kern.hostname")) strcpy(out, "nul");
    else if (!strcmp(name, "hw.machine")) strcpy(out, "nul-n1");
    else if (!strcmp(name, "hw.ncpu")) strcpy(out, "1");
    else if (!strcmp(name, "hw.physmem") || !strcmp(name, "vm.pages_free") || !strcmp(name, "kern.ticks") || !strcmp(name, "kern.instructions")) {
        int v = !strcmp(name, "hw.physmem") ? NPAGES * 4096 : !strcmp(name, "vm.pages_free") ? pages_free() : !strcmp(name, "kern.ticks") ? nticks : hal_time();
        char t[12]; int n = 0, i = 0;
        if (v == 0) t[n++] = '0';
        while (v) { t[n++] = '0' + v % 10; v /= 10; }
        while (n) out[i++] = t[--n];
        out[i] = 0;
    } else return -E_NOENT;
    return strlen(out);
}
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
    case 17: return k_brk(p, a);
    case 20: return p->pid;
    case 37: return k_kill(a, b);
    case 39: return p->ppid;
    case 41: return k_dup(p, a);
    case 42: return k_pipe(p, 0);
    case 59: if (copyinstr(p->root, pathbuf, a, 32) < 0) return -E_FAULT; return k_exec(p, pathbuf, b);
    case 90: return k_dup2(p, a, b);
    case 196: return k_getdents(p, a, b, c);
    case 199: return k_lseek(p, a, b, c);
    case 202: {
        int r;
        if (copyinstr(p->root, pathbuf, a, 32) < 0) return -E_FAULT;
        r = sysctl_get(pathbuf, sbuf);
        if (r < 0) return r;
        if (r + 1 > c) return -E_NOMEM;
        return copyout(p->root, b, sbuf, r + 1) ? -E_FAULT : r;
    }
    case 331: p->yield = 1; return 0;
    }
    return -E_NOSYS;
}
