#!/bin/sh
# add a serial login as well as the screen one, so the CI boot test and v86's serial port can see it
grep -q ttyS0 "$TARGET_DIR/etc/inittab" || echo 'ttyS0::respawn:/sbin/getty -L ttyS0 115200 vt100' >> "$TARGET_DIR/etc/inittab"
