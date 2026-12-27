#include "ucommon.h"
int sysctl(char *name, char *buf, int n);
int main(int argc, char **argv) {
    char b[48];
    if (argc < 2) return 2;
    if (sysctl(argv[1], b, 48) < 0) { fputs(2, "sysctl: unknown oid "); fputs(2, argv[1]); fputs(2, "\n"); return 1; }
    puts(argv[1]); puts(": "); puts(b); puts("\n");
    return 0;
}
