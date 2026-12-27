#include "ucommon.h"
int main(void) {
    char b[64]; int n, i, lines = 0, words = 0, bytes = 0, in = 0;
    while ((n = read(0, b, 64)) > 0) for (i = 0; i < n; i++) {
        bytes++; if (b[i] == '\n') lines++;
        if (b[i] == ' ' || b[i] == '\n') in = 0; else if (!in) { in = 1; words++; }
    }
    putn(lines); puts(" "); putn(words); puts(" "); putn(bytes); puts("\n");
    return 0;
}
