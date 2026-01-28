# Glacier Die Layout Viewer

## 🔬 Interactive Die Visualization

**File**: `board/glacier_die_viewer.html`

### Features
- **Interactive visualization** of all 74 compute units
- **Hover tooltips** with detailed specs
- **Color-coded components** by type
- **Real-time statistics** display

### Open the Viewer
```bash
# Open in browser
xdg-open board/glacier_die_viewer.html

# Or double-click the file
```

### What You'll See

**All Internal Components Visible:**
- ✅ **4× P-Cores** (Performance @ 4.0 GHz)
- ✅ **6× E-Cores** (Efficiency @ 2.5 GHz)
- ✅ **40× GPU Shader Cores** (256 ALUs each)
- ✅ **16× NPU Cores** (32×32 matrices)
- ✅ **8× TPU Cores** (64×64 matrices)
- ✅ **L3 Cache** (64MB)
- ✅ **4× HBM3 Stacks** (8GB each)
- ✅ **System Fabric** (2048-bit ring bus)

### Similar to NVIDIA GA100
Just like the GA100 die shot shows all 128 SMs, this viewer shows all 74 compute units in Glacier Fusion Ultra with:
- Individual core labels
- Performance specifications
- Interactive tooltips
- Color-coded by function

### Component Details
Hover over any component to see:
- Core specifications
- Clock speeds
- Architecture details
- Performance metrics

---

**Total: 74 Compute Units | 320 TOPS AI | 10 TFLOPS GPU**
