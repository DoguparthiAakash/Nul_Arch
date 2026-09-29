VERILATOR ?= verilator
PYTHON ?= python3
BUILD_DIR ?= build/nul_core
NUL_DIR := Nul_Cpu
PROGRAM ?= $(NUL_DIR)/tb/rv32i_decoder.hex

RTL := \
	$(NUL_DIR)/rtl/core/glacier_xt_core.v \
	$(NUL_DIR)/rtl/core/glacier_decode.v \
	$(NUL_DIR)/rtl/nul_rv32_alu.v \
	$(NUL_DIR)/rtl/core/glacier_branch_pred.v \
	$(NUL_DIR)/rtl/nul_core_top.v \
	$(NUL_DIR)/tb/nul_soc.v
TB_CPP := $(NUL_DIR)/tb/nul_tb.cpp
TOP := nul_soc

.PHONY: lint build test compare clean

lint:
	$(VERILATOR) --lint-only -Wall --top-module $(TOP) $(RTL)

build:
	mkdir -p $(BUILD_DIR)
	$(VERILATOR) --cc --exe --build --trace -Wall \
		--top-module $(TOP) --Mdir $(BUILD_DIR) \
		-CFLAGS "-std=c++17 -O2" $(RTL) $(TB_CPP)

test: build
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/smoke.hex --expect 30 --max-cycles 500
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/smoke.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_smoke.csv
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/handshake.hex --expect 85 --imem-wait 2 --dmem-wait 3 --max-cycles 1000
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/handshake.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_handshake.csv
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/load_use.hex --expect 82 --expect-load-use-stalls 1 --max-cycles 1000
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/load_use.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_load_use.csv
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/store_forward.hex --expect 90 --max-cycles 500
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/store_forward.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_store_forward.csv
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/illegal_suppression.hex --expect 0 --expect-illegal-count 2 --expect-ebreak-commit --max-cycles 500
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/illegal_suppression.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_illegal.csv
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/rv32i_decoder.hex --expect 85 --max-cycles 3000
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/rv32i_decoder.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_rv32i.csv
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/branch_recovery.hex --expect 85 --imem-wait 2 --dmem-wait 1 --max-cycles 3000
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/branch_recovery.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_branch.csv
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/wrongpath_illegal.hex --expect 85 --expect-illegal-count 0 --max-cycles 500
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/wrongpath_illegal.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_wrongpath_illegal.csv
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/large_memory.hex --expect 85 --max-cycles 500
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/large_memory.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_large_memory.csv
	./$(BUILD_DIR)/V$(TOP) --program $(NUL_DIR)/tb/x0_hardwired.hex --expect 85 --max-cycles 1000
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(NUL_DIR)/tb/x0_hardwired.hex --rtl-trace commit_trace.csv --iss-trace $(BUILD_DIR)/iss_x0.csv

compare: build
	./$(BUILD_DIR)/V$(TOP) --program $(PROGRAM) --trace-out $(BUILD_DIR)/rtl_commit.csv --max-cycles 100000
	$(PYTHON) $(NUL_DIR)/tb/rv32i_iss.py --program $(PROGRAM) --rtl-trace $(BUILD_DIR)/rtl_commit.csv --iss-trace $(BUILD_DIR)/iss_commit.csv

clean:
	rm -rf $(BUILD_DIR)
	rm -f waves.vcd
	rm -f commit_trace.csv
