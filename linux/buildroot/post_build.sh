#!/bin/sh
# Add a login prompt on the screen (tty1, for v86 and VGA) next to the serial one set by the defconfig.
set -e
grep -q '^tty1::' "$TARGET_DIR/etc/inittab" || \
  sed -i '/^# now run any rc scripts/i tty1::respawn:/sbin/getty -L tty1 0 vt100 # NUL screen login' "$TARGET_DIR/etc/inittab"
grep -n 'getty' "$TARGET_DIR/etc/inittab"
