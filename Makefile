SHELL := /bin/bash
VERILATOR ?= $(if $(wildcard $(HOME)/.local/codex-tools/verilator/usr/bin/verilator),$(HOME)/.local/codex-tools/verilator/usr/bin/verilator,verilator)
PYTHON ?= python3
BUILD_DIR := build/nul_obj
PROGRAM_HEX := build/nul_smoke.hex
ILLEGAL_HEX := build/nul_illegal.hex
QEMU_DIR := Nul_Cpu/qemu-upstream
QEMU_BIN := $(QEMU_DIR)/build/qemu-system-nul32
RTL := Nul_Cpu/rtl/nul_core_top.v
SOC := Nul_Cpu/tb/nul_soc.v
HARNESS := Nul_Cpu/tb/nul_harness.cpp

.PHONY: all lint build test clean assemble qemu-test

all: test

assemble: $(PROGRAM_HEX)

$(PROGRAM_HEX): Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/smoke.nul
	mkdir -p build
	$(PYTHON) Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/smoke.nul $@

$(ILLEGAL_HEX): Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/illegal.nul
	mkdir -p build
	$(PYTHON) Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/illegal.nul $@

lint:
	$(VERILATOR) --lint-only -Wall --top-module nul_soc $(RTL) $(SOC)

build: $(PROGRAM_HEX) $(ILLEGAL_HEX)
	$(VERILATOR) --cc --exe --build --trace -Wall --top-module nul_soc \
		--Mdir $(BUILD_DIR) $(RTL) $(SOC) $(HARNESS)

test: build
	set -o pipefail && $(BUILD_DIR)/Vnul_soc +program=$(PROGRAM_HEX) | tee build/nul_rtl_trace.csv
	$(PYTHON) Nul_Cpu/tb/nul_iss.py Nul_Cpu/tb/programs/smoke.nul build/nul_rtl_trace.csv
	set -o pipefail && $(BUILD_DIR)/Vnul_soc +program=$(ILLEGAL_HEX) --expect-illegal | tee build/nul_illegal_trace.csv

$(QEMU_BIN):
	cd $(QEMU_DIR) && ninja -C build qemu-system-nul32

qemu-test: $(QEMU_BIN)
	$(PYTHON) Nul_Cpu/tb/qemu_smoke.py --qemu $(QEMU_BIN)

clean:
	rm -rf $(BUILD_DIR) build/nul_smoke.hex build/nul_illegal.hex build/nul_rtl_trace.csv build/nul_illegal_trace.csv build/waves.vcd
