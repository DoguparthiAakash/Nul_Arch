#include "ucommon.h"
int main(int argc, char **argv) {
    char *sh[3]; char name[32]; int pid, st, w;
    osname(name);
    puts("init: "); puts(name); puts(" userland up, free pages "); putn(freepages()); puts("\n");
    pid = fork();
    if (pid == 0) {
        sh[0] = "sh"; sh[1] = "/etc/rc"; sh[2] = 0;
        execve("/bin/sh", sh);
        puts("init: cannot run /bin/sh\n"); exit(127);
    }
    while ((w = waitpid(-1, &st)) > 0)
        if (w == pid) { puts("init: shell exited with status "); putn((st >> 8) & 255); puts("\n"); }
    puts("init: no more processes, free pages "); putn(freepages()); puts("\n");
    return 0;
}
