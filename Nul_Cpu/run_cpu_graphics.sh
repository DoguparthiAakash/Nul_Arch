#!/bin/bash
# Glacier/Nul CPU - Pure CPU Graphics Test

echo "╔════════════════════════════════════════════════════════════╗"
echo "║         Glacier/Nul CPU - Pure CPU Graphics Test           ║"
echo "║         100% Custom CPU - Like AstroSam's Astro8!          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

cd "$(dirname "$0")/emulator"

if [ ! -f "build/glacier_emu_cpu_pure" ]; then
    echo "⚠️  Executable not found. Building..."
    cmake --build build
    echo ""
fi

echo "🚀 Running YOUR Glacier/Nul CPU..."
echo "   (PC CPU only emulates - YOUR CPU does all the work!)"
echo ""

./build/glacier_emu_cpu_pure

echo ""
echo "✅ Test complete!"
