/* Tiny shell: runs a script. One command or pipeline per line; | > >> < ; builtin exit; # comments. */
#include "ucommon.h"
#define MAXSTAGE 4
#define MAXARG 9
static char text[1024];
static char path[32];
static int g_rfd, g_wfd, g_app;
static void run_stage(char **argv, char *in, char *out) {
    int fd, rfd = g_rfd, wfd = g_wfd, append = g_app;
    if (rfd >= 0) { dup2(rfd, 0); }
    if (wfd >= 0) { dup2(wfd, 1); }
    if (rfd >= 0) close(rfd);
    if (wfd >= 0) close(wfd);
    if (in) { fd = open(in, O_RDONLY); if (fd < 0) { fputs(2, "sh: cannot open "); fputs(2, in); fputs(2, "\n"); exit(1); } dup2(fd, 0); close(fd); }
    if (out) { fd = open(out, O_WRONLY | O_CREAT | (append ? O_APPEND : O_TRUNC)); if (fd < 0) { fputs(2, "sh: cannot create "); fputs(2, out); fputs(2, "\n"); exit(1); } dup2(fd, 1); close(fd); }
    if (argv[0][0] == '/') strcpy(path, argv[0]); else { strcpy(path, "/bin/"); strcpy(path + 5, argv[0]); }
    execve(path, argv);
    fputs(2, "sh: "); fputs(2, argv[0]); fputs(2, ": not found\n"); exit(127);
}
static void run_line(char *line) {
    char *tok[24]; int nt = 0, i;
    char *av[MAXSTAGE][MAXARG + 1]; char *in[MAXSTAGE], *out[MAXSTAGE]; int app[MAXSTAGE], nst = 0, pids[MAXSTAGE], st;
    int prev = -1, fds[2];
    char *p = line;
    while (*p) {
        while (*p == ' ') *p++ = 0;
        if (!*p) break;
        if (nt < 23) tok[nt++] = p;
        while (*p && *p != ' ') p++;
    }
    if (!nt) return;
    if (!strcmp(tok[0], "exit")) exit(nt > 1 ? atoi(tok[1]) : 0);
    in[0] = out[0] = 0; app[0] = 0; nst = 1; av[0][0] = 0; int na = 0;
    for (i = 0; i < nt; i++) {
        if (!strcmp(tok[i], "|")) { av[nst - 1][na] = 0; if (nst == MAXSTAGE) return; in[nst] = out[nst] = 0; app[nst] = 0; nst++; na = 0; }
        else if (!strcmp(tok[i], ">") && i + 1 < nt) out[nst - 1] = tok[++i];
        else if (!strcmp(tok[i], ">>") && i + 1 < nt) { out[nst - 1] = tok[++i]; app[nst - 1] = 1; }
        else if (!strcmp(tok[i], "<") && i + 1 < nt) in[nst - 1] = tok[++i];
        else if (na < MAXARG) av[nst - 1][na++] = tok[i];
    }
    av[nst - 1][na] = 0;
    for (i = 0; i < nst; i++) {
        int wfd = -1;
        if (!av[i][0]) { fputs(2, "sh: empty command\n"); return; }
        if (i < nst - 1) { if (pipe(fds) < 0) { fputs(2, "sh: pipe failed\n"); return; } wfd = fds[1]; }
        pids[i] = fork();
        if (pids[i] == 0) {
            if (i < nst - 1) close(fds[0]);
            g_rfd = prev; g_wfd = wfd; g_app = app[i];
            run_stage(av[i], in[i], out[i]);
        }
        if (prev >= 0) close(prev);
        if (wfd >= 0) close(wfd);
        prev = i < nst - 1 ? fds[0] : -1;
    }
    for (i = 0; i < nst; i++) {
        if (pids[i] < 0) { fputs(2, "sh: fork failed\n"); continue; }
        waitpid(pids[i], &st);
        if (i == nst - 1) {
            if (st & 127) { puts("sh: "); puts(av[i][0]); puts(" killed by signal "); putn(st & 127); puts("\n"); }
            else if ((st >> 8) & 255) { puts("sh: "); puts(av[i][0]); puts(" exit status "); putn((st >> 8) & 255); puts("\n"); }
        }
    }
}
int main(int argc, char **argv) {
    int n, i, s = 0;
    if (argc < 2) { fputs(2, "usage: sh script\n"); return 2; }
    n = readfile(argv[1], text, 1024);
    if (n < 0) { fputs(2, "sh: cannot read script\n"); return 1; }
    for (i = 0; i <= n; i++) {
        if (text[i] == '\n' || text[i] == 0) {
            text[i] = 0;
            if (text[s] != '#') run_line(text + s);
            s = i + 1;
        }
    }
    return 0;
}
