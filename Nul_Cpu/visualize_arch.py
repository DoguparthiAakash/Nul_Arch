import sys
import os

def generate_ascii_arch():
    """Generates a text-based block diagram of the architecture"""
    diagram = r"""
    +--------------------------------------------------------------------------+
    |                          GLACIER SoC PACKAGE                             |
    |                                                                          |
    |  +---------------------+      +---------------------+                    |
    |  |   COMPUTE COMPLEX   |      |   AURORA iGPU (VPU) |                    |
    |  |                     |      |                     |                    |
    |  |  +-------+ +-------+|      |  +---------------+  |                    |
    |  |  | CORE0 | | CORE1 ||<---->|  | 8x EXECUTION  |  |                    |
    |  |  | (P/E) | | (P/E) ||      |  |     UNITS     |  |                    |
    |  |  +-------+ +-------+|      |  +---------------+  |                    |
    |  |      ^         ^    |      |         ^           |                    |
    |  +------+---------+----+      +---------+-----------+                    |
    |         |         |                     |                                |
    |      +--v---------v---------------------v--+                             |
    |      |            RING INTERCONNECT        |                             |
    |      +------------------+------------------+                             |
    |                         |                                                |
    |          +--------------v----------------+                               |
    |          |    UNCORE / SYSTEM AGENT      |                               |
    |          |                               |                               |
    |          |  [CRYO-SCHEDULER] [MEM CTRL]  |                               |
    |          +--------------+----------------+                               |
    |                         |                                                |
    |                  +------v-------+                                        |
    |                  |  DDR6 RAM    |                                        |
    |                  +--------------+                                        |
    +--------------------------------------------------------------------------+
    """
    print(diagram)

def generate_dot_file():
    """Generates a Graphviz .dot file for high-quality rendering"""
    dot_content = """
    digraph G {
        rankdir=TB;
        node [shape=box, style=filled, fillcolor=white];
        bgcolor="#eeeeee";
        
        subgraph cluster_soc {
            label = "Glacier SoC";
            style=filled;
            fillcolor="#ddddff";
            
            subgraph cluster_res {
                label = "Compute Resources";
                Core0 [label="Core 0\n(P/E Mode)"];
                Core1 [label="Core 1\n(P/E Mode)"];
                GPU [label="Aurora iGPU\n(Video Engine)", fillcolor="#ffeeee"];
            }
            
            Ring [label="Coherent Ring Interconnect", width=5, fillcolor="#cccccc"];
            
            subgraph cluster_uncore {
                label = "Uncore";
                Scheduler [label="Cryo Thermal\nScheduler"];
                MemCtrl [label="Nexus Memory\nController"];
            }
            
            Core0 -> Ring;
            Core1 -> Ring;
            GPU -> Ring;
            
            Ring -> Scheduler;
            Ring -> MemCtrl;
        }
        
        DRAM [label="DDR6 / HBM3 Memory", shape=cylinder, fillcolor="#ffffcc"];
        MemCtrl -> DRAM [label="1.0V PAM-4", penwidth=2];
    }
    """
    
    with open("glacier_arch.dot", "w") as f:
        f.write(dot_content)
    
    print("[*] Generated 'glacier_arch.dot'.")
    print("    Render with: dot -Tpng glacier_arch.dot -o glacier_arch.png")

if __name__ == "__main__":
    print("Generating Glacier Architecture Visualization...")
    generate_ascii_arch()
    generate_dot_file()
