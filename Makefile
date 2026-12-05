SHELL := /bin/bash
VERILATOR ?= $(if $(wildcard $(HOME)/.local/codex-tools/verilator/usr/bin/verilator),$(HOME)/.local/codex-tools/verilator/usr/bin/verilator,verilator)
PYTHON ?= python3
BUILD_DIR := build/nul_obj
BUILD_DIR_V1 := build/nul_obj_v1
PROGRAM_HEX := build/nul_smoke.hex
ILLEGAL_HEX := build/nul_illegal.hex
V1_HEX := build/nul_smoke_v1.hex
BENCH_HEX := build/nul_bench_alu.hex
QEMU_DIR := Nul_Cpu/qemu-upstream
QEMU_BIN := $(QEMU_DIR)/build/qemu-system-nul32
RTL := Nul_Cpu/rtl/nul_core_top.v
SOC := Nul_Cpu/tb/nul_soc.v
RTL_V1 := Nul_Cpu/rtl/nul_core_v1.v Nul_Cpu/rtl/nul_decode_map.v
SOC_V1 := Nul_Cpu/tb/nul_soc_v1.v
HARNESS := Nul_Cpu/tb/nul_harness.cpp

.PHONY: all lint lint-v1 build build-v1 test test-v1 test-all compare clean assemble qemu-test models-test models-test-win models-sweep
MODELS_PYTHON ?= $(shell command -v python3 2>/dev/null || command -v python)
MODELS_PYTHON_WIN ?= python

all: test-all

assemble: $(PROGRAM_HEX) $(V1_HEX) $(BENCH_HEX)

$(PROGRAM_HEX): Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/smoke.nul
	mkdir -p build
	$(PYTHON) Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/smoke.nul $@

$(ILLEGAL_HEX): Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/illegal.nul
	mkdir -p build
	$(PYTHON) Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/illegal.nul $@

$(V1_HEX): Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/smoke_v1.nul
	mkdir -p build
	$(PYTHON) Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/smoke_v1.nul $@

$(BENCH_HEX): Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/bench_alu.nul
	mkdir -p build
	$(PYTHON) Nul_Cpu/tb/nul_asm.py Nul_Cpu/tb/programs/bench_alu.nul $@

lint:
	$(VERILATOR) --lint-only -Wall --top-module nul_soc $(RTL) $(SOC)

lint-v1:
	$(VERILATOR) --lint-only -Wall --top-module nul_soc $(RTL_V1) $(SOC_V1)

build: $(PROGRAM_HEX) $(ILLEGAL_HEX)
	$(VERILATOR) --cc --exe --build --trace -Wall --top-module nul_soc \
		--Mdir $(BUILD_DIR) $(RTL) $(SOC) $(HARNESS)

build-v1: $(V1_HEX) $(PROGRAM_HEX) $(ILLEGAL_HEX)
	$(VERILATOR) --cc --exe --build --trace -Wall --top-module nul_soc \
		--Mdir $(BUILD_DIR_V1) $(RTL_V1) $(SOC_V1) $(HARNESS)

test: build
	set -o pipefail && $(BUILD_DIR)/Vnul_soc +program=$(PROGRAM_HEX) | tee build/nul_rtl_trace.csv
	$(PYTHON) Nul_Cpu/tb/nul_iss.py Nul_Cpu/tb/programs/smoke.nul build/nul_rtl_trace.csv
	set -o pipefail && $(BUILD_DIR)/Vnul_soc +program=$(ILLEGAL_HEX) --expect-illegal | tee build/nul_illegal_trace.csv

test-v1: build-v1
	set -o pipefail && $(BUILD_DIR_V1)/Vnul_soc +program=$(V1_HEX) | tee build/nul_v1_trace.csv
	$(PYTHON) Nul_Cpu/tb/nul_iss.py Nul_Cpu/tb/programs/smoke_v1.nul build/nul_v1_trace.csv
	set -o pipefail && $(BUILD_DIR_V1)/Vnul_soc +program=$(PROGRAM_HEX) | tee build/nul_v1_v0_trace.csv
	$(PYTHON) Nul_Cpu/tb/nul_iss.py Nul_Cpu/tb/programs/smoke.nul build/nul_v1_v0_trace.csv
	set -o pipefail && $(BUILD_DIR_V1)/Vnul_soc +program=$(ILLEGAL_HEX) --expect-illegal | tee build/nul_v1_illegal_trace.csv

test-all: test test-v1

compare: build build-v1 $(BENCH_HEX)
	$(PYTHON) Nul_Cpu/tb/compare_cycles.py \
		--v0 $(BUILD_DIR)/Vnul_soc --v1 $(BUILD_DIR_V1)/Vnul_soc \
		--program $(PROGRAM_HEX)
	$(PYTHON) Nul_Cpu/tb/compare_cycles.py \
		--v0 $(BUILD_DIR)/Vnul_soc --v1 $(BUILD_DIR_V1)/Vnul_soc \
		--program $(BENCH_HEX)

$(QEMU_BIN):
	cd $(QEMU_DIR) && ninja -C build qemu-system-nul32

qemu-test: $(QEMU_BIN)
	$(PYTHON) Nul_Cpu/tb/qemu_smoke.py --qemu $(QEMU_BIN)

models-test:
	$(MODELS_PYTHON) -m unittest discover -s models -p "test_*.py" -v

# Windows host without WSL or python3. Requires `make` on PATH.
models-test-win:
	$(MODELS_PYTHON_WIN) -m unittest discover -s models -p "test_*.py" -v

models-sweep:
	$(MODELS_PYTHON) -m models.nulp.sweep

clean:
	rm -rf $(BUILD_DIR) $(BUILD_DIR_V1) build/nul_smoke.hex build/nul_illegal.hex \
		build/nul_smoke_v1.hex build/nul_bench_alu.hex \
		build/nul_rtl_trace.csv build/nul_illegal_trace.csv \
		build/nul_v1_trace.csv build/nul_v1_v0_trace.csv \
		build/nul_v1_illegal_trace.csv build/waves.vcd
