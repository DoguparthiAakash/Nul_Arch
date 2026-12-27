# NUL-Linux and NUL-BSD: two from-scratch Unix-style kernels for NUL-N1

Status: **Implemented** (kernels, user programs, tests) and **Verified** only on the reference Python simulator. Not run on the RTL, not on the browser simulator, not on hardware.

## What this is and is not

- Two separate OS images, each with its own kernel personality, system call ABI, libc layer and boot script, written from scratch in C (compiled with NULCC) and NUL assembly. They share the hardware layer and a small Unix kernel library that we wrote (`os/hal`, `os/kern`), the way real Unix-family systems share ideas.
- "Linux-flavoured" and "BSD-flavoured" mean: system call numbering and conventions, error conventions, how configuration is exposed, and scheduler policy follow the public designs of those families. **No Linux or BSD source code is used. Linux, BSD, Debian, x86, ARM or RISC-V binaries and software cannot run on them.**
- Real Linux on NUL is still a separate, large project (`NUL_LINUX_PORT.md`: it needs a GCC or LLVM back end with 64-bit integers, unions, bit-fields, and a port of the kernel). These kernels are a step on that road: they exercise the privileged architecture, paging, atomics-free multiprogramming, a C toolchain with separate compilation and a linker.

## Layout

| Directory | Contents |
|---|---|
| `os/hal/` | `hal.nul` boot, trap entry and exit, control-register access; `kvm.c` page allocator, two-level page tables, copy to and from user memory, string functions, console |
| `os/kern/` | processes, fork, exec (initial RAM file system), wait, kill, pipes, files, flat RAM file system, `brk`, page-fault handling, scheduler loop |
| `os/nulinux/` | Linux-flavoured personality, user libc layer, boot script |
| `os/nubsd/` | BSD-flavoured personality, user libc layer, boot script |
| `os/userland/` | shared user program sources: `init`, `sh` (pipelines and redirection), `echo cat ls wc grep rm uname spin hello`, and test programs `segv evil forktest forkmax pingpong heap` |
| `tools/mkos.py` | builds a kernel plus initial RAM file system and boots it on the simulator |

## How they differ

| | NUL-Linux | NUL-BSD |
|---|---|---|
| System call numbers | 32-bit Linux table numbers for the calls present (`write` 4, `execve` 11, `pipe` 42, `getdents` 141) | traditional BSD numbers (`wait4` slot 7, `break` 17, `execve` 59, `getdirentries` 196, `sysctl` 202) |
| Errors | result is `-errno` (Linux values, `EAGAIN` is 11) | result is `-1`, error number in `r2` (BSD values, `EAGAIN` is 35) |
| `open` flags | Linux values (`O_CREAT` 0x40) | BSD values (`O_CREAT` 0x200) |
| `pipe` | fills an array | returns both descriptors in registers |
| System information | `/proc/version`, `cpuinfo`, `meminfo`, `uptime`, `self/status` generated on open; `uname` call | `sysctl` names (`kern.ostype`, `hw.machine`, `vm.pages_free`, ...) |
| Scheduler | round robin, 300-instruction slice | multilevel feedback: priority number rises with recent CPU use and decays |

## Hardware features used

Timer interrupt (slice), `syscall`/`eret`, user and kernel modes, two-level paging with per-process page tables, demand growth of the user stack, page faults for stores to code, jumps to data, and kernel addresses. Kernel code runs with physical addresses (NUL-PRIV level 2). User text is read and execute, data and stack read and write.

## Memory map (simulator, 1 MiB RAM)

Kernel text at 0x80000000, kernel data and initial RAM file system at 0x80010000, kernel stack below 0x80030000, console buffer 0x80038000 (one word per character), page pool 0x80040000 to the end. User virtual: text 0x00400000, data 0x00500000, heap 0x00600000, stack top 0x7FF00000.

## Tests

`python3 tools/test_unixos.py` boots both OSes (about one minute) and checks 24 console lines in order, process behaviour, four deliberate protection faults (each killed, system keeps running), the process-table limit (9 children, then `EAGAIN` with each OS's own value), and that all pages are returned (no leak). Last run: NUL-Linux 10.5 million instructions, NUL-BSD 10.7 million instructions for the whole script; kernel text about 17.5 KB.

## Known limits (simplifications, not hidden)

One CPU. `fork` copies all pages (no copy-on-write). Flat file system with full path names, files up to 4 KiB, no directories you can create, no permissions or users. No signals except kill and fault termination. Console output only; reading the console returns end of file, so the shell runs scripts. 12 processes, 12 descriptors each. No networking, no drivers beyond the console and timer. The RTL has 256 KiB of memory; these kernels need 1 MiB, so they have not been run in the RTL yet.

## Evidence

| Claim | Evidence |
|---|---|
| Both kernels boot and run the script correctly | Verified on the reference simulator (`tools/test_unixos.py`) |
| Memory protection works | Verified: four faulting programs killed, others continue |
| No page leaks over the script | Verified: free page count equal before and after |
| Runs on RTL, browser simulator or silicon | **Not done** |
