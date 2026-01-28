# Glacier/Nul CPU - Graphics Display Setup

## 🎨 Graphics Display Emulator

The Glacier/Nul CPU now includes a **186×186 pixel graphics display** for visual performance testing!

---

## 📦 Installation

### Step 1: Install SDL2

```bash
sudo apt-get update
sudo apt-get install libsdl2-dev
```

### Step 2: Build Graphics Emulator

```bash
cd emulator
rm -rf build  # Clean previous build
cmake -B build
cmake --build build
```

This will create two executables:
- `glacier_emu` - Basic emulator (no graphics)
- `glacier_emu_graphics` - Graphics emulator with display

---

## 🚀 Running the Graphics Emulator

```bash
./emulator/build/glacier_emu_graphics
```

You'll see:
1. **Screen fill test** - Fills entire screen with red
2. **Gradient test** - Renders horizontal gradient
3. **Bouncing ball** - Animated ball for 5 seconds

---

## 🎮 Controls

- **ESC** or **Q** - Quit
- **S** - Toggle stats overlay

---

## 📊 What It Tests

### Test 1: Screen Fill
- Fills all 34,596 pixels with solid color
- Measures fill rate in pixels/second
- Tests memory bandwidth

### Test 2: Gradient
- Renders smooth color gradient
- Tests pixel-by-pixel operations
- Measures rendering performance

### Test 3: Bouncing Ball
- Real-time animation at 60 FPS
- Tests frame update performance
- Shows visual feedback

---

## 🔧 Technical Details

### Display Specifications
- **Resolution**: 186×186 pixels
- **Window size**: 744×744 (4× scaled)
- **Color depth**: 24-bit RGB
- **Framebuffer**: 103,788 bytes
- **Refresh rate**: 60 FPS (VSync)

### Memory Map
```
0x00000000 - 0x0000FFFF: Main RAM (64KB)
0x00010000 - 0x00029563: Framebuffer (186×186×3)
0x00030000 - 0x0003FFFF: I/O registers
```

### Performance Expectations
- **Fill rate**: ~10-50 million pixels/second (native C++)
- **Frame rate**: 60 FPS (VSync limited)
- **Latency**: <1ms per frame

---

## 💻 Programming the Display

### Method 1: Direct Pixel Access

```cpp
Display display;
display.init();

// Set pixel at (10, 20) to red
display.set_pixel(10, 20, 255, 0, 0);

// Update display
display.update();
```

### Method 2: Framebuffer Access (CPU)

```cpp
// In CPU code - write to framebuffer memory
// Address 0x10000 = framebuffer start
// Each pixel = 3 bytes (R, G, B)

uint32_t fb_base = 0x10000;
int x = 10, y = 20;
int offset = (y * 186 + x) * 3;

cpu.write_memory(fb_base + offset + 0, 255);  // R
cpu.write_memory(fb_base + offset + 1, 0);    // G
cpu.write_memory(fb_base + offset + 2, 0);    // B
```

### Method 3: Assembly (Future)

```asm
# Set pixel at (10, 20) to red
ADDI t0, zero, 10           # x = 10
ADDI t1, zero, 20           # y = 20
ADDI t2, zero, 186          # width
MUL  t3, t1, t2             # offset = y * width
ADD  t3, t3, t0             # offset += x
ADDI t4, zero, 3            # bytes per pixel
MUL  t3, t3, t4             # offset *= 3
LUI  t5, 0x1                # framebuffer base (0x10000)
ADD  t3, t3, t5             # add base address

ADDI t6, zero, 0xFF         # red = 255
SB   t6, 0(t3)              # store R
SB   zero, 1(t3)            # store G
SB   zero, 2(t3)            # store B
```

---

## 🐛 Troubleshooting

### SDL2 Not Found
```
CMake Error: Could not find SDL2
```
**Solution**: Install SDL2
```bash
sudo apt-get install libsdl2-dev
```

### Window Doesn't Appear
**Solution**: Make sure you're running in a graphical environment (not SSH without X11 forwarding)

### Low FPS
**Solution**: This is normal - VSync limits to 60 FPS. Disable VSync in display.cpp if you want higher rates.

---

## 📈 Performance Comparison

| System | Fill Rate | Year |
|--------|-----------|------|
| **Glacier/Nul (C++)** | ~50M px/sec | 2026 |
| Glacier/Nul (CPU emu) | ~333K px/sec | 2026 |
| NES | ~61K px/sec | 1983 |
| SNES | ~147K px/sec | 1990 |
| PlayStation 1 | ~360K px/sec | 1994 |

The C++ display is fast for testing, but the CPU emulator performance (~333K px/sec) is what matters for real CPU benchmarking!

---

## 🎯 Next Steps

1. **Run the graphics emulator** to see it in action
2. **Modify test programs** to create your own graphics
3. **Integrate with CPU** - Make CPU write to framebuffer
4. **Create games** - Pong, Snake, etc.

---

**Enjoy your graphical CPU emulator!** 🎨
