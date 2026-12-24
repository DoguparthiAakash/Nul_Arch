#!/bin/sh
# Add a login prompt on the screen (tty1, for v86 and VGA) next to the serial one set by the defconfig.
set -e
# the kernel does not auto-mount devtmpfs for an initramfs root; do it before any getty starts
grep -q 'devtmpfs /dev' "$TARGET_DIR/etc/inittab" || \
  sed -i '1i ::sysinit:/bin/mount -t devtmpfs devtmpfs /dev' "$TARGET_DIR/etc/inittab"
grep -q '^tty1::' "$TARGET_DIR/etc/inittab" || \
  sed -i '/^# now run any rc scripts/i tty1::respawn:/sbin/getty -L tty1 0 vt100 # NUL screen login' "$TARGET_DIR/etc/inittab"
grep -n 'getty' "$TARGET_DIR/etc/inittab"
