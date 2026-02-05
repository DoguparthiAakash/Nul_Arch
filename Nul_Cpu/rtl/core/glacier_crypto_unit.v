/*
 * Module: glacier_crypto_unit
 * Description: Hardware Cryptography Execution Unit for GISC
 *              Implements AES, SHA-256, SHA-512, ChaCha20, CRC32
 */
module glacier_crypto_unit (
    input  wire        clk,
    input  wire        rst_n,
    
    // Operation Interface
    input  wire        op_valid_i,
    input  wire [7:0]  op_code_i,
    input  wire [127:0] data_in_i,
    input  wire [127:0] key_in_i,
    output reg  [127:0] data_out_o,
    output reg         done_o,
    output reg         busy_o
);

    // Operation Codes
    localparam OP_AES_ENC = 8'h20;
    localparam OP_AES_DEC = 8'h21;
    localparam OP_SHA256  = 8'h23;
    localparam OP_SHA512  = 8'h24;
    localparam OP_CHACHA  = 8'h27;
    localparam OP_CRC32   = 8'h2C;
    
    // State Machine
    localparam IDLE = 3'd0, AES_ROUND = 3'd1, SHA_COMP = 3'd2, 
               CHACHA_QR = 3'd3, CRC_CALC = 3'd4, DONE = 3'd5;
    reg [2:0] state;
    reg [3:0] round_cnt;
    
    // AES S-Box (simplified - real impl would use full 256-byte table)
    function [7:0] sbox;
        input [7:0] in;
        begin
            // Simplified SubBytes transformation
            sbox = in ^ {in[6:0], in[7]} ^ {in[5:0], in[7:6]} ^ 8'h63;
        end
    endfunction
    
    // AES SubBytes layer
    function [127:0] sub_bytes;
        input [127:0] state;
        integer i;
        begin
            for (i = 0; i < 16; i = i + 1)
                sub_bytes[i*8 +: 8] = sbox(state[i*8 +: 8]);
        end
    endfunction
    
    // AES ShiftRows
    function [127:0] shift_rows;
        input [127:0] state;
        begin
            shift_rows = {
                state[127:120], state[87:80],   state[47:40],   state[7:0],
                state[95:88],   state[55:48],   state[15:8],    state[103:96],
                state[63:56],   state[23:16],   state[111:104], state[71:64],
                state[31:24],   state[119:112], state[79:72],   state[39:32]
            };
        end
    endfunction
    
    // AES AddRoundKey
    function [127:0] add_round_key;
        input [127:0] state;
        input [127:0] key;
        begin
            add_round_key = state ^ key;
        end
    endfunction
    
    // ChaCha20 quarter round
    function [127:0] quarter_round;
        input [127:0] state;
        reg [31:0] a, b, c, d;
        begin
            a = state[31:0];
            b = state[63:32];
            c = state[95:64];
            d = state[127:96];
            
            a = a + b; d = d ^ a; d = {d[15:0], d[31:16]};
            c = c + d; b = b ^ c; b = {b[19:0], b[31:20]};
            a = a + b; d = d ^ a; d = {d[23:0], d[31:24]};
            c = c + d; b = b ^ c; b = {b[24:0], b[31:25]};
            
            quarter_round = {d, c, b, a};
        end
    endfunction
    
    // CRC32 lookup (simplified)
    function [31:0] crc32_byte;
        input [31:0] crc;
        input [7:0] data_byte;
        reg [31:0] tmp;
        begin
            tmp = crc ^ {24'h0, data_byte};
            crc32_byte = tmp[31:8] ^ (tmp[0] ? 32'hEDB88320 : 32'h0);
        end
    endfunction
    
    // Working registers
    reg [127:0] work_state;
    reg [127:0] work_key;
    reg [31:0]  crc_reg;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
            done_o <= 0;
            busy_o <= 0;
            data_out_o <= 128'h0;
            round_cnt <= 0;
        end else begin
            done_o <= 0;
            
            case (state)
                IDLE: begin
                    if (op_valid_i) begin
                        busy_o <= 1;
                        work_state <= data_in_i;
                        work_key <= key_in_i;
                        round_cnt <= 0;
                        
                        case (op_code_i)
                            OP_AES_ENC, OP_AES_DEC: state <= AES_ROUND;
                            OP_SHA256, OP_SHA512:   state <= SHA_COMP;
                            OP_CHACHA:              state <= CHACHA_QR;
                            OP_CRC32: begin
                                state <= CRC_CALC;
                                crc_reg <= 32'hFFFFFFFF;
                            end
                            default: state <= DONE;
                        endcase
                    end
                end
                
                AES_ROUND: begin
                    // Single AES round
                    work_state <= sub_bytes(work_state);
                    work_state <= shift_rows(work_state);
                    work_state <= add_round_key(work_state, work_key);
                    round_cnt <= round_cnt + 1;
                    
                    if (round_cnt == 9) begin  // 10 rounds for AES-128
                        state <= DONE;
                    end
                end
                
                SHA_COMP: begin
                    // SHA compression (simplified)
                    work_state <= work_state ^ work_key ^ 
                                  {work_state[95:0], work_state[127:96]};
                    round_cnt <= round_cnt + 1;
                    
                    if (round_cnt == 63) begin  // 64 rounds
                        state <= DONE;
                    end
                end
                
                CHACHA_QR: begin
                    work_state <= quarter_round(work_state);
                    round_cnt <= round_cnt + 1;
                    
                    if (round_cnt == 19) begin  // 20 rounds
                        state <= DONE;
                    end
                end
                
                CRC_CALC: begin
                    // Process 16 bytes
                    crc_reg <= crc32_byte(crc_reg, work_state[7:0]);
                    work_state <= {8'h0, work_state[127:8]};
                    round_cnt <= round_cnt + 1;
                    
                    if (round_cnt == 15) begin
                        work_state <= {96'h0, ~crc_reg};
                        state <= DONE;
                    end
                end
                
                DONE: begin
                    data_out_o <= work_state;
                    done_o <= 1;
                    busy_o <= 0;
                    state <= IDLE;
                    $display("[CRYPTO] Complete: op=%h result=%h", op_code_i, work_state[31:0]);
                end
            endcase
        end
    end

endmodule
