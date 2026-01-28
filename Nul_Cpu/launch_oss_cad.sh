#!/bin/bash
# launch_oss_cad.sh
# Wrapper to launch the OSS CAD Suite environment in a new terminal

# 1. Add OSS CAD to PATH
export PATH="/opt/oss-cad-suite/bin:$PATH"

# 2. Print Welcome Message
echo "=================================================="
echo "      GLACIER STUDIO - OSS CAD TERMINAL"
echo "=================================================="
echo "Environment Loaded: /opt/oss-cad-suite"
echo "Available Tools:"
echo "  > yosys     (Logic Synthesis)"
echo "  > nextpnr   (FPGA Place & Route)"
echo "  > verilator (Simulation)"
echo "=================================================="

# 3. Drop into an interactive shell
exec bash
