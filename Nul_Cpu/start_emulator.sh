#!/bin/bash
# Glacier/Nul CPU Emulator - Startup Script

echo "╔════════════════════════════════════════════════════════════╗"
echo "║         Glacier/Nul CPU Emulator                           ║"
echo "║         32-bit RISC Processor                              ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if emulator is built
if [ ! -f "emulator/build/glacier_emu" ]; then
    echo "⚠️  Emulator not built yet. Building now..."
    echo ""
    
    cd emulator
    
    # Build with CMake
    echo "📦 Configuring with CMake..."
    cmake -B build -DCMAKE_BUILD_TYPE=Release
    
    if [ $? -ne 0 ]; then
        echo "❌ CMake configuration failed!"
        exit 1
    fi
    
    echo ""
    echo "🔨 Compiling emulator..."
    cmake --build build
    
    if [ $? -ne 0 ]; then
        echo "❌ Build failed!"
        exit 1
    fi
    
    cd ..
    echo ""
    echo "✅ Build complete!"
    echo ""
fi

# Run the emulator
echo "🚀 Starting Glacier/Nul CPU Emulator..."
echo ""
echo "════════════════════════════════════════════════════════════"
echo ""

./emulator/build/glacier_emu

echo ""
echo "════════════════════════════════════════════════════════════"
echo ""
echo "✅ Emulator finished"
echo ""
echo "📚 Documentation:"
echo "   - ISA Specification: isa_specification.md"
echo "   - Emulator README: emulator/README.md"
echo "   - Project Overview: PROJECT_OVERVIEW.md"
echo ""
echo "🔧 Commands:"
echo "   - Rebuild: cd emulator && cmake --build build"
echo "   - Clean: rm -rf emulator/build"
echo "   - View code: cat emulator/src/cpu_core.cpp"
echo ""
