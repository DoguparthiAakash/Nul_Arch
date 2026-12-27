#include "ucommon.h"
int main(int argc, char **argv) {
    char b[64]; int i, fd, n;
    for (i = argc > 1 ? 1 : 0; i < (argc > 1 ? argc : 1); i++) {
        fd = argc > 1 ? open(argv[i], O_RDONLY) : 0;
        if (fd < 0) { fputs(2, "cat: cannot open "); fputs(2, argv[i]); fputs(2, "\n"); return 1; }
        while ((n = read(fd, b, 64)) > 0) write(1, b, n);
        if (argc > 1) close(fd);
    }
    return 0;
}
