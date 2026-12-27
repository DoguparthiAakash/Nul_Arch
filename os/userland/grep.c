#include "ucommon.h"
int main(int argc, char **argv) {
    char b[64], line[128]; int n, i, l = 0, found = 0;
    if (argc < 2) return 2;
    while ((n = read(0, b, 64)) > 0) for (i = 0; i < n; i++) {
        if (l < 126) line[l++] = b[i];
        if (b[i] == '\n') { line[l] = 0; if (strstr(line, argv[1])) { puts(line); found = 1; } l = 0; }
    }
    return found ? 0 : 1;
}
