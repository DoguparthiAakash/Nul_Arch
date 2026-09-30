#include "Vnul_soc.h"
#include "verilated.h"
#include "verilated_vcd_c.h"

#include <cstdint>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <memory>
#include <string>

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    Verilated::traceEverOn(true);

    uint64_t max_cycles = 100000;
    bool expect_illegal = false;
    for (int i = 1; i < argc; ++i) {
        const std::string arg(argv[i]);
        const std::string prefix = "--max-cycles=";
        if (arg.rfind(prefix, 0) == 0) {
            max_cycles = std::strtoull(arg.c_str() + prefix.size(), nullptr, 0);
        }
        if (arg == "--expect-illegal") {
            expect_illegal = true;
        }
    }

    Vnul_soc top;
    auto trace = std::make_unique<VerilatedVcdC>();
    top.trace(trace.get(), 99);
    trace->open("build/waves.vcd");

    uint64_t time = 0;
    top.clk = 0;
    top.rst_n = 0;
    top.eval();
    trace->dump(time++);
    for (int reset_cycle = 0; reset_cycle < 3; ++reset_cycle) {
        top.clk = 1;
        top.eval();
        trace->dump(time++);
        top.clk = 0;
        top.eval();
        trace->dump(time++);
    }
    top.rst_n = 1;

    uint64_t cycles = 0;
    for (; cycles < max_cycles && !Verilated::gotFinish(); ++cycles) {
        top.clk = 0;
        top.eval();
        trace->dump(time++);

        top.clk = 1;
        top.eval();
        trace->dump(time++);

        if (top.retire_valid) {
            std::cout << "TRACE," << std::hex << std::setfill('0')
                      << std::setw(8) << top.retire_pc << ','
                      << std::setw(8) << top.retire_instr << ','
                      << std::dec << unsigned(top.retire_rd_we) << ','
                      << unsigned(top.retire_rd) << ',' << std::hex
                      << std::setw(8) << top.retire_rd_val << ','
                      << std::dec << unsigned(top.retire_mem_valid) << ','
                      << unsigned(top.retire_mem_write) << ',' << std::hex
                      << std::setw(8) << top.retire_mem_addr << ','
                      << std::setw(8) << top.retire_mem_data << ','
                      << std::hex << unsigned(top.retire_mem_mask) << '\n';
        }

        if (top.illegal_instr) {
            if (expect_illegal) {
                std::cout << "PASS: illegal NUL instruction rejected after " << std::dec
                          << cycles << " cycles\n";
                trace->close();
                top.final();
                return 0;
            }
            std::cerr << "FAIL: illegal NUL instruction after " << std::dec << cycles
                      << " cycles\n";
            trace->close();
            top.final();
            return 1;
        }
        if (top.halted) {
            trace->close();
            top.final();
            if (expect_illegal) {
                std::cerr << "FAIL: expected illegal instruction was not rejected\n";
                return 1;
            }
            if (top.tohost != 1) {
                std::cerr << "FAIL: halted with tohost=0x" << std::hex << top.tohost
                          << " after " << std::dec << cycles << " cycles\n";
                return 1;
            }
            std::cout << "PASS: tohost=1, cycles=" << std::dec << cycles
                      << ", trace=build/waves.vcd\n";
            return 0;
        }
    }

    trace->close();
    top.final();
    std::cerr << "FAIL: cycle timeout after " << std::dec << max_cycles
              << " cycles, tohost=0x" << std::hex << top.tohost << '\n';
    return 1;
}
