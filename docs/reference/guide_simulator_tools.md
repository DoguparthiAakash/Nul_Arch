# Guide: The Browser Simulator and Command-Line Tools

**Status:** Informative.

## Browser simulator

Open [the simulator](/simulator.html). It runs NUL-ISA programs in your browser and shows them on an illustrative floorplan of a core drawn in the style of a layout viewer. It is not the layout of NXD-0, and no NUL-ISA core exists as a hardware design yet.

### Controls

| Control | Action |
|---|---|
| Step (space) | Run one instruction, animated through its five phases |
| Phase (p) | Advance one phase: fetch, decode and read, execute, memory, write back |
| Back (b) | Undo the last instruction, including memory writes |
| Run (r) | Run at the chosen speed. At 8 instructions per second or less each phase is animated; above that the display shows activity as a fading glow |
| Reset | Reload the program |
| Fit, labels, wires, glow | View options. Drag to pan, scroll to zoom, click a block to see what it does |

### Panels

- **Registers:** a register changed by the last instruction is marked.
- **Listing:** address, machine word and disassembly; the current instruction is highlighted.
- **Trace:** one row per instruction with its effect (register written, memory read or written, branch taken, loop-back).
- **Memory:** a 256-byte window; the word last touched is yellow. Type a hex address to move.
- **Edit program:** write your own and press Assemble and load. Errors show the line and a suggestion.

### What is exact and what is not

Results of every instruction are exact and checked against the Python simulator. The five phases inside one instruction are a teaching animation. Energy is relative and uses assumed weights. The floorplan is a drawing of the architecture.

## Command-line tools

| Tool | Use |
|---|---|
| `python3 isa/nulasm.py prog.nul --list --run` | Assemble, list, run |
| `python3 isa/nulasm.py prog.nul -O --energy` | Optimize and report relative energy |
| `python3 isa/nulasm.py --disasm out.bin` | Disassemble |
| `python3 isa/cosim.py` | Cross-check against QEMU |
| `python3 site/test_nulcore.py` | Cross-check the browser simulator |
| `python3 tools/gen_isa_reference.py` | Regenerate the instruction reference |
| `python3 site/build.py` | Rebuild this website and these manuals, including PDFs |

## Revision history

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-20 | First version. |
