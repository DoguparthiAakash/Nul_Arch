/*
 * Module: glacier_gisc_decoder
 * Description: GISC (Glacier Instruction Set Computing) Decoder
 *              Supports variable-length CISC instructions (16/32/48/64-bit)
 *              Decodes complex instructions into micro-ops.
 *              v2: Added Post-Quantum Crypto (PQC) instruction range 0xC0-0xCF
 *                  NTT, INTT, POLY.MUL, KYBER.ENC, KYBER.DEC, NTRU.ENC, NTRU.DEC
 *                  These feed the dedicated nul_pqc_unit for lattice arithmetic.
module glacier_gisc_decoder (
    input  wire        clk,
    input  wire        rst_n,
    
    // Instruction Input (up to 64-bit)
    input  wire [63:0] instr_i,
    input  wire        instr_valid_i,
    
    // Decoded Outputs
    output reg         valid_o,
    output reg [7:0]   opcode_o,
    output reg [4:0]   rd_o,
    output reg [4:0]   rs1_o,
    output reg [4:0]   rs2_o,
    output reg [4:0]   rs3_o,        // Third source for FMA/etc
    output reg [31:0]  imm_o,
    output reg [1:0]   instr_len_o,  // 0=16, 1=32, 2=48, 3=64 bits
    
    // Control Signals
    output reg         uses_memory_o,
    output reg         uses_vector_o,
    output reg         uses_matrix_o,
    output reg         uses_crypto_o,
    output reg         uses_string_o,
    output reg         is_branch_o,
    output reg         is_system_o,
    output reg [3:0]   alu_op_o,
    output reg [2:0]   exec_unit_o,  // 0=ALU, 1=FPU, 2=VEC, 3=MAT, 4=CRYPTO, 5=MEM, 6=SYS
    
    // Micro-op generation
    output reg [2:0]   num_uops_o,   // Number of micro-ops generated
    output reg         complex_op_o,  // Needs micro-op sequencer

    // Post-Quantum Crypto dispatch
    output reg         is_pqc_op_o,  // 1 = dispatch to nul_pqc_unit
    output reg [3:0]   pqc_op_o      // PQC sub-opcode (NTT=0, INTT=1, POLY_MUL=2, etc.)
);

    // GISC Opcode Categories
    localparam [7:0] OP_AI_BASE     = 8'h00;  // 0x00-0x1F: AI/ML
    localparam [7:0] OP_CRYPTO_BASE = 8'h20;  // 0x20-0x3F: Crypto
    localparam [7:0] OP_STRING_BASE = 8'h40;  // 0x40-0x5F: String/Mem
    localparam [7:0] OP_MATH_BASE   = 8'h60;  // 0x60-0x7F: Math
    localparam [7:0] OP_SYSTEM_BASE = 8'h80;  // 0x80-0x9F: System
    localparam [7:0] OP_GRAPH_BASE  = 8'hA0;  // 0xA0-0xBF: Graphics
    localparam [7:0] OP_PQC_BASE    = 8'hC0;  // 0xC0-0xCF: Post-Quantum Crypto (NEW)
    localparam [7:0] OP_RV_BASE     = 8'hD0;  // 0xD0-0xFF: RISC-V compat

    // Post-Quantum Crypto Opcodes (0xC0–0xCF)
    localparam [7:0] OP_NTT         = 8'hC0;  // Number Theoretic Transform
    localparam [7:0] OP_INTT        = 8'hC1;  // Inverse NTT
    localparam [7:0] OP_POLY_MUL    = 8'hC2;  // Polynomial multiply-accumulate (ring)
    localparam [7:0] OP_KYBER_ENC   = 8'hC3;  // Kyber KEM encapsulate
    localparam [7:0] OP_KYBER_DEC   = 8'hC4;  // Kyber KEM decapsulate
    localparam [7:0] OP_NTRU_ENC    = 8'hC5;  // NTRU encapsulate
    localparam [7:0] OP_NTRU_DEC    = 8'hC6;  // NTRU decapsulate
    localparam [7:0] OP_DILITHIUM   = 8'hC7;  // Dilithium signing
    localparam [7:0] OP_FALCON      = 8'hC8;  // Falcon signature verify

    // PQC sub-op codes (used by nul_pqc_unit)
    localparam [3:0] PQC_NTT        = 4'd0;
    localparam [3:0] PQC_INTT       = 4'd1;
    localparam [3:0] PQC_POLY_MUL   = 4'd2;
    localparam [3:0] PQC_KYBER_ENC  = 4'd3;
    localparam [3:0] PQC_KYBER_DEC  = 4'd4;
    localparam [3:0] PQC_NTRU_ENC   = 4'd5;
    localparam [3:0] PQC_NTRU_DEC   = 4'd6;
    localparam [3:0] PQC_DILITHIUM  = 4'd7;
    localparam [3:0] PQC_FALCON     = 4'd8;
    
    // AI/ML Opcodes
    localparam [7:0] OP_VMACC     = 8'h00;
    localparam [7:0] OP_MATMUL    = 8'h01;
    localparam [7:0] OP_SOFTMAX   = 8'h02;
    localparam [7:0] OP_RELU      = 8'h03;
    localparam [7:0] OP_GELU      = 8'h04;
    localparam [7:0] OP_LAYERNORM = 8'h05;
    localparam [7:0] OP_ATTENTION = 8'h06;
    localparam [7:0] OP_CONV2D    = 8'h07;
    localparam [7:0] OP_POOL      = 8'h08;
    localparam [7:0] OP_QUANTIZE  = 8'h09;
    localparam [7:0] OP_TRANSPOSE = 8'h0B;
    localparam [7:0] OP_REDUCE    = 8'h0C;
    localparam [7:0] OP_GATHER    = 8'h0E;
    localparam [7:0] OP_EMBEDDING = 8'h0F;
    
    // Crypto Opcodes
    localparam [7:0] OP_AES_ENC   = 8'h20;
    localparam [7:0] OP_AES_DEC   = 8'h21;
    localparam [7:0] OP_SHA256    = 8'h23;
    localparam [7:0] OP_SHA512    = 8'h24;
    localparam [7:0] OP_CHACHA20  = 8'h27;
    localparam [7:0] OP_CRC32     = 8'h2C;
    
    // String Opcodes
    localparam [7:0] OP_STRCMP    = 8'h40;
    localparam [7:0] OP_STRCPY    = 8'h41;
    localparam [7:0] OP_STRLEN    = 8'h42;
    localparam [7:0] OP_MEMCPY    = 8'h46;
    localparam [7:0] OP_MEMSET    = 8'h47;
    localparam [7:0] OP_MEMCMP    = 8'h48;
    
    // Math Opcodes
    localparam [7:0] OP_FSIN      = 8'h60;
    localparam [7:0] OP_FCOS      = 8'h61;
    localparam [7:0] OP_FEXP      = 8'h63;
    localparam [7:0] OP_FLOG      = 8'h64;
    localparam [7:0] OP_FSQRT     = 8'h67;
    localparam [7:0] OP_FFT       = 8'h6F;
    
    // System Opcodes
    localparam [7:0] OP_CTXSAVE   = 8'h80;
    localparam [7:0] OP_CTXREST   = 8'h81;
    localparam [7:0] OP_PREFETCH  = 8'h84;
    localparam [7:0] OP_MFENCE    = 8'h85;
    localparam [7:0] OP_CAS       = 8'h88;
    localparam [7:0] OP_SYSCALL   = 8'h8D;
    localparam [7:0] OP_HLT       = 8'h8F;
    
    // Execution Units
    localparam [2:0] EU_ALU    = 3'd0;
    localparam [2:0] EU_FPU    = 3'd1;
    localparam [2:0] EU_VEC    = 3'd2;
    localparam [2:0] EU_MAT    = 3'd3;
    localparam [2:0] EU_CRYPTO = 3'd4;
    localparam [2:0] EU_MEM    = 3'd5;
    localparam [2:0] EU_SYS    = 3'd6;
    localparam [2:0] EU_PQC    = 3'd7;   // Post-Quantum Crypto unit
    
    // STE (Scalable Tensor Extensions) Opcodes
    localparam [7:0] OP_VSETVL    = 8'hE0;
    localparam [7:0] OP_VLD       = 8'hE1;
    localparam [7:0] OP_VST       = 8'hE2;
    localparam [7:0] OP_VADD      = 8'hE3;
    localparam [7:0] OP_VMUL      = 8'hE4;
    localparam [7:0] OP_VMAC      = 8'hE5;
    localparam [7:0] OP_VPRED     = 8'hE6;
    
    // Detect instruction length from opcode prefix
    wire [1:0] prefix = instr_i[1:0];
    wire is_16bit  = (prefix == 2'b00);
    wire is_32bit  = (prefix == 2'b01);
    wire is_48bit  = (prefix == 2'b10);
    wire is_64bit  = (prefix == 2'b11);
    
    // Extract opcode based on format
    wire [7:0] opcode_16 = instr_i[15:8];
    wire [7:0] opcode_32 = instr_i[31:24];
    wire [7:0] opcode_48 = instr_i[47:40];
    wire [7:0] opcode_64 = instr_i[63:56];
    
    wire [7:0] opcode = is_16bit ? opcode_16 :
                        is_32bit ? opcode_32 :
                        is_48bit ? opcode_48 :
                        opcode_64;
    
    // Decode logic
    always @(*) begin
        // Defaults
        valid_o       = instr_valid_i;
        opcode_o      = opcode;
        rd_o          = 5'd0;
        rs1_o         = 5'd0;
        rs2_o         = 5'd0;
        rs3_o         = 5'd0;
        imm_o         = 32'd0;
        instr_len_o   = {is_64bit | is_48bit, is_64bit | is_32bit};
        uses_memory_o = 0;
        uses_vector_o = 0;
        uses_matrix_o = 0;
        uses_crypto_o = 0;
        uses_string_o = 0;
        is_branch_o   = 0;
        is_system_o   = 0;
        alu_op_o      = 4'd0;
        exec_unit_o   = EU_ALU;
        num_uops_o    = 3'd1;
        complex_op_o  = 0;
        is_pqc_op_o   = 0;
        pqc_op_o      = 4'd0;
        
        // Decode based on opcode category
        casez (opcode)
            // AI/ML Instructions (complex, multi-uop)
            8'h0?: begin
                uses_vector_o = 1;
                exec_unit_o   = (opcode == OP_MATMUL || opcode == OP_ATTENTION) ? EU_MAT : EU_VEC;
                uses_matrix_o = (opcode == OP_MATMUL || opcode == OP_ATTENTION);
                complex_op_o  = 1;
                num_uops_o    = (opcode == OP_ATTENTION) ? 3'd4 : 
                                (opcode == OP_MATMUL) ? 3'd3 : 3'd2;
                // 32-bit format: [31:24]=op, [23:19]=vd, [18:14]=vs1, [13:9]=vs2, [8:4]=vs3
                rd_o  = instr_i[23:19];
                rs1_o = instr_i[18:14];
                rs2_o = instr_i[13:9];
                rs3_o = instr_i[8:4];
            end
            
            // Crypto Instructions
            8'h2?: begin
                uses_crypto_o = 1;
                exec_unit_o   = EU_CRYPTO;
                complex_op_o  = (opcode == OP_SHA256 || opcode == OP_SHA512);
                num_uops_o    = (opcode == OP_SHA256) ? 3'd4 : 
                                (opcode == OP_AES_ENC) ? 3'd1 : 3'd2;
                rd_o  = instr_i[23:19];
                rs1_o = instr_i[18:14];
                rs2_o = instr_i[13:9];
            end
            
            // String/Memory Instructions
            8'h4?: begin
                uses_memory_o = 1;
                uses_string_o = 1;
                exec_unit_o   = EU_MEM;
                complex_op_o  = 1;  // All string ops are multi-cycle
                num_uops_o    = (opcode == OP_MEMCPY || opcode == OP_STRCMP) ? 3'd4 : 3'd2;
                rd_o  = instr_i[23:19];
                rs1_o = instr_i[18:14];
                rs2_o = instr_i[13:9];
                // For 48/64-bit, extract displacement/count
                if (is_48bit)
                    imm_o = {16'h0, instr_i[15:0]};
                else if (is_64bit)
                    imm_o = instr_i[31:0];
            end
            
            // Math Instructions
            8'h6?: begin
                exec_unit_o = EU_FPU;
                complex_op_o = (opcode == OP_FSIN || opcode == OP_FCOS || 
                               opcode == OP_FEXP || opcode == OP_FFT);
                num_uops_o = (opcode == OP_FFT) ? 3'd6 : 
                             (opcode == OP_FSIN) ? 3'd3 : 3'd1;
                rd_o  = instr_i[23:19];
                rs1_o = instr_i[18:14];
                rs2_o = (opcode == OP_FFT) ? instr_i[13:9] : 5'd0;
            end
            
            // System Instructions
            8'h8?: begin
                is_system_o = 1;
                exec_unit_o = EU_SYS;
                complex_op_o = (opcode == OP_CTXSAVE || opcode == OP_CTXREST);
                num_uops_o = (opcode == OP_CTXSAVE) ? 3'd8 : 
                             (opcode == OP_SYSCALL) ? 3'd2 : 3'd1;
                rd_o = instr_i[23:19];
                rs1_o = instr_i[18:14];
            end
            
            // Graphics/DSP Instructions
            8'hA?: begin
                uses_vector_o = 1;
                exec_unit_o = EU_VEC;
                complex_op_o = 1;
                num_uops_o = 3'd2;
                rd_o = instr_i[23:19];
                rs1_o = instr_i[18:14];
                rs2_o = instr_i[13:9];
            end
            
            // Post-Quantum Crypto Instructions (0xC0-0xCF) — NEW
            8'hC?: begin
                is_pqc_op_o   = 1;
                uses_crypto_o = 1;
                exec_unit_o   = EU_PQC;
                complex_op_o  = 1;
                rd_o  = instr_i[23:19];
                rs1_o = instr_i[18:14];  // input polynomial / key pointer
                rs2_o = instr_i[13:9];   // second operand
                case (opcode)
                    OP_NTT:       begin pqc_op_o = PQC_NTT;       num_uops_o = 3'd4; end
                    OP_INTT:      begin pqc_op_o = PQC_INTT;      num_uops_o = 3'd4; end
                    OP_POLY_MUL:  begin pqc_op_o = PQC_POLY_MUL;  num_uops_o = 3'd3; end
                    OP_KYBER_ENC: begin pqc_op_o = PQC_KYBER_ENC; num_uops_o = 3'd7; end
                    OP_KYBER_DEC: begin pqc_op_o = PQC_KYBER_DEC; num_uops_o = 3'd7; end
                    OP_NTRU_ENC:  begin pqc_op_o = PQC_NTRU_ENC;  num_uops_o = 3'd6; end
                    OP_NTRU_DEC:  begin pqc_op_o = PQC_NTRU_DEC;  num_uops_o = 3'd6; end
                    OP_DILITHIUM: begin pqc_op_o = PQC_DILITHIUM; num_uops_o = 3'd7; end
                    OP_FALCON:    begin pqc_op_o = PQC_FALCON;    num_uops_o = 3'd5; end
                    default:      begin pqc_op_o = 4'd0;          num_uops_o = 3'd1; end
                endcase
            end

            // Scalable Tensor Extensions (0xE0-0xEF) — NEW
            8'hE?: begin
                uses_vector_o = 1;
                exec_unit_o   = EU_VEC;
                complex_op_o  = (opcode == OP_VSETVL); // Needs to update CSR state
                num_uops_o    = (opcode == OP_VSETVL) ? 3'd3 : 3'd1;
                
                rd_o  = instr_i[23:19];
                rs1_o = instr_i[18:14];
                rs2_o = instr_i[13:9];
                
                if (opcode == OP_VLD || opcode == OP_VST) begin
                    uses_memory_o = 1;
                    exec_unit_o   = EU_MEM;
                end
            end

            // RISC-V Compatible (passthrough to base decoder) — moved to 0xD0+
            8'hD?: begin
                exec_unit_o = EU_ALU;
                complex_op_o = 0;
                num_uops_o = 3'd1;
                // Standard RV32I format
                rd_o = instr_i[11:7];
                rs1_o = instr_i[19:15];
                rs2_o = instr_i[24:20];
            end
            
            default: begin
                valid_o = 0;
            end
        endcase
    end
    
    // Debug output
    always @(posedge clk) begin
        if (rst_n && instr_valid_i && valid_o) begin
            $display("[GISC] Decode: op=%h rd=%0d rs1=%0d rs2=%0d EU=%0d uops=%0d", 
                     opcode_o, rd_o, rs1_o, rs2_o, exec_unit_o, num_uops_o);
        end
    end

endmodule
