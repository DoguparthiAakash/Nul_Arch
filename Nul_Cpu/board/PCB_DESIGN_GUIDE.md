# Glacier Fusion SoC - PCB Design Guide

## 📋 Complete Design Package

### Generated Files

1. **Symbol**: `board/glacier_xt.kicad_sym`
   - Glacier Fusion SoC symbol
   - 1024 pins organized by function
   - Power, ground, I/O groups

2. **Footprint**: `board/GlacierLib.pretty/glacier_xt.kicad_mod`
   - BGA-1024 package
   - 32×32 grid, 1.0mm pitch
   - 33mm × 33mm body size

3. **Schematic**: `board/glacier_fusion.kicad_sch`
   - Complete motherboard design
   - Power delivery network
   - Memory interfaces
   - I/O connectors

---

## 🔌 Pin Assignment

### Power Pins (Total: 256 pins)
- **VDD_CORE** (0.8V): 128 pins - CPU/GPU/NPU cores
- **VDD_SOC** (1.2V): 64 pins - I/O, controllers
- **VDD_MEM** (1.1V): 32 pins - Memory interface
- **GND**: 32 pins - Ground reference

### Memory Interface (Total: 256 pins)
- **Channel 0**: 128 pins (64-bit data + control)
- **Channel 1**: 128 pins (64-bit data + control)
- **Bandwidth**: 200 GB/s (LPDDR5-6400)

### PCIe 5.0 (Total: 128 pins)
- **16 lanes**: 64 TX + 64 RX
- **Speed**: 32 GT/s per lane
- **Bandwidth**: 64 GB/s bidirectional

### USB4/Thunderbolt 5 (Total: 64 pins)
- **4 lanes**: 16 TX + 16 RX + control
- **Speed**: 80 Gbps
- **Power Delivery**: 240W

### DisplayPort 2.1 (Total: 32 pins)
- **4 lanes**: 16 TX + control
- **Resolution**: 8K@60Hz or 4K@240Hz

### Misc I/O (Total: 64 pins)
- GPIO, SPI, I2C, UART
- Audio (I2S)
- Debug (JTAG)

---

## ⚡ Power Delivery Network

### Requirements

| Rail | Voltage | Current | Power | Regulator |
|------|---------|---------|-------|-----------|
| VDD_CORE | 0.8V | 50A | 40W | TPS546D24A |
| VDD_SOC | 1.2V | 20A | 24W | TPS546D24A |
| VDD_MEM | 1.1V | 10A | 11W | TPS546D24A |
| **Total** | - | **80A** | **75W** | - |

### Decoupling Strategy

**VDD_CORE** (most critical):
- 100× 100nF ceramic (X7R, 0402)
- 20× 10µF ceramic (X7R, 0805)
- 4× 100µF tantalum (bulk)
- Placement: < 5mm from BGA pads

**VDD_SOC**:
- 50× 100nF ceramic
- 10× 10µF ceramic
- 2× 100µF tantalum

**VDD_MEM**:
- 32× 100nF ceramic
- 8× 10µF ceramic

---

## 🏗️ PCB Stackup (10-layer)

```
Layer 1:  Signal (Top)        - Components, high-speed signals
Layer 2:  GND                  - Solid ground plane
Layer 3:  Signal               - PCIe, USB4 routing
Layer 4:  VDD_CORE (0.8V)      - Power plane
Layer 5:  Signal               - Memory routing
Layer 6:  GND                  - Solid ground plane
Layer 7:  Signal               - Memory routing
Layer 8:  VDD_SOC (1.2V)       - Power plane
Layer 9:  GND                  - Solid ground plane
Layer 10: Signal (Bottom)      - Low-speed signals
```

**Specifications**:
- **Material**: FR-4, Tg 170°C
- **Thickness**: 1.6mm total
- **Copper**: 1oz (35µm) inner, 2oz (70µm) outer
- **Via**: 0.2mm drill, 0.4mm pad
- **Trace**: 0.1mm min width/spacing
- **Impedance**: 50Ω single-ended, 100Ω differential

---

## 📐 Layout Guidelines

### BGA Fanout
- **Via-in-pad**: Required for inner rows
- **Dog-bone**: For outer 2 rows
- **Via size**: 0.25mm drill, 0.45mm pad
- **Escape routing**: 4 layers minimum

### High-Speed Signals
- **PCIe 5.0**: 
  - Differential pairs, 100Ω ±10%
  - Length matching: ±5mm per lane
  - Via count: < 4 per trace
  
- **Memory (LPDDR5)**:
  - Fly-by topology for address/command
  - Point-to-point for data
  - Length matching: ±0.5mm per byte group

### Thermal Management
- **Thermal vias**: 5×5 array under SoC
- **Via specs**: 0.3mm drill, filled with epoxy
- **Heatsink**: 40mm × 40mm, 0.5°C/W
- **TIM**: Thermal paste, 5 W/mK

---

## 🧪 Design Verification

### Pre-Layout Checks
- [ ] Schematic review (power, connections)
- [ ] Pin assignment validation
- [ ] BOM generation
- [ ] Footprint verification

### Post-Layout Checks
- [ ] DRC (Design Rule Check)
- [ ] ERC (Electrical Rule Check)
- [ ] Signal integrity simulation
- [ ] Power integrity analysis
- [ ] Thermal simulation

### Manufacturing Checks
- [ ] Gerber generation
- [ ] NC drill file
- [ ] Assembly drawing
- [ ] BOM for assembly
- [ ] Test points placement

---

## 📦 Bill of Materials (Key Components)

| Ref | Part Number | Description | Qty | Unit Price |
|-----|-------------|-------------|-----|------------|
| U1 | GLACIER-FUSION-001 | SoC (BGA-1024) | 1 | $299 |
| U2-U4 | TPS546D24A | 50A Buck Converter | 3 | $8 |
| U5-U6 | MT53E1G32D2 | LPDDR5 4GB | 2 | $25 |
| C1-C100 | GRM155R71C104KA88 | 100nF 0402 | 200 | $0.01 |
| C101-C140 | GRM21BR71C106KE15 | 10µF 0805 | 40 | $0.10 |
| J1 | PCIe-x16-5.0 | PCIe Slot | 1 | $5 |
| J2 | USB4-C-001 | USB-C Connector | 1 | $3 |
| J3 | DP-2.1-001 | DisplayPort | 1 | $2 |

**Total BOM Cost**: ~$450 (prototype), ~$350 (volume)

---

## 🎯 Manufacturing

### PCB Fabrication
- **Vendor**: JLCPCB, PCBWay, or OSH Park
- **Quantity**: 5 prototypes
- **Lead Time**: 2-3 weeks
- **Cost**: $200-300 per board

### Assembly
- **Process**: Reflow soldering
- **Stencil**: Laser-cut, 0.1mm thickness
- **Profile**: Lead-free (SAC305)
- **Inspection**: AOI + X-ray for BGA

### Testing
- **Continuity**: All power rails
- **Short test**: No shorts between rails
- **Boundary scan**: JTAG chain test
- **Functional**: Boot test with firmware

---

## ✅ Next Steps

1. **Review schematic** in KiCad
2. **Import to PCB editor** (F8 → Update PCB)
3. **Place components** according to layout guide
4. **Route critical signals** (power, memory, PCIe)
5. **Run DRC/ERC**
6. **Generate Gerbers**
7. **Order PCBs**

---

**Files Ready for KiCad!** Open `board/glacier_fusion.kicad_sch` to begin! 🚀
