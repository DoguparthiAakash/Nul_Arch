
import sys
import datetime

def generate_footprint(name="BGA-1024_Glacier_XT"):
    # BGA Parameters
    rows = 32
    cols = 32
    pitch = 1.0  # mm
    pad_size = 0.5 # mm
    
    # Calculate offset to center the grid
    width = (cols - 1) * pitch
    height = (rows - 1) * pitch
    x_start = -width / 2.0
    y_start = height / 2.0 # Top left
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    
    header = f"""(kicad_pcb_footprint (version 20211014) (generator kicad_footprint_editor)
  (layer "F.Cu")
  (tedit {timestamp})
  (descr "Glacier XT BGA-1024, 32x32 grid, 1.0mm pitch")
  (tags "BGA 1024 CPU")
  (attr smd)
  (fp_text reference "REF**" (at 0 -{height/2 + 2} 0) (layer "F.SilkS")
    (effects (font (size 1 1) (thickness 0.15)))
  )
  (fp_text value "{name}" (at 0 {height/2 + 2} 0) (layer "F.Fab")
    (effects (font (size 1 1) (thickness 0.15)))
  )
  (fp_line (start -{width/2 + 1} {height/2 + 1}) (end {width/2 + 1} {height/2 + 1}) (layer "F.SilkS") (width 0.12))
  (fp_line (start {width/2 + 1} {height/2 + 1}) (end {width/2 + 1} -{height/2 + 1}) (layer "F.SilkS") (width 0.12))
  (fp_line (start {width/2 + 1} -{height/2 + 1}) (end -{width/2 + 1} -{height/2 + 1}) (layer "F.SilkS") (width 0.12))
  (fp_line (start -{width/2 + 1} -{height/2 + 1}) (end -{width/2 + 1} {height/2 + 1}) (layer "F.SilkS") (width 0.12))
"""

    pads = ""
    
    # Grid Generation
    # Rows: A, B, C... (exclude I, O, Q, S, X, Z usually, but let's stick to simple A-Z, AA... for now)
    # Actually KiCad BGA convention usually: Rows=Letters (A..H, J..N, P..), Cols=Numbers (1..32)
    
    row_chars = "ABCDEFGHJKLMNPRTUVWY" # Standard JEDEC row letters (skips I, O, Q, S, X, Z)
    # We need 32 rows, so let's extend:
    # A..V is 20. Need 12 more. AA, AB...
    full_rows = list(row_chars)
    for c in row_chars:
        if len(full_rows) < 32:
            full_rows.append("A" + c)
            
    for r in range(rows):
        for c in range(cols):
            x = x_start + (c * pitch)
            y = y_start - (r * pitch)
            
            # Name: RowCol (e.g., A1, B2)
            pad_name = f"{full_rows[r]}{c+1}"
            
            pads += f"""  (pad "{pad_name}" smd circle (at {x} {y}) (size {pad_size} {pad_size}) (layers "F.Cu" "F.Paste" "F.Mask"))\n"""

    footer = ")"
    return header + pads + footer

if __name__ == "__main__":
    fp = generate_footprint()
    with open("board/glacier_xt.kicad_mod", "w") as f:
        f.write(fp)
    print("Generated board/glacier_xt.kicad_mod")
