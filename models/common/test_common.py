"""Tests for shared NUL-X model primitives.

Evidence label: Modeled (Phase 2a, pre-approval, DR-23).
"""

import unittest

from models.common.nulcommon import (
    MemFault,
    Memory,
    PERM_R,
    PERM_W,
    PERM_X,
    Window,
    WindowFault,
    crc32_ieee,
    is_power_of_two,
    require_window,
    serial_newer,
    window_check,
)


class WindowTests(unittest.TestCase):
    def test_exact_boundaries(self):
        w = Window(0x1000, 0x3000, PERM_R | PERM_W)
        self.assertTrue(w.contains(0x1000, 0x2000))
        self.assertFalse(w.contains(0x1000, 0x2001))
        self.assertTrue(w.contains(0x2FFF, 1))
        self.assertFalse(w.contains(0x3000, 1))

    def test_overflow_is_rejected(self):
        w = Window(0xFFFF_F000, 0x1_0000_0000, PERM_R)
        self.assertTrue(w.contains(0xFFFF_FFFF, 1))
        self.assertFalse(w.contains(0xFFFF_FFFF, 2))
        self.assertFalse(w.contains(0xFFFF_FFFF, 0x1000))

    def test_zero_length(self):
        w = Window(0x1000, 0x3000, PERM_R)
        self.assertTrue(w.contains(0x1000, 0))
        self.assertTrue(w.contains(0x3000, 0))
        self.assertFalse(w.contains(0x3001, 0))
        self.assertFalse(w.contains(0x0FFF, 0))

    def test_permission_mismatch(self):
        w = Window(0x1000, 0x3000, PERM_R)
        self.assertTrue(w.contains(0x1000, 1, PERM_R))
        self.assertFalse(w.contains(0x1000, 1, PERM_W))
        self.assertFalse(w.contains(0x1000, 1, PERM_X))

    def test_disabled_window(self):
        w = Window(0x1000, 0x3000, PERM_R, enabled=False)
        self.assertFalse(w.contains(0x1000, 1, PERM_R))
        self.assertFalse(window_check([w], 0x1000, 1, PERM_R))

    def test_unaligned_base_or_limit_rejected(self):
        with self.assertRaises(ValueError):
            Window(0x1001, 0x3000)
        with self.assertRaises(ValueError):
            Window(0x1000, 0x3001)

    def test_limit_must_exceed_base(self):
        with self.assertRaises(ValueError):
            Window(0x1000, 0x1000)
        with self.assertRaises(ValueError):
            Window(0x2000, 0x1000)

    def test_high_words_rejected_for_nxd1(self):
        with self.assertRaises(ValueError):
            Window.from_regs(0x1000, 1, 0x3000, 0, PERM_R, 1)

    def test_reg_round_trip(self):
        w = Window(0x2000, 0x4000, PERM_R | PERM_X, True, 2)
        regs = w.to_regs()
        w2 = Window.from_regs(*regs, index=2)
        self.assertEqual(w, w2)

    def test_window_check_requires_one_window(self):
        a = Window(0x1000, 0x2000, PERM_R)
        b = Window(0x2000, 0x3000, PERM_R)
        self.assertTrue(window_check([a, b], 0x1FFF, 1, PERM_R))
        self.assertFalse(window_check([a, b], 0x1FFF, 2, PERM_R))
        self.assertTrue(window_check([a, b], 0x2000, 1, PERM_R))

    def test_require_window_raises(self):
        w = Window(0x1000, 0x2000, PERM_R)
        with self.assertRaises(WindowFault):
            require_window([w], 0x2000, 1, PERM_R)


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.mem = Memory()

    def test_boot_rom_read_only(self):
        self.mem.write(0x0001_0000, 4, b"\x01\x02\x03\x04")  # private SRAM
        self.assertEqual(self.mem.read(0x0001_0000, 4), b"\x01\x02\x03\x04")
        with self.assertRaises(MemFault):
            self.mem.write(0x0, 1, b"\x00")

    def test_region_last_byte(self):
        self.mem.write(0x0002_FFFF, 1, b"\xAA")
        self.assertEqual(self.mem.read(0x0002_FFFF, 1), b"\xAA")

    def test_reserved_scratch_gap_faults(self):
        with self.assertRaises(MemFault):
            self.mem.read(0x0003_8000, 1)
        with self.assertRaises(MemFault):
            self.mem.write(0x0003_FFFF, 1, b"\x00")

    def test_unmapped_faults(self):
        with self.assertRaises(MemFault):
            self.mem.read(0x5000_0000, 1)

    def test_cross_region_faults(self):
        # Shared SRAM ends at 0x0002_FFFF; the scratchpad starts at 0x0003_0000.
        with self.assertRaises(MemFault):
            self.mem.read(0x0002_FFFF, 2)

    def test_zero_length_access(self):
        self.assertEqual(self.mem.read(0x0002_0000, 0), b"")
        with self.assertRaises(MemFault):
            self.mem.read(0x0003_8000, 0)

    def test_little_endian_helpers(self):
        self.mem.write_u32(0x0002_0000, 0x1234_5678)
        self.assertEqual(self.mem.read(0x0002_0000, 4), b"\x78\x56\x34\x12")
        self.assertEqual(self.mem.read_u32(0x0002_0000), 0x1234_5678)
        self.mem.write_u64(0x0002_0008, 0x0102_0304_0506_0708)
        self.assertEqual(self.mem.read_u64(0x0002_0008), 0x0102_0304_0506_0708)

    def test_access_log(self):
        self.mem.read(0x0002_0000, 4, agent="ctx0")
        self.mem.write(0x0002_0004, 4, b"\x00\x00\x00\x00", agent="ctx0")
        self.assertEqual(self.mem.access_log[0], ("read", 0x0002_0000, 4, "ctx0"))
        self.assertEqual(self.mem.access_log[1], ("write", 0x0002_0004, 4, "ctx0"))

    def test_access_observer_sees_reads_and_writes(self):
        seen = []
        self.mem.access_observer = (
            lambda op, addr, n, agent: seen.append((op, addr, n, agent))
        )
        self.mem.write(0x0002_0000, 4, b"\x01\x02\x03\x04", agent="dma")
        self.assertEqual(self.mem.read(0x0002_0000, 2, agent="dma"), b"\x01\x02")
        self.assertEqual(
            seen,
            [
                ("write", 0x0002_0000, 4, "dma"),
                ("read", 0x0002_0000, 2, "dma"),
            ],
        )

    def test_access_observer_rejects_before_storage_changes(self):
        self.mem.write(0x0002_0000, 4, b"\xAA\xAA\xAA\xAA")

        def reject(_op, _addr, _n, _agent):
            raise WindowFault(0x0003_0000, 1, PERM_W)

        self.mem.access_observer = reject
        with self.assertRaises(WindowFault):
            self.mem.write(0x0002_0000, 4, b"\xBB\xBB\xBB\xBB")
        self.mem.access_observer = None
        self.assertEqual(self.mem.read(0x0002_0000, 4), b"\xAA\xAA\xAA\xAA")


class HelperTests(unittest.TestCase):
    def test_power_of_two(self):
        self.assertTrue(is_power_of_two(16))
        self.assertFalse(is_power_of_two(0))
        self.assertFalse(is_power_of_two(24))

    def test_serial_newer(self):
        self.assertTrue(serial_newer(0, 0xFFFF_FFFF))
        self.assertTrue(serial_newer(1, 0))
        self.assertFalse(serial_newer(0, 0))
        self.assertFalse(serial_newer(4, 5))
        self.assertTrue(serial_newer(0x8000_0000, 0x7FFF_FFFF))

    def test_crc32(self):
        self.assertEqual(crc32_ieee(b"123456789"), 0xCBF43926)


if __name__ == "__main__":
    unittest.main()
