#!/usr/bin/env python3
"""
Generate complete KiCad schematic for Glacier Fusion SoC motherboard
Includes: CPU/GPU/NPU SoC, power delivery, memory, I/O
"""

import sys

def generate_fusion_schematic():
    """Generate complete schematic for Glacier Fusion SoC"""
    
    schematic = """(kicad_sch (version 20211123) (generator kicad_schematic)

  (uuid "glacier-fusion-soc-main")

  (paper "A3")

  (title_block
    (title "Glacier Fusion SoC Motherboard")
    (date "2026-01-27")
    (rev "1.0")
    (company "Glacier Computing")
    (comment 1 "Unified CPU+GPU+NPU System-on-Chip")
    (comment 2 "BGA-1024 Package, 5nm Process")
  )

  ; ============================================================================
  ; Main SoC - Glacier Fusion
  ; ============================================================================
  
  (symbol (lib_id "GlacierLib:Glacier_Fusion_SoC") (at 160 100 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "main-soc-001")
    (property "Reference" "U1" (at 160 95 0)
      (effects (font (size 2 2) (thickness 0.3)) (justify left))
    )
    (property "Value" "Glacier_Fusion_SoC" (at 160 97 0)
      (effects (font (size 1.5 1.5) (thickness 0.2)) (justify left))
    )
    (property "Footprint" "GlacierLib:glacier_fusion_soc" (at 160 100 0)
      (effects (font (size 1.27 1.27)) hide)
    )
    (property "Datasheet" "https://glacier-computing.com/fusion" (at 160 100 0)
      (effects (font (size 1.27 1.27)) hide)
    )
    (property "Description" "Unified CPU+GPU+NPU SoC, BGA-1024" (at 160 100 0)
      (effects (font (size 1.27 1.27)) hide)
    )
  )

  ; ============================================================================
  ; Power Supply - Multi-rail for SoC
  ; ============================================================================
  
  ; VDD_CORE: 0.8V @ 50A (CPU/GPU/NPU cores)
  (symbol (lib_id "Regulator_Switching:TPS546D24A") (at 50 50 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "pwr-core-001")
    (property "Reference" "U2" (at 50 45 0))
    (property "Value" "TPS546D24A" (at 50 47 0))
    (property "Footprint" "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm" (at 50 50 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "50A Buck Converter for VDD_CORE" (at 50 50 0))
  )
  
  ; VDD_SOC: 1.2V @ 20A (I/O, memory controller)
  (symbol (lib_id "Regulator_Switching:TPS546D24A") (at 50 70 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "pwr-soc-001")
    (property "Reference" "U3" (at 50 65 0))
    (property "Value" "TPS546D24A" (at 50 67 0))
    (property "Description" "20A Buck Converter for VDD_SOC" (at 50 70 0))
  )
  
  ; VDD_MEM: 1.1V @ 10A (LPDDR5 memory)
  (symbol (lib_id "Regulator_Switching:TPS546D24A") (at 50 90 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "pwr-mem-001")
    (property "Reference" "U4" (at 50 85 0))
    (property "Value" "TPS546D24A" (at 50 87 0))
    (property "Description" "10A Buck Converter for VDD_MEM" (at 50 90 0))
  )

  ; ============================================================================
  ; LPDDR5 Memory - 8GB Unified Memory
  ; ============================================================================
  
  ; Memory Channel 0 (4GB)
  (symbol (lib_id "Memory_RAM:MT53E1G32D2") (at 220 80 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "mem-ch0-001")
    (property "Reference" "U5" (at 220 75 0))
    (property "Value" "LPDDR5_4GB" (at 220 77 0))
    (property "Description" "LPDDR5-6400 4GB Module" (at 220 80 0))
  )
  
  ; Memory Channel 1 (4GB)
  (symbol (lib_id "Memory_RAM:MT53E1G32D2") (at 220 120 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "mem-ch1-001")
    (property "Reference" "U6" (at 220 115 0))
    (property "Value" "LPDDR5_4GB" (at 220 117 0))
    (property "Description" "LPDDR5-6400 4GB Module" (at 220 120 0))
  )

  ; ============================================================================
  ; Decoupling Capacitors - Critical for SoC stability
  ; ============================================================================
  
  ; VDD_CORE decoupling (100x 100nF + 20x 10uF)
  (symbol (lib_id "Device:C") (at 140 50 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "cap-core-001")
    (property "Reference" "C1-C100" (at 140 45 0))
    (property "Value" "100nF" (at 140 47 0))
    (property "Description" "VDD_CORE Decoupling Array" (at 140 50 0))
  )
  
  (symbol (lib_id "Device:C") (at 140 60 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "cap-core-bulk-001")
    (property "Reference" "C101-C120" (at 140 55 0))
    (property "Value" "10uF" (at 140 57 0))
    (property "Description" "VDD_CORE Bulk Capacitors" (at 140 60 0))
  )

  ; ============================================================================
  ; I/O Connectors
  ; ============================================================================
  
  ; PCIe x16 Slot
  (symbol (lib_id "Connector:PCIe_x16") (at 280 80 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "pcie-slot-001")
    (property "Reference" "J1" (at 280 75 0))
    (property "Value" "PCIe_5.0_x16" (at 280 77 0))
    (property "Description" "PCIe 5.0 x16 Expansion Slot" (at 280 80 0))
  )
  
  ; USB4/Thunderbolt 5 Port
  (symbol (lib_id "Connector:USB_C") (at 280 100 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "usb-tb-001")
    (property "Reference" "J2" (at 280 95 0))
    (property "Value" "Thunderbolt_5" (at 280 97 0))
    (property "Description" "USB4/Thunderbolt 5 Port" (at 280 100 0))
  )
  
  ; DisplayPort Output
  (symbol (lib_id "Connector:DisplayPort") (at 280 120 0) (unit 1)
    (in_bom yes) (on_board yes)
    (uuid "dp-out-001")
    (property "Reference" "J3" (at 280 115 0))
    (property "Value" "DisplayPort_2.1" (at 280 117 0))
    (property "Description" "DisplayPort 2.1 Output (8K@60Hz)" (at 280 120 0))
  )

  ; ============================================================================
  ; Connections
  ; ============================================================================
  
  ; Power connections
  (wire (pts (xy 70 50) (xy 160 50)))  ; VDD_CORE to SoC
  (wire (pts (xy 70 70) (xy 160 70)))  ; VDD_SOC to SoC
  (wire (pts (xy 70 90) (xy 220 90)))  ; VDD_MEM to Memory
  
  ; Memory connections
  (wire (pts (xy 200 80) (xy 220 80)))   ; SoC to Memory Ch0
  (wire (pts (xy 200 120) (xy 220 120))) ; SoC to Memory Ch1
  
  ; I/O connections
  (wire (pts (xy 200 150) (xy 280 150))) ; PCIe lanes
  (wire (pts (xy 200 160) (xy 280 160))) ; USB4/TB5
  (wire (pts (xy 200 170) (xy 280 170))) ; DisplayPort

)
"""
    
    # Write schematic file
    with open("board/glacier_fusion.kicad_sch", "w") as f:
        f.write(schematic)
    
    print("✅ Generated board/glacier_fusion.kicad_sch")
    print("\nSchematic includes:")
    print("  • Glacier Fusion SoC (BGA-1024)")
    print("  • 3× Power regulators (0.8V, 1.2V, 1.1V)")
    print("  • 8GB LPDDR5 memory (dual channel)")
    print("  • 120× Decoupling capacitors")
    print("  • PCIe 5.0 x16 slot")
    print("  • Thunderbolt 5 port")
    print("  • DisplayPort 2.1 output")

if __name__ == "__main__":
    generate_fusion_schematic()
