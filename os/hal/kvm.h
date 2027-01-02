/* NUL kernel support: physical pages, two-level page tables (NUL-PRIV level 2), user copy, console. Shared by NUL-Linux and NUL-BSD. */
#define PG 4096
#define PTE_V 1
#define PTE_R 2
#define PTE_W 4
#define PTE_X 8
#define POOL 0x80040000
#define NPAGES 192
#define CONS 0x80038000
#define CONSMAX 8192
#define FRAMESZ 136
#define UTEXT 0x00400000
#define UDATA 0x00500000
#define UHEAP 0x00600000
#define USTACK 0x7FF00000
#define USTACKMIN 0x7FE00000

void *memset(void *d, int c, int n);
void *memcpy(void *d, void *s, int n);
int strlen(char *s);
int strcmp(char *a, char *b);
int strncmp(char *a, char *b, int n);
char *strcpy(char *d, char *s);

int hal_cause(void);
int hal_epc(void);
int hal_tval(void);
int hal_time(void);
void hal_set_timer(int t);
void hal_set_ptbase(int pa);
void hal_halt(void);
void hal_resume(void);
extern int *hal_frame;

int *page_alloc(void);
void page_free(void *p);
int pages_free(void);
int *vm_new(void);
int *vm_pte(int *root, int va, int create);
int vm_map(int *root, int va, int flags);
int vm_phys(int *root, int va, int need);
int *vm_fork(int *root);
void vm_free(int *root);
int copyin(int *root, char *dst, int uva, int n);
int copyout(int *root, int uva, char *src, int n);
int copyinstr(int *root, char *dst, int uva, int max);
void kputc(int c);
void kputs(char *s);
void kputn(int v);

/* platform drivers (drv.c) */
extern int nxd1;
void drv_init(void);
int drv_lookup(char *path);
void drv_open(int id);
int drv_read(int id, int off, char *tmp, int m);
int drv_write(int id, int off, char *tmp, int m);
void page_copy(void *dst, void *src);
