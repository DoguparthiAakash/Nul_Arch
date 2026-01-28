
import sys
import datetime

def generate_symbol(name="Glacier_XT_Core"):
    # Header for KiCad v6+ Symbol Library
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    header = f"""(kicad_symbol_lib (version 20211014) (generator kicad_symbol_editor)
  (symbol "{name}" (in_bom yes) (on_board yes)
    (property "Reference" "U" (id 0) (at 0 60 0)
      (effects (font (size 1.27 1.27))))
    (property "Value" "{name}" (id 1) (at 0 62.54 0)
      (effects (font (size 1.27 1.27))))
    (property "Footprint" "Package_BGA:BGA-1024_35.0x35.0mm_Layout32x32_P1.0mm_Ball0.6mm_Pad0.5mm_NSMD" (id 2) (at 0 -60 0)
      (effects (font (size 1.27 1.27) hide)))
    (symbol "{name}_0_0"
      (rectangle (start -40 50) (end 40 -50)
        (stroke (width 0.254) (type default) (color 0 0 0 0))
        (fill (type background)))
    )"""

    pins = []
    
    # helper to add visual pins
    def add_pin(name, num, x, y, type_str, orientation):
        # type: input, output, bidirectional, power_in
        return f"""    (symbol "{name}_1_1"
      (pin {type_str} line (at {x} {y} {orientation}) (length 5.08)
        (name "{name}" (effects (font (size 1.27 1.27))))
        (number "{num}" (effects (font (size 1.27 1.27))))
      )
    )"""

    # --- PIN GENERATION STRATEGY ---
    # Left Side: Control & IO (PCIe)
    # Right Side: Memory (DDR6)
    # Top: Power (VDD)
    # Bottom: Ground (VSS)

    y_start = 40
    pin_spacing = 2.54
    
    # 1. PCIe Lanes (Left Side) - Lanes 0-15
    for i in range(16):
        y = y_start - (i * pin_spacing)
        pins.append(add_pin(f"PCIE_TX_{i}", f"A{i+1}", -45.08, y, "output", "0"))
        
    # 2. DDR6 Interface (Right Side)
    for i in range(16):
        y = y_start - (i * pin_spacing)
        pins.append(add_pin(f"DDR_DQ_{i}", f"B{i+1}", 45.08, y, "bidirectional", "180"))

    # 3. Power (Top)
    pins.append(add_pin("VDD_CORE", "P1", -10, 55.08, "power_in", "270"))
    pins.append(add_pin("VDD_NPU", "P2", 10, 55.08, "power_in", "270"))
    
    # 4. Ground (Bottom)
    pins.append(add_pin("VSS", "G1", 0, -55.08, "power_in", "90"))
    
    # 5. Control (Left Bottom)
    pins.append(add_pin("CLK_IN", "C1", -45.08, -40, "input", "0"))
    pins.append(add_pin("RESET_N", "C2", -45.08, -42.54, "input", "0"))


    # Combine
    footer = "\n  )\n)"
    
    full_content = header
    for p in pins:
        # We need to inject pins into the main symbol body or sub-units
        # For simplicity in this script, we append them as separate symbols sharing the same parent context
        # Actually in S-expression format, pins go inside the (symbol "Name_1_1" ...) block.
        # Let's fix the structure slightly to valid S-expr
        pass

    # Re-writing robust simple S-expr generation
    # Simplified approach:
    
    content = f"""(kicad_symbol_lib (version 20211014) (generator kicad_symbol_editor)
  (symbol "{name}" (in_bom yes) (on_board yes)
    (property "Reference" "U" (id 0) (at -10 60 0)
      (effects (font (size 1.27 1.27))))
    (property "Value" "{name}" (id 1) (at 10 60 0)
      (effects (font (size 1.27 1.27))))
    (symbol "{name}_1_1"
      (rectangle (start -30 50) (end 30 -50)
        (stroke (width 0.254) (type default) (color 0 0 0 0))
        (fill (type background)))
"""
    
    # Pins
    # West (Left) - PCIe & Control (X = -35.08)
    y = 40
    for i in range(16):
        content += f"""      (pin output line (at -35.08 {y} 0) (length 5.08)
        (name "PCIE_TX_{i}" (effects (font (size 1.27 1.27))))
        (number "A{i}" (effects (font (size 1.27 1.27))))
      )\n"""
        y -= 2.54
    
    # East (Right) - DDR6 (X = 35.08)
    y = 40
    for i in range(16):
        content += f"""      (pin bidirectional line (at 35.08 {y} 180) (length 5.08)
        (name "DDR_DQ_{i}" (effects (font (size 1.27 1.27))))
        (number "B{i}" (effects (font (size 1.27 1.27))))
      )\n"""
        y -= 2.54

    # Top - Power (Y = 55.08)
    content += f"""      (pin power_in line (at -10 55.08 270) (length 5.08)
        (name "VDD_CORE" (effects (font (size 1.27 1.27))))
        (number "P1" (effects (font (size 1.27 1.27))))
      )\n"""
    
    content += f"""      (pin power_in line (at 10 55.08 270) (length 5.08)
        (name "VDD_NPU" (effects (font (size 1.27 1.27))))
        (number "P2" (effects (font (size 1.27 1.27))))
      )\n"""

    # Bottom - Ground (Y = -55.08)
    content += f"""      (pin power_in line (at 0 -55.08 90) (length 5.08)
        (name "VSS" (effects (font (size 1.27 1.27))))
        (number "G1" (effects (font (size 1.27 1.27))))
      )\n"""

    content += """    )
  )
)"""
    return content

if __name__ == "__main__":
    sym = generate_symbol()
    with open("board/glacier_xt.kicad_sym", "w") as f:
        f.write(sym)
    print("Generated board/glacier_xt.kicad_sym")
