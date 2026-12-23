/* nush: the NUL shell and package manager (nupkg). Runs on the NUL core, written in C and built with NULCC.
   v0.1 limits: one program at a time, no pipes, no files, packages are linked at fixed addresses (no relocation yet). */
int installed[8];
char line[128];
int argv[10];

int repo() { return 0x8003B000; }
int repo_count() { return *(int*)(repo() + 4); }
int ent(int i) { return repo() + 8 + 96 * i; }                 /* entry: name[16] version[8] depends[16] size offset load desc[44] */
char *e_name(int i) { return (char*)ent(i); }
char *e_ver(int i) { return (char*)(ent(i) + 16); }
char *e_dep(int i) { return (char*)(ent(i) + 24); }
int e_size(int i) { return *(int*)(ent(i) + 40); }
int e_off(int i) { return *(int*)(ent(i) + 44); }
int e_load(int i) { return *(int*)(ent(i) + 48); }
char *e_desc(int i) { return (char*)(ent(i) + 52); }

int find(char *name) { int i; for (i = 0; i < repo_count(); i++) if (streq(e_name(i), name)) return i; return -1; }

void readline() {
    int n = 0;
    for (;;) {
        int c = getc();
        if (c < 0) { idle(); continue; }
        if (c == 13 || c == 10) { putc(10); line[n] = 0; return; }
        if (c == 8 || c == 127) { if (n > 0) { n--; putc(8); putc(32); putc(8); } continue; }
        if (n < 126 && c >= 32) { line[n] = c; n++; putc(c); }
    }
}

int split() {                                  /* fills argv with pointers into line; returns the count */
    int n = 0, i = 0;
    while (line[i]) {
        while (line[i] == 32) { line[i] = 0; i++; }
        if (line[i] == 0) break;
        if (n < 9) { argv[n] = (int)(line + i); n++; }
        while (line[i] && line[i] != 32) i++;
    }
    argv[n] = 0; return n;
}

void nupkg_list() {
    int i;
    puts("Packages on the install medium:\n");
    for (i = 0; i < repo_count(); i++) {
        puts(installed[i] ? "  [installed] " : "  [         ] "); puts(e_name(i)); puts(" "); puts(e_ver(i));
        puts("  "); puts(e_desc(i)); putc(10);
    }
}

void nupkg_install(char *name) {
    int i = find(name), d, k, size, off, load;
    if (i < 0) { puts("nupkg: unknown package '"); puts(name); puts("'\n"); return; }
    if (installed[i]) { puts(name); puts(" is already installed\n"); return; }
    if (e_dep(i)[0]) {
        d = find(e_dep(i));
        if (d < 0 || !installed[d]) { puts("nupkg: "); puts(name); puts(" depends on "); puts(e_dep(i)); puts(", which is not installed\n"); return; }
    }
    size = e_size(i); off = e_off(i); load = e_load(i);
    for (k = 0; k < size; k += 4) *(int*)(load + k) = *(int*)(repo() + off + k);
    installed[i] = 1;
    puts("Setting up "); puts(name); puts(" ("); puts(e_ver(i)); puts("), "); putint(size); puts(" bytes at 0x");
    { int sh; for (sh = 28; sh >= 0; sh -= 4) { int dg = (load >> sh) & 15; putc(dg < 10 ? '0' + dg : 'a' + dg - 10); } }
    putc(10);
}

void nupkg_remove(char *name) {
    int i = find(name), j;
    if (i < 0 || !installed[i]) { puts("nupkg: "); puts(name); puts(" is not installed\n"); return; }
    for (j = 0; j < repo_count(); j++)
        if (installed[j] && streq(e_dep(j), name)) { puts("nupkg: cannot remove "); puts(name); puts(", "); puts(e_name(j)); puts(" depends on it\n"); return; }
    installed[i] = 0; puts("Removed "); puts(name); putc(10);
}

void nupkg_show(char *name) {
    int i = find(name);
    if (i < 0) { puts("nupkg: unknown package\n"); return; }
    puts("Package: "); puts(name); puts("\nVersion: "); puts(e_ver(i)); puts("\nDepends: "); puts(e_dep(i)[0] ? e_dep(i) : "(none)");
    puts("\nSize: "); putint(e_size(i)); puts(" bytes\nStatus: "); puts(installed[i] ? "installed" : "not installed"); puts("\nDescription: "); puts(e_desc(i)); putc(10);
}

void help() {
    puts("nush commands:\n");
    puts("  help                 this list\n");
    puts("  echo TEXT            print text\n");
    puts("  uname                system name\n");
    puts("  uptime               instructions retired since boot\n");
    puts("  ls                   installed programs\n");
    puts("  nupkg list           packages on the install medium\n");
    puts("  nupkg install NAME   install a package\n");
    puts("  nupkg remove NAME    remove a package\n");
    puts("  nupkg show NAME      package details\n");
    puts("  halt                 stop the machine\n");
    puts("Type the name of an installed program to run it.\n");
}

int main() {
    int argc, i, ran;
    puts("NUL-OS 0.1 on NUL-ISA. Type 'help'. Type 'nupkg list' to see packages.\n");
    for (;;) {
        puts("nul# ");
        readline();
        argc = split();
        if (argc == 0) continue;
        if (streq((char*)argv[0], "help")) help();
        else if (streq((char*)argv[0], "echo")) { for (i = 1; i < argc; i++) { if (i > 1) putc(32); puts((char*)argv[i]); } putc(10); }
        else if (streq((char*)argv[0], "uname")) puts("NUL-OS 0.1 nul-isa 32-bit single-cycle core (simulated)\n");
        else if (streq((char*)argv[0], "uptime")) { puts("instructions retired: "); putuint(__csrr(5)); putc(10); }
        else if (streq((char*)argv[0], "ls")) { for (i = 0; i < repo_count(); i++) if (installed[i]) { puts(e_name(i)); putc(32); } putc(10); }
        else if (streq((char*)argv[0], "halt")) { puts("halted\n"); __halt(); }
        else if (streq((char*)argv[0], "nupkg")) {
            if (argc >= 2 && streq((char*)argv[1], "list")) nupkg_list();
            else if (argc >= 3 && streq((char*)argv[1], "install")) nupkg_install((char*)argv[2]);
            else if (argc >= 3 && streq((char*)argv[1], "remove")) nupkg_remove((char*)argv[2]);
            else if (argc >= 3 && streq((char*)argv[1], "show")) nupkg_show((char*)argv[2]);
            else puts("usage: nupkg list | install NAME | remove NAME | show NAME\n");
        } else {
            ran = 0;
            for (i = 0; i < repo_count(); i++)
                if (installed[i] && streq(e_name(i), (char*)argv[0])) { __call(e_load(i), argc, (int)argv); ran = 1; break; }
            if (!ran) { puts((char*)argv[0]); puts(": command not found\n"); }
        }
    }
    return 0;
}
