VERILATOR ?= verilator
BUILD_DIR ?= build/nul_core
NUL_DIR := Nul_Cpu

RTL := \
	$(NUL_DIR)/rtl/core/glacier_xt_core.v \
	$(NUL_DIR)/rtl/core/glacier_decode.v \
	$(NUL_DIR)/rtl/nul_rv32_alu.v \
	$(NUL_DIR)/rtl/core/glacier_branch_pred.v \
	$(NUL_DIR)/rtl/nul_core_top.v \
	$(NUL_DIR)/tb/nul_soc.v
TB_CPP := $(NUL_DIR)/tb/nul_tb.cpp
TOP := nul_soc

.PHONY: lint build test clean

lint:
	$(VERILATOR) --lint-only -Wall --top-module $(TOP) $(RTL)

build:
	mkdir -p $(BUILD_DIR)
	$(VERILATOR) --cc --exe --build --trace -Wall \
		--top-module $(TOP) --Mdir $(BUILD_DIR) \
		-CFLAGS "-std=c++17 -O2" $(RTL) $(TB_CPP)

test: build
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/smoke.hex --expect 30 --max-cycles 500
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/handshake.hex --expect 85 --imem-wait 2 --dmem-wait 3 --max-cycles 1000
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/load_use.hex --expect 82 --expect-load-use-stalls 1 --max-cycles 1000
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/store_forward.hex --expect 90 --max-cycles 500
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/illegal_suppression.hex --expect 0 --expect-illegal-count 2 --expect-ebreak-commit --max-cycles 500
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/rv32i_decoder.hex --expect 85 --max-cycles 3000
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/branch_recovery.hex --expect 85 --imem-wait 2 --dmem-wait 1 --max-cycles 3000
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/x0_hardwired.hex --expect 85 --max-cycles 1000

clean:
	rm -rf $(BUILD_DIR)
	rm -f waves.vcd
