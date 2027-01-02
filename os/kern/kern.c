#include "kern.h"
struct proc proctab[NPROC];
struct proc *cur;
struct inode inodes[NINODE];
int ninodes;
static struct file files[NFILE];
static struct pipe pipes[NPIPE];
static char argbuf[NARG][ARGLEN];
static int nextpid = 1;
int nticks;
int nswitch;
int nsyscalls;

/* ------------------------------------------------------------ inodes: a flat table of full path names (directories are prefixes) */
struct inode *ino_find(char *path) {
    int i;
    for (i = 0; i < ninodes; i++) if (inodes[i].kind && !strcmp(inodes[i].name, path)) return &inodes[i];
    return 0;
}
struct inode *ino_create(char *path) {
    struct inode *n;
    int i;
    if (strlen(path) >= 24) return 0;
    for (i = 0; i < ninodes; i++) if (!inodes[i].kind) break;
    if (i == ninodes) { if (ninodes == NINODE) return 0; ninodes++; }
    n = &inodes[i];
    memset(n, 0, sizeof(struct inode));
    strcpy(n->name, path);
    n->kind = K_FILE;
    n->data = (char *)page_alloc();
    if (!n->data) { n->kind = 0; return 0; }
    return n;
}
int is_dir(char *path) {
    int i, l = strlen(path);
    if (l == 1 && path[0] == '/') return 1;
    for (i = 0; i < ninodes; i++)
        if (inodes[i].kind && !strncmp(inodes[i].name, path, l) && inodes[i].name[l] == '/') return 1;
    return 0;
}
static void rootfs_init(void) {
    int *w = initrd;
    while (w[0]) {
        struct inode *n = &inodes[ninodes++];
        memcpy(n->name, w, 16);
        n->kind = w[4]; n->ro = 1;
        if (n->kind == K_EXEC) {
            n->entry = w[5]; n->ntext = w[6]; n->ndata = w[7]; n->nbss = w[8];
            n->data = (char *)(w + 9);
            w += 9 + (n->ntext >> 2) + ((n->ndata + 3) >> 2);
        } else {
            n->size = w[5];
            n->data = (char *)(w + 9);
            w += 9 + ((n->size + 3) >> 2);
        }
    }
}

/* ------------------------------------------------------------ open files */
struct file *file_alloc(int kind) {
    int i;
    for (i = 0; i < NFILE; i++) if (!files[i].refs) {
        memset(&files[i], 0, sizeof(struct file));
        files[i].refs = 1; files[i].kind = kind; return &files[i];
    }
    return 0;
}
void file_close(struct file *f) {
    if (--f->refs > 0) return;
    if (f->kind == F_PIPER) { f->pipe->readers--; k_wake((int)f->pipe); }
    if (f->kind == F_PIPEW) { f->pipe->writers--; k_wake((int)f->pipe); }
    if ((f->kind == F_PIPER || f->kind == F_PIPEW) && !f->pipe->readers && !f->pipe->writers) f->pipe->used = 0;
    if (f->kind == F_BUF && f->buf) page_free(f->buf);
    f->kind = 0;
}
int fd_install(struct proc *p, struct file *f) {
    int i;
    for (i = 0; i < NFD; i++) if (!p->fd[i]) { p->fd[i] = f; return i; }
    return -E_MFILE;
}
struct file *buf_file(void) {
    struct file *f = file_alloc(F_BUF);
    if (!f) return 0;
    f->buf = (char *)page_alloc();
    if (!f->buf) { f->kind = 0; f->refs = 0; return 0; }
    return f;
}
void bputs(struct file *f, char *s) { while (*s && f->len < PG - 1) f->buf[f->len++] = *s++; }
void bputn(struct file *f, int v) {
    char b[12]; int n = 0;
    if (v < 0) { bputs(f, "-"); v = -v; }
    if (v == 0) bputs(f, "0");
    while (v) { b[n++] = '0' + v % 10; v /= 10; }
    while (n) { char c[2]; c[0] = b[--n]; c[1] = 0; bputs(f, c); }
}
static struct file *dev_special(char *path) {
    struct file *f;
    int k = 0;
    if (!strcmp(path, "/dev/null")) k = F_NULL;
    else if (!strcmp(path, "/dev/zero")) k = F_ZERO;
    else if (!strcmp(path, "/dev/console") || !strcmp(path, "/dev/tty")) k = F_CONS;
    if (!k) {
        int id = drv_lookup(path);
        if (!id) return 0;
        f = file_alloc(F_DEV); if (!f) return 0;
        f->len = id; f->off = 0; f->append = 0; drv_open(id);
        return f;
    }
    f = file_alloc(k);
    return f;
}
int k_open(struct proc *p, char *path, int flags) {
    struct file *f = dev_special(path);
    struct inode *n;
    if (!f) f = os_special(path);
    if (!f) {
        n = ino_find(path);
        if (!n && os_creat(flags)) { n = ino_create(path); if (!n) return -E_NOSPC; }
        if (!n) {
            if (is_dir(path)) { f = file_alloc(F_DIR); if (!f) return -E_NFILE; strcpy(f->path, path); }
            else return -E_NOENT;
        } else {
            if (os_trunc(flags) && (flags & 3) != 0) {
                if (n->ro) { n->data = (char *)page_alloc(); if (!n->data) return -E_NOSPC; n->ro = 0; n->kind = K_FILE; }
                n->size = 0;
            }
            f = file_alloc(F_INODE);
            if (!f) return -E_NFILE;
            f->ino = n; f->wr = (flags & 3) != 0; f->append = os_append(flags);
        }
    }
    return fd_install(p, f);
}
int k_close(struct proc *p, int fd) {
    if (fd < 0 || fd >= NFD || !p->fd[fd]) return -E_BADF;
    file_close(p->fd[fd]); p->fd[fd] = 0; return 0;
}
int k_dup(struct proc *p, int fd) {
    int r;
    if (fd < 0 || fd >= NFD || !p->fd[fd]) return -E_BADF;
    r = fd_install(p, p->fd[fd]);
    if (r >= 0) p->fd[fd]->refs++;
    return r;
}
int k_dup2(struct proc *p, int fd, int nfd) {
    if (fd < 0 || fd >= NFD || !p->fd[fd] || nfd < 0 || nfd >= NFD) return -E_BADF;
    if (fd == nfd) return nfd;
    if (p->fd[nfd]) file_close(p->fd[nfd]);
    p->fd[nfd] = p->fd[fd]; p->fd[fd]->refs++;
    return nfd;
}
int k_block(struct proc *p, int chan) {
    p->state = P_BLOCK; p->wchan = chan;
    p->frame[32] -= 4;                       /* run the system call again when woken */
    return RET_NONE;
}
void k_wake(int chan) {
    int i;
    for (i = 0; i < NPROC; i++) if (proctab[i].state == P_BLOCK && proctab[i].wchan == chan) proctab[i].state = P_RUN;
}
int k_read(struct proc *p, int fd, int uva, int n) {
    struct file *f; char tmp[64]; int got = 0, m, i;
    if (fd < 0 || fd >= NFD || !p->fd[fd]) return -E_BADF;
    f = p->fd[fd];
    if (n < 0) return -E_INVAL;
    while (got < n) {
        m = n - got; if (m > 64) m = 64;
        if (f->kind == F_INODE) { m = f->ino->size - f->off < m ? f->ino->size - f->off : m; if (m > 0) memcpy(tmp, f->ino->data + f->off, m); }
        else if (f->kind == F_BUF) { m = f->len - f->off < m ? f->len - f->off : m; if (m > 0) memcpy(tmp, f->buf + f->off, m); }
        else if (f->kind == F_ZERO) memset(tmp, 0, m);
        else if (f->kind == F_DEV) m = drv_read(f->len, f->off, tmp, m);
        else if (f->kind == F_PIPER) {
            struct pipe *q = f->pipe;
            if (q->n == 0) {
                if (got > 0 || !q->writers) break;
                return k_block(p, (int)q);
            }
            if (m > q->n) m = q->n;
            for (i = 0; i < m; i++) { tmp[i] = q->buf[q->r]; q->r = (q->r + 1) % PIPESZ; }
            q->n -= m; k_wake((int)q);
        } else if (f->kind == F_NULL || f->kind == F_CONS) m = 0;
        else return -E_BADF;
        if (m <= 0) break;
        if (copyout(p->root, uva + got, tmp, m)) return got ? got : -E_FAULT;
        if (f->kind == F_INODE || f->kind == F_BUF || f->kind == F_DEV) f->off += m;
        got += m;
        if (f->kind == F_PIPER) break;
    }
    return got;
}
int k_write(struct proc *p, int fd, int uva, int n) {
    struct file *f; char tmp[64]; int done = 0, m, i;
    if (fd < 0 || fd >= NFD || !p->fd[fd]) return -E_BADF;
    f = p->fd[fd];
    if (n < 0) return -E_INVAL;
    while (done < n) {
        m = n - done; if (m > 64) m = 64;
        if (copyin(p->root, tmp, uva + done, m)) return done ? done : -E_FAULT;
        if (f->kind == F_CONS) { for (i = 0; i < m; i++) kputc(tmp[i]); }
        else if (f->kind == F_NULL || f->kind == F_ZERO) { }
        else if (f->kind == F_DEV) { drv_write(f->len, f->append, tmp, m); f->append += m; }   /* devices keep separate read (off) and write (append) offsets */
        else if (f->kind == F_INODE && f->wr && !f->ino->ro) {
            if (f->append) f->off = f->ino->size;
            if (f->off + m > PG) { if (f->off >= PG) return done ? done : -E_NOSPC; m = PG - f->off; }
            memcpy(f->ino->data + f->off, tmp, m); f->off += m;
            if (f->off > f->ino->size) f->ino->size = f->off;
        } else if (f->kind == F_PIPEW) {
            struct pipe *q = f->pipe;
            if (!q->readers) return -E_PIPE;
            if (q->n == PIPESZ) { if (done) return done; return k_block(p, (int)q); }
            if (m > PIPESZ - q->n) m = PIPESZ - q->n;
            for (i = 0; i < m; i++) { q->buf[q->w] = tmp[i]; q->w = (q->w + 1) % PIPESZ; }
            q->n += m; k_wake((int)q);
        } else return -E_BADF;
        done += m;
    }
    return done;
}
int k_lseek(struct proc *p, int fd, int off, int whence) {
    struct file *f; int base, np;
    if (fd < 0 || fd >= NFD || !p->fd[fd]) return -E_BADF;
    f = p->fd[fd];
    if (f->kind != F_INODE && f->kind != F_BUF) return -E_SPIPE;
    base = whence == 0 ? 0 : whence == 1 ? f->off : f->kind == F_INODE ? f->ino->size : f->len;
    np = base + off;
    if (np < 0) return -E_INVAL;
    f->off = np; return np;
}
int k_pipe(struct proc *p, int uva) {
    struct pipe *q = 0; struct file *r, *w; int fds[2], i;
    for (i = 0; i < NPIPE; i++) if (!pipes[i].used) { q = &pipes[i]; break; }
    if (!q) return -E_NFILE;
    r = file_alloc(F_PIPER); w = file_alloc(F_PIPEW);
    if (!r || !w) { if (r) { r->refs = 0; r->kind = 0; } if (w) { w->refs = 0; w->kind = 0; } return -E_NFILE; }
    memset(q, 0, sizeof(struct pipe)); q->used = 1; q->readers = 1; q->writers = 1;
    r->pipe = q; w->pipe = q;
    fds[0] = fd_install(p, r); fds[1] = fd_install(p, w);
    if (fds[0] < 0 || fds[1] < 0) { if (fds[0] >= 0) k_close(p, fds[0]); if (fds[1] >= 0) k_close(p, fds[1]); return -E_MFILE; }
    if (!uva) { p->frame[2] = fds[1]; return fds[0]; }         /* BSD style: both descriptors come back in registers */
    if (copyout(p->root, uva, (char *)fds, 8)) return -E_FAULT;
    return 0;
}
int k_getdents(struct proc *p, int fd, int uva, int n) {
    struct file *f; int i, l, got = 0, seen = 0; char ent[32];
    if (fd < 0 || fd >= NFD || !p->fd[fd] || p->fd[fd]->kind != F_DIR) return -E_BADF;
    f = p->fd[fd]; l = strlen(f->path); if (l == 1) l = 0;
    for (i = 0; i < ninodes && got + 32 <= n; i++) {
        char *nm = inodes[i].name; int j;
        if (!inodes[i].kind || strncmp(nm, f->path, l) || nm[l] != '/') continue;
        for (j = l + 1; nm[j] && nm[j] != '/'; j++) ;
        if (nm[j]) continue;                           /* deeper level: not listed (flat table keeps one level per prefix) */
        if (seen++ < f->off) continue;
        memset(ent, 0, 32); *(int *)ent = i + 1; strcpy(ent + 4, nm + l + 1);
        if (copyout(p->root, uva + got, ent, 32)) return -E_FAULT;
        got += 32; f->off++;
    }
    return got;
}
int k_unlink(struct proc *p, char *path) {
    struct inode *n = ino_find(path);
    if (!n) return -E_NOENT;
    if (n->ro) return -E_ACCES;
    page_free(n->data); n->kind = 0; return 0;
}

/* ------------------------------------------------------------ processes */
struct proc *proc_find(int pid) {
    int i;
    for (i = 0; i < NPROC; i++) if (proctab[i].state != P_FREE && proctab[i].pid == pid) return &proctab[i];
    return 0;
}
static struct proc *proc_alloc(void) {
    int i;
    for (i = 0; i < NPROC; i++) if (proctab[i].state == P_FREE) {
        memset(&proctab[i], 0, sizeof(struct proc));
        proctab[i].idx = i; proctab[i].pid = nextpid++; proctab[i].state = P_RUN; return &proctab[i];
    }
    return 0;
}
static int load_bytes(int *root, int va, char *src, int n) {
    while (n > 0) {
        int pa = vm_phys(root, va, 0), m = PG - (va & 0xFFF);
        if (!pa) return -1;
        if (m > n) m = n;
        memcpy((void *)pa, src, m); va += m; src += m; n -= m;
    }
    return 0;
}
int k_fork(struct proc *p) {
    struct proc *c = proc_alloc();
    int i;
    if (!c) return -E_AGAIN;
    c->root = vm_fork(p->root);
    if (!c->root) { c->state = P_FREE; return -E_NOMEM; }
    memcpy(c->frame, p->frame, sizeof(p->frame));
    c->frame[1] = 0;
    c->ppid = p->pid; c->brk = p->brk; c->prio = p->prio;
    strcpy(c->name, p->name);
    for (i = 0; i < NFD; i++) if (p->fd[i]) { c->fd[i] = p->fd[i]; p->fd[i]->refs++; }
    return c->pid;
}
static int build_image(int *root, struct inode *n, int argc, int *spout) {
    int i, sp, ntext, nd, ptrs[NARG + 1];
    ntext = (n->ntext + PG - 1) & ~(PG - 1);
    for (i = 0; i < ntext; i += PG) if (vm_map(root, UTEXT + i, PTE_R | PTE_X)) return -1;
    nd = n->ndata + n->nbss;
    for (i = 0; i < nd; i += PG) if (vm_map(root, UDATA + i, PTE_R | PTE_W)) return -1;
    if (vm_map(root, USTACK - PG, PTE_R | PTE_W)) return -1;
    if (load_bytes(root, UTEXT, n->data, n->ntext)) return -1;
    if (n->ndata && load_bytes(root, UDATA, n->data + n->ntext, n->ndata)) return -1;
    sp = USTACK;                                          /* strings at the top, then argv[], then argc; sp points at argc */
    for (i = argc - 1; i >= 0; i--) { sp -= strlen(argbuf[i]) + 1; ptrs[i] = sp; if (load_bytes(root, sp, argbuf[i], strlen(argbuf[i]) + 1)) return -1; }
    ptrs[argc] = 0;
    sp &= ~7; sp -= 4 * (argc + 1);
    if (!(sp & 4)) sp -= 4;                               /* argv at 4 mod 8, so argc (just below) is 8-aligned and sp = argv - 4 */
    if (load_bytes(root, sp, (char *)ptrs, 4 * (argc + 1))) return -1;
    sp -= 4;
    if (load_bytes(root, sp, (char *)&argc, 4)) return -1;
    *spout = sp;
    return 0;
}
int k_exec(struct proc *p, char *path, int uargv) {
    struct inode *n = ino_find(path);
    int *root, argc = 0, i, sp;
    if (!n || n->kind != K_EXEC) return -E_NOENT;
    if (uargv) while (argc < NARG) {                      /* copy the argument strings out of the old address space */
        int s;
        if (copyin(p->root, (char *)&s, uargv + 4 * argc, 4)) return -E_FAULT;
        if (!s) break;
        if (copyinstr(p->root, argbuf[argc], s, ARGLEN) < 0) return -E_FAULT;
        argc++;
    }
    if (!argc) { strcpy(argbuf[0], path); argc = 1; }
    root = vm_new();
    if (!root) return -E_NOMEM;
    if (build_image(root, n, argc, &sp)) { vm_free(root); return -E_NOMEM; }
    vm_free(p->root);
    p->root = root;
    memset(p->frame, 0, sizeof(p->frame));
    p->frame[31] = sp; p->frame[32] = UTEXT + n->entry;
    p->brk = UHEAP;
    for (i = 0; i < 15 && n->name[i]; i++) p->name[i] = n->name[i];
    p->name[i] = 0;
    return RET_NONE;
}
int k_brk(struct proc *p, int addr) {
    int a;
    if (addr == 0) return p->brk;
    if (addr < UHEAP || addr > UHEAP + 0x100000) return p->brk;
    for (a = (p->brk + PG - 1) & ~(PG - 1); a < addr; a += PG) if (vm_map(p->root, a, PTE_R | PTE_W)) return p->brk;
    p->brk = addr; return addr;
}
void k_exit(struct proc *p, int status) {
    int i;
    for (i = 0; i < NFD; i++) if (p->fd[i]) { file_close(p->fd[i]); p->fd[i] = 0; }
    vm_free(p->root); p->root = 0;
    for (i = 0; i < NPROC; i++) if (proctab[i].state != P_FREE && proctab[i].ppid == p->pid) proctab[i].ppid = 1;   /* orphans go to init */
    p->status = status; p->state = P_ZOMBIE;
    k_wake((int)proc_find(p->ppid));
}
int k_wait(struct proc *p, int pid, int ustatus) {
    int i, kids = 0;
    for (i = 0; i < NPROC; i++) {
        struct proc *c = &proctab[i];
        if (c->state == P_FREE || c->ppid != p->pid) continue;
        if (pid > 0 && c->pid != pid) continue;
        kids++;
        if (c->state == P_ZOMBIE) {
            int r = c->pid, st = c->status;
            if (ustatus && copyout(p->root, ustatus, (char *)&st, 4)) return -E_FAULT;
            c->state = P_FREE; return r;
        }
    }
    if (!kids) return -E_CHILD;
    return k_block(p, (int)p);
}
int k_kill(int pid, int sig) {
    struct proc *t = proc_find(pid);
    if (!t || t->state == P_ZOMBIE) return -E_SRCH;
    if (sig == 0) return 0;
    t->killed = sig;
    if (t->state == P_BLOCK) t->state = P_RUN;
    return 0;
}

/* ------------------------------------------------------------ traps and scheduling */
static void dispatch(struct proc *p) {
    if (p != cur) nswitch++;
    cur = p; hal_frame = p->frame; hal_set_ptbase((int)p->root);
    p->dispatched = hal_time();
    hal_set_timer(hal_time() + SLICE);
}
static void schedule(void) {
    int i, any = 0;
    for (;;) {
        i = os_pick(cur ? cur->idx : 0);
        if (i >= 0) {
            if (proctab[i].killed) { k_exit(&proctab[i], proctab[i].killed); proctab[i].killed = 0; continue; }
            dispatch(&proctab[i]); return;
        }
        for (i = 0; i < NPROC; i++) if (proctab[i].state == P_BLOCK) any = 1;
        if (any) kputs("kernel: deadlock, all processes blocked\n");
        kputs("kernel: no runnable processes, halting\n");
        hal_halt();
    }
}
void trap_c(void) {
    int c = hal_cause();
    struct proc *p = cur;
    int now = hal_time();
    p->cpu += now - p->dispatched;
    if (c < 0) { nticks++; p->ticks++; os_tick(p); }
    else if (c == 1) {
        int r;
        nsyscalls++;
        r = os_syscall(p);
        if (r != RET_NONE) os_setret(p, r);
    } else if (c >= 3 && c <= 5) {
        int va = hal_tval();
        if (c != 3 && va >= USTACKMIN && va < USTACK && !vm_map(p->root, va & ~0xFFF, PTE_R | PTE_W)) { }
        else {
            kputs("kernel: pid "); kputn(p->pid); kputs(" ("); kputs(p->name); kputs(") segmentation fault at "); kputn(va); kputc('\n');
            k_exit(p, os_sigstatus(11));
        }
    } else {
        kputs("kernel: pid "); kputn(p->pid); kputs(" ("); kputs(p->name); kputs(") illegal instruction\n");
        k_exit(p, os_sigstatus(4));
    }
    if (c >= 0 && p->state == P_RUN && !p->yield && !p->killed) { p->dispatched = hal_time(); return; }   /* same process carries on */
    p->yield = 0;
    schedule();
}
void kmain(void) {
    struct proc *p;
    rootfs_init();
    drv_init();
    os_boot();
    p = proc_alloc();
    p->root = vm_new();
    cur = p; p->prio = 0;
    if (k_exec(p, "/sbin/init", 0) != RET_NONE) { kputs("kernel: cannot start /sbin/init\n"); hal_halt(); }
    k_open(p, "/dev/console", 2); k_dup(p, 0); k_dup(p, 0);   /* init starts with the console as descriptors 0, 1, 2 */
    p->state = P_RUN;
    cur = 0;
    schedule();
    hal_resume();
}
