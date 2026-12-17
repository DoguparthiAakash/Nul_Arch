#include "Vnul_soc.h"
#include "verilated.h"
#include "verilated_vcd_c.h"

#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
struct Options {
    std::string program = "Nul_Cpu/tb/smoke.hex";
    std::string trace_output = "commit_trace.csv";
    uint32_t expected_tohost = 1;
    uint64_t max_cycles = 10000;
    bool check_tohost = false;
    uint32_t expected_load_use_stalls = 0;
    bool check_load_use_stalls = false;
    uint32_t expected_illegal_count = 0;
    bool expect_ebreak_commit = false;
    uint8_t imem_wait_cycles = 0;
    uint8_t dmem_wait_cycles = 0;
};

Options parse_options(int argc, char** argv) {
    Options options;
    for (int i = 1; i < argc; ++i) {
        const std::string arg = argv[i];
        if (arg == "--program" && i + 1 < argc) {
            options.program = argv[++i];
        } else if (arg == "--trace-out" && i + 1 < argc) {
            options.trace_output = argv[++i];
        } else if (arg == "--expect" && i + 1 < argc) {
            options.expected_tohost = static_cast<uint32_t>(std::stoul(argv[++i], nullptr, 0));
            options.check_tohost = true;
        } else if (arg == "--max-cycles" && i + 1 < argc) {
            options.max_cycles = std::stoull(argv[++i], nullptr, 0);
        } else if (arg == "--imem-wait" && i + 1 < argc) {
            options.imem_wait_cycles = static_cast<uint8_t>(std::stoul(argv[++i], nullptr, 0));
        } else if (arg == "--dmem-wait" && i + 1 < argc) {
            options.dmem_wait_cycles = static_cast<uint8_t>(std::stoul(argv[++i], nullptr, 0));
        } else if (arg == "--expect-load-use-stalls" && i + 1 < argc) {
            options.expected_load_use_stalls = static_cast<uint32_t>(std::stoul(argv[++i], nullptr, 0));
            options.check_load_use_stalls = true;
        } else if (arg == "--expect-illegal-count" && i + 1 < argc) {
            options.expected_illegal_count = static_cast<uint32_t>(std::stoul(argv[++i], nullptr, 0));
        } else if (arg == "--expect-ebreak-commit") {
            options.expect_ebreak_commit = true;
        } else {
            throw std::runtime_error("usage: Vnul_soc [--program FILE] [--trace-out FILE] [--expect VALUE] [--max-cycles N] [--imem-wait N] [--dmem-wait N] [--expect-load-use-stalls N] [--expect-illegal-count N] [--expect-ebreak-commit]");
        }
    }
    return options;
}

std::vector<uint32_t> read_program(const std::string& path) {
    std::ifstream file(path);
    if (!file) throw std::runtime_error("cannot open program: " + path);

    std::vector<uint32_t> words;
    std::string line;
    while (std::getline(file, line)) {
        const auto comment = line.find_first_of("#;");
        if (comment != std::string::npos) line.resize(comment);
        std::istringstream tokens(line);
        std::string token;
        while (tokens >> token) {
            const auto value = std::stoull(token, nullptr, 16);
            if (value > 0xffff'ffffULL) throw std::runtime_error("hex word exceeds 32 bits: " + token);
            words.push_back(static_cast<uint32_t>(value));
        }
    }
    if (words.empty()) throw std::runtime_error("program contains no words: " + path);
    return words;
}

void half_cycle(Vnul_soc* top, VerilatedVcdC* trace, uint64_t& time) {
    top->clk = 0;
    top->eval();
    trace->dump(time++);
    top->clk = 1;
    top->eval();
    trace->dump(time++);
}

void write_commit(const Vnul_soc* top, uint64_t cycle, std::ofstream& output,
                  uint64_t& count, bool& ebreak_commit_seen) {
    if (!top->commit_valid_o) return;
    if (top->commit_instr_o == 0x00100073) ebreak_commit_seen = true;
    output << cycle << ",0x" << std::hex << std::setw(8) << std::setfill('0') << top->commit_pc_o
           << ",0x" << std::setw(8) << top->commit_instr_o
           << "," << std::dec << static_cast<unsigned>(top->commit_rd_o)
           << ",0x" << std::hex << std::setw(8) << top->commit_rd_val_o
           << "," << std::dec << static_cast<unsigned>(top->commit_reg_write_o)
           << "," << static_cast<unsigned>(top->commit_mem_valid_o)
           << "," << static_cast<unsigned>(top->commit_mem_write_o)
           << "," << static_cast<unsigned>(top->commit_mem_be_o)
           << ",0x" << std::hex << std::setw(8) << top->commit_mem_addr_o
           << ",0x" << std::setw(8) << top->commit_mem_data_o << std::dec << '\n';
    ++count;
}
}  // namespace

int main(int argc, char** argv) {
    Verilated::commandArgs(argc, argv);
    Verilated::traceEverOn(true);

    try {
        const Options options = parse_options(argc, argv);
        const auto program = read_program(options.program);
        std::ofstream commit_trace(options.trace_output);
        if (!commit_trace) throw std::runtime_error("cannot open commit trace: " + options.trace_output);
        commit_trace << "cycle,pc,instr,rd,rd_val,reg_write,mem_valid,mem_write,mem_be,mem_addr,mem_data\n";
        auto* top = new Vnul_soc;
        auto* trace = new VerilatedVcdC;
        top->trace(trace, 99);
        trace->open("waves.vcd");

        uint64_t sim_time = 0;
        top->clk = 0;
        top->rst_n = 0;
        top->loader_we_i = 0;
        top->loader_addr_i = 0;
        top->loader_data_i = 0;
        top->imem_wait_cycles_i = options.imem_wait_cycles;
        top->dmem_wait_cycles_i = options.dmem_wait_cycles;
        top->eval();

        for (uint32_t i = 0; i < program.size(); ++i) {
            top->loader_we_i = 1;
            top->loader_addr_i = i;
            top->loader_data_i = program[i];
            half_cycle(top, trace, sim_time);
        }
        top->loader_we_i = 0;
        half_cycle(top, trace, sim_time);
        half_cycle(top, trace, sim_time);

        top->rst_n = 1;
        half_cycle(top, trace, sim_time);

        bool stopped = false;
        uint64_t cycles = 0;
        uint64_t commit_count = 0;
        uint32_t illegal_count = 0;
        bool ebreak_commit_seen = false;
        for (; cycles < options.max_cycles; ++cycles) {
            half_cycle(top, trace, sim_time);
            write_commit(top, cycles + 1, commit_trace, commit_count, ebreak_commit_seen);
            if (top->illegal_instr_o) ++illegal_count;
            if (top->halted_o || top->tohost_o != 0) {
                stopped = true;
                ++cycles;
                break;
            }
        }

        std::cout << "program=" << options.program << " cycles=" << cycles
                  << " imem_wait=" << static_cast<unsigned>(options.imem_wait_cycles)
                  << " dmem_wait=" << static_cast<unsigned>(options.dmem_wait_cycles)
                  << " halted=" << static_cast<unsigned>(top->halted_o)
                  << " load_use_stalls=" << top->load_use_stall_count_o
                  << " illegal_instr_count=" << illegal_count
                  << " commits=" << commit_count
                  << " ebreak_commit=" << static_cast<unsigned>(ebreak_commit_seen)
                  << " commit_trace=" << options.trace_output
                  << " tohost=0x" << std::hex << std::setw(8) << std::setfill('0')
                  << top->tohost_o << std::dec << '\n';

        const uint32_t expected_tohost = options.check_tohost ? options.expected_tohost : 1;
        const bool tohost_passed = stopped &&
            ((options.check_tohost && top->tohost_o == expected_tohost) ||
             (!options.check_tohost && (top->tohost_o != 0 || top->halted_o)));
        const bool hazard_count_passed = !options.check_load_use_stalls ||
            top->load_use_stall_count_o == options.expected_load_use_stalls;
        const bool illegal_count_passed = illegal_count == options.expected_illegal_count;
        const bool ebreak_passed = !options.expect_ebreak_commit || ebreak_commit_seen;
        const bool passed = tohost_passed && hazard_count_passed && illegal_count_passed && ebreak_passed;
        if (passed && top->tohost_o != 0) {
            std::cout << "PASS expected tohost=0x" << std::hex << options.expected_tohost << std::dec << '\n';
        } else if (passed) {
            std::cout << "PASS stopped on EBREAK\n";
        } else {
            std::cerr << "FAIL expected tohost=0x" << std::hex << expected_tohost
                      << " actual=0x" << top->tohost_o << std::dec
                      << (stopped ? " (stopped with unexpected value)" : " (timeout)");
            if (!hazard_count_passed)
                std::cerr << " expected_load_use_stalls=" << options.expected_load_use_stalls;
            if (!illegal_count_passed)
                std::cerr << " expected_illegal_instr_count=" << options.expected_illegal_count
                          << " actual_illegal_instr_count=" << illegal_count;
            if (!ebreak_passed) std::cerr << " expected committed EBREAK";
            std::cerr << '\n';
        }

        top->final();
        commit_trace.close();
        trace->close();
        delete trace;
        delete top;
        return passed ? 0 : 1;
    } catch (const std::exception& error) {
        std::cerr << "ERROR: " << error.what() << '\n';
        return 2;
    }
}
