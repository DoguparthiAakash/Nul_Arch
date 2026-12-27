#include "ucommon.h"
int main(void) { int *p = (int *)0; puts("segv: about to read address 0\n"); *p = 1; puts("segv: not reached\n"); return 0; }
