# Linux images

`buildroot/` builds a real, small Linux live ISO for **32-bit x86** with Buildroot, in GitHub Actions
(`.github/workflows/linux-iso.yml`). It boots in v86 (the `/os` page) and QEMU.

This is **not** Linux on NUL-ISA. It is a known-good reference image, so the loader, the boot path and the
test setup can be checked while the NUL toolchain and kernel port are still being built
(`docs/architecture/NUL_LINUX_PORT.md`, `NUL_PACKAGING.md`).
