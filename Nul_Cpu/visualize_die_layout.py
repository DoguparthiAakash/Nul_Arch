#!/usr/bin/env python3
"""
Glacier Fusion Ultra - Die Layout Visualizer
Interactive visualization of chip internal architecture
Similar to NVIDIA GA100 die shot visualization
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Rectangle, FancyBboxPatch
import numpy as np

class GlacierDieVisualizer:
    """Visualize Glacier Fusion Ultra die layout"""
    
    def __init__(self):
        self.fig, self.ax = plt.subplots(figsize=(16, 12))
        self.ax.set_xlim(0, 100)
        self.ax.set_ylim(0, 100)
        self.ax.set_aspect('equal')
        self.ax.axis('off')
        
        # Color scheme
        self.colors = {
            'p_core': '#FF6B6B',      # Red - Performance cores
            'e_core': '#4ECDC4',      # Cyan - Efficiency cores
            'gpu': '#95E1D3',         # Light green - GPU shader cores
            'npu': '#F38181',         # Pink - NPU inference
            'tpu': '#AA96DA',         # Purple - TPU training
            'l3': '#FFD93D',          # Yellow - L3 cache
            'hbm': '#6BCF7F',         # Green - HBM3 memory
            'fabric': '#C7CEEA',      # Light blue - Interconnect
            'power': '#FFA07A',       # Orange - Power delivery
        }
    
    def draw_component(self, x, y, width, height, color, label, sublabel=""):
        """Draw a component block"""
        rect = FancyBboxPatch(
            (x, y), width, height,
            boxstyle="round,pad=0.1",
            linewidth=1.5,
            edgecolor='black',
            facecolor=color,
            alpha=0.8
        )
        self.ax.add_patch(rect)
        
        # Main label
        self.ax.text(
            x + width/2, y + height/2 + 0.5,
            label,
            ha='center', va='center',
            fontsize=8, fontweight='bold'
        )
        
        # Sublabel
        if sublabel:
            self.ax.text(
                x + width/2, y + height/2 - 0.8,
                sublabel,
                ha='center', va='center',
                fontsize=6
            )
    
    def draw_die_layout(self):
        """Draw complete die layout"""
        
        # Title
        self.ax.text(
            50, 97,
            'Glacier Fusion Ultra - Die Layout (3nm, ~400mm²)',
            ha='center', va='top',
            fontsize=16, fontweight='bold'
        )
        
        self.ax.text(
            50, 94,
            '10-core CPU | 40-core GPU | 16 NPU | 8 TPU | 32GB HBM3',
            ha='center', va='top',
            fontsize=10
        )
        
        # === CPU CORES (Top section) ===
        # P-Cores (4x) - Larger
        p_core_y = 80
        p_core_spacing = 8
        for i in range(4):
            x = 10 + i * p_core_spacing
            self.draw_component(
                x, p_core_y, 6, 6,
                self.colors['p_core'],
                f'P{i}',
                '4.0GHz'
            )
        
        # E-Cores (6x) - Smaller
        e_core_y = 72
        e_core_spacing = 6
        for i in range(6):
            x = 10 + i * e_core_spacing
            self.draw_component(
                x, e_core_y, 4, 4,
                self.colors['e_core'],
                f'E{i}',
                '2.5GHz'
            )
        
        # === L3 CACHE (Right of CPU) ===
        self.draw_component(
            50, 72, 40, 14,
            self.colors['l3'],
            'L3 Cache',
            '64MB Shared'
        )
        
        # === GPU CLUSTER (Middle-left) ===
        # 40 shader cores in 8×5 grid
        gpu_start_x = 5
        gpu_start_y = 35
        gpu_cols = 8
        gpu_rows = 5
        gpu_size = 3.5
        gpu_spacing = 4
        
        for row in range(gpu_rows):
            for col in range(gpu_cols):
                core_num = row * gpu_cols + col
                x = gpu_start_x + col * gpu_spacing
                y = gpu_start_y + row * gpu_spacing
                self.draw_component(
                    x, y, gpu_size, gpu_size,
                    self.colors['gpu'],
                    f'G{core_num}',
                    '256A'
                )
        
        # GPU label
        self.ax.text(
            gpu_start_x + (gpu_cols * gpu_spacing) / 2,
            gpu_start_y + (gpu_rows * gpu_spacing) + 2,
            'GPU Cluster (40 cores)',
            ha='center', fontsize=10, fontweight='bold'
        )
        
        # === NPU CLUSTER (Middle-center) ===
        # 16 cores in 4×4 grid
        npu_start_x = 42
        npu_start_y = 40
        npu_size = 3
        npu_spacing = 3.8
        
        for row in range(4):
            for col in range(4):
                core_num = row * 4 + col
                x = npu_start_x + col * npu_spacing
                y = npu_start_y + row * npu_spacing
                self.draw_component(
                    x, y, npu_size, npu_size,
                    self.colors['npu'],
                    f'N{core_num}',
                    '32×32'
                )
        
        # NPU label
        self.ax.text(
            npu_start_x + 7.5,
            npu_start_y + 17,
            'NPU (16 cores)\n64 TOPS',
            ha='center', fontsize=9, fontweight='bold'
        )
        
        # === TPU CLUSTER (Middle-right) ===
        # 8 cores in 2×4 grid
        tpu_start_x = 62
        tpu_start_y = 42
        tpu_size = 4
        tpu_spacing = 5
        
        for row in range(2):
            for col in range(4):
                core_num = row * 4 + col
                x = tpu_start_x + col * tpu_spacing
                y = tpu_start_y + row * tpu_spacing
                self.draw_component(
                    x, y, tpu_size, tpu_size,
                    self.colors['tpu'],
                    f'T{core_num}',
                    '64×64'
                )
        
        # TPU label
        self.ax.text(
            tpu_start_x + 10,
            tpu_start_y + 12,
            'TPU (8 cores)\n256 TOPS',
            ha='center', fontsize=9, fontweight='bold'
        )
        
        # === SYSTEM FABRIC (Bottom-middle) ===
        self.draw_component(
            10, 25, 80, 4,
            self.colors['fabric'],
            'Ring Bus Fabric (2048-bit, 1 TB/s)',
            ''
        )
        
        # === HBM3 MEMORY CONTROLLERS (Bottom) ===
        hbm_y = 10
        hbm_spacing = 20
        for i in range(4):
            x = 10 + i * hbm_spacing
            self.draw_component(
                x, hbm_y, 15, 10,
                self.colors['hbm'],
                f'HBM3-{i}',
                '8GB\n256GB/s'
            )
        
        # === POWER DELIVERY (Left side) ===
        self.draw_component(
            2, 55, 2, 12,
            self.colors['power'],
            'PWR',
            '0.8V'
        )
        
        self.draw_component(
            2, 42, 2, 10,
            self.colors['power'],
            'PWR',
            '1.2V'
        )
        
        # === LEGEND ===
        legend_x = 2
        legend_y = 5
        legend_items = [
            ('P-Core (4.0 GHz)', self.colors['p_core']),
            ('E-Core (2.5 GHz)', self.colors['e_core']),
            ('GPU Shader', self.colors['gpu']),
            ('NPU Inference', self.colors['npu']),
            ('TPU Training', self.colors['tpu']),
            ('L3 Cache', self.colors['l3']),
            ('HBM3 Memory', self.colors['hbm']),
        ]
        
        for i, (label, color) in enumerate(legend_items):
            y = legend_y - i * 1.2
            rect = Rectangle((legend_x, y), 1, 0.8, facecolor=color, edgecolor='black')
            self.ax.add_patch(rect)
            self.ax.text(legend_x + 1.5, y + 0.4, label, va='center', fontsize=7)
        
        # === STATISTICS ===
        stats_text = """
        Die Size: ~400 mm²
        Process: 3nm (TSMC N3E)
        Transistors: ~50 billion
        Package: BGA-2048
        TDP: 250W (350W burst)
        
        Performance:
        • CPU: 40K Geekbench
        • GPU: 10 TFLOPS
        • AI: 320 TOPS
        • Memory: 1 TB/s
        """
        
        self.ax.text(
            95, 65,
            stats_text,
            ha='left', va='top',
            fontsize=7,
            family='monospace',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5)
        )
    
    def save_and_show(self, filename='glacier_die_layout.png'):
        """Save and display the visualization"""
        self.draw_die_layout()
        plt.tight_layout()
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"✅ Die layout saved to: {filename}")
        plt.show()


if __name__ == "__main__":
    print("\n🔬 Generating Glacier Fusion Ultra Die Layout...")
    print("   Similar to NVIDIA GA100 visualization\n")
    
    visualizer = GlacierDieVisualizer()
    visualizer.save_and_show('board/glacier_die_layout.png')
    
    print("\n✅ Visualization complete!")
    print("   Open: board/glacier_die_layout.png")
    print("   Shows all 74 compute units:")
    print("   • 4 P-Cores + 6 E-Cores")
    print("   • 40 GPU shader cores")
    print("   • 16 NPU inference cores")
    print("   • 8 TPU training cores")
    print("   • 4 HBM3 memory stacks\n")
