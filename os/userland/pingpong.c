#include "ucommon.h"
int main(void) {
    int a[2], b[2], i, pid; char c;
    pipe(a); pipe(b);
    pid = fork();
    if (pid == 0) {
        close(a[1]); close(b[0]);
        while (read(a[0], &c, 1) == 1) { c++; write(b[1], &c, 1); }
        exit(0);
    }
    close(a[0]); close(b[1]);
    c = 'a';
    for (i = 0; i < 10; i++) { write(a[1], &c, 1); read(b[0], &c, 1); }
    close(a[1]);
    waitpid(pid, &i);
    puts("pingpong: 10 round trips through two pipes, letter is now "); write(1, &c, 1); puts("\n");
    return 0;
}
