#!/bin/bash
# verify_xt.sh
# Verifies the Glacier XT Systolic Array

echo "=========================================="
echo "GLACIER XT: NEURAL CORE VERIFICATION"
echo "=========================================="

# 1. Setup Build Dir
BUILD_DIR="/tmp/glacier_xt_build_$(date +%s)"
mkdir -p "$BUILD_DIR"

echo "[0/3] Preparing Workspace..."
cp rtl/glacier_xt/*.v "$BUILD_DIR/"
cp verification/systolic_tb.cpp "$BUILD_DIR/"

pushd "$BUILD_DIR" > /dev/null || exit

# 2. Compile RTL to C++
echo "[1/3] Compiling Logic (Verilator)..."
# Suppress warnings for unused pins at the array edges (Standard for Systolic Arrays)
verilator -Wall -Wno-PINCONNECTEMPTY -Wno-UNUSEDSIGNAL --cc systolic_array_4x4.v --exe systolic_tb.cpp -I.

if [ $? -ne 0 ]; then
    echo "[FAIL] Logic Synthesis Failed."
    popd > /dev/null
    exit 1
fi

# 3. Build Binary
echo "[2/3] Building Simulator..."
make -C obj_dir -f Vsystolic_array_4x4.mk Vsystolic_array_4x4 > /dev/null

if [ $? -ne 0 ]; then
    echo "[FAIL] Simulator Build Failed."
    popd > /dev/null
    exit 1
fi

# 4. Run
echo "[3/3] Running Neural Workload..."
./obj_dir/Vsystolic_array_4x4

popd > /dev/null
rm -rf "$BUILD_DIR"
