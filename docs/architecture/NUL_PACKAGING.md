# Packaging plan: from `nupkg` to a distribution package manager

Status: **Specified** (plan). The only thing built is `nupkg`, the small package manager in NUL-OS. The comparison below is from general knowledge of these projects and should be checked against each project's current documentation before work starts.

## The real blocker is the toolchain, not the package manager

Every distribution package manager installs programs that were **compiled for one CPU architecture**. A new architecture can only join one after four things exist:

1. an **ABI**: calling convention, ELF relocations, data layout (NUL has none written down yet; NULCC has an informal one)
2. an **assembler, linker and compiler** that produce ELF for NUL (a GCC or LLVM back end, with binutils or LLVM's own tools)
3. a **C library** (musl is much smaller to port than glibc) and a dynamic loader
4. a **kernel port** (`arch/nul`; see `NUL_LINUX_PORT.md`)

Until 1 to 3 exist, no package manager can be made to work, and after they exist the choice is mostly about effort.

## Where each ecosystem stands for a new architecture

| System | How a new architecture joins | Effort once a toolchain exists |
|---|---|---|
| Buildroot, Yocto/OpenEmbedded | Cross-compile a whole root file system from source on a normal PC; add a toolchain definition and an architecture entry | Lowest. Best for the first Linux root file system. No native package manager is needed at first. |
| Alpine (apk, musl) | Small distribution built on musl; new architectures have been added by porting musl and bootstrapping with its build tool | Low to medium |
| Gentoo (Portage) | Source based; a new architecture gets a keyword and a profile, and a cross toolchain is built with its tools | Medium. Self-hosting is natural because everything is built from source. |
| Nix / nixpkgs | Source based; a new platform is added to its system definitions and bootstrapped from a first-stage toolchain | Medium |
| Debian (dpkg, apt) | The architecture is added to dpkg's tables, then bootstrapped as an unofficial "port" with Debian's cross-bootstrap tools; later it can be promoted | Highest: needs glibc and tens of thousands of packages to build |

## Recommended order for NUL

1. **Write the NUL ABI** from what NULCC does today: registers, argument passing, stack frame, ELF relocation types. Small, and everything below depends on it.
2. **LLVM back end** (assembler, compiler through clang, linker through lld). One back end gives all three tools. A binutils port is the alternative and is also needed if GCC is chosen.
3. **musl port** and a **no-MMU Linux** build, with a **Buildroot** root file system. First real Linux program on NUL, tested on the simulator.
4. **Alpine or Gentoo** for a native, self-hosting system with a real package manager. **Debian ports** last, because of its size.

## How `nupkg` relates

`nupkg` is a teaching-sized stand-in: its repository entries have the same fields as a Debian control file (`Package`, `Version`, `Depends`, `Description`) and `INDEX.TXT` on the ISO uses that layout. Its limits are deliberate and honest: packages are linked at fixed addresses, there is no relocation, no signatures, one program runs at a time. None of it carries over to a real distribution, which will use ELF files and the distribution's own tools.

## Evidence

| Claim | Label |
|---|---|
| `nupkg` installs, removes and enforces one dependency | Verified, `tools/test_nul_os.py` (both simulators agree) |
| Everything about distributions above | General knowledge, to be checked against current documentation |
| Any distribution package running on NUL | not done |
