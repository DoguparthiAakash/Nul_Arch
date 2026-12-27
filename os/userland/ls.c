#include "ucommon.h"
int main(int argc, char **argv) {
    char ent[32]; int fd, n;
    fd = open(argc > 1 ? argv[1] : "/", O_RDONLY);
    if (fd < 0) { fputs(2, "ls: cannot open\n"); return 1; }
    while ((n = getdents(fd, ent, 32)) == 32) { puts(ent + 4); puts("\n"); }
    return 0;
}
