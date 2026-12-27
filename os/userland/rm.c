#include "ucommon.h"
int main(int argc, char **argv) { int i, r = 0; for (i = 1; i < argc; i++) if (unlink(argv[i]) < 0) { fputs(2, "rm: cannot remove "); fputs(2, argv[i]); fputs(2, "\n"); r = 1; } return r; }
