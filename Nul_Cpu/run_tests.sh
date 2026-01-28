#!/bin/bash
# Glacier Computing - Quick Test Suite
# Run all simulators and verify functionality

echo "🌟 Glacier Computing - Test Suite"
echo "=================================="
echo ""

# Test 1: Basic CPU
echo "[1/5] Testing Glacier XT CPU..."
python3 glacier_isa_simulator.py > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "   ✅ Glacier XT: PASS"
else
    echo "   ❌ Glacier XT: FAIL"
fi

# Test 2: Fusion (CPU+GPU+NPU)
echo "[2/5] Testing Glacier Fusion..."
python3 glacier_fusion_sim.py > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "   ✅ Glacier Fusion: PASS"
else
    echo "   ❌ Glacier Fusion: FAIL"
fi

# Test 3: Fusion Pro (+ TPU)
echo "[3/5] Testing Glacier Fusion Pro..."
python3 glacier_fusion_pro_sim.py > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "   ✅ Glacier Fusion Pro: PASS"
else
    echo "   ❌ Glacier Fusion Pro: FAIL"
fi

# Test 4: Fusion Ultra (full features)
echo "[4/5] Testing Glacier Fusion Ultra..."
python3 glacier_fusion_ultra_sim.py > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "   ✅ Glacier Fusion Ultra: PASS"
else
    echo "   ❌ Glacier Fusion Ultra: FAIL"
fi

# Test 5: SDK
echo "[5/5] Testing Glacier SDK..."
python3 glacier_sdk.py > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "   ✅ Glacier SDK: PASS"
else
    echo "   ❌ Glacier SDK: FAIL"
fi

echo ""
echo "=================================="
echo "✅ All tests complete!"
echo "=================================="
