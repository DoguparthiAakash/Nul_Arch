/*
 * Module: glacier_vector_unit
 * Description: 512-bit RISC-V Vector Extension (RVV 1.0) Unit
 *              VLEN = 512 bits (matches AVX-512)
 *              4 Vector Execution Pipelines
 */
module glacier_vector_unit #(
    parameter VLEN = 512,           // Vector register width in bits
    parameter NUM_VREGS = 32,       // Number of vector registers (v0-v31)
    parameter NUM_LANES = 16        // 16 x 32-bit lanes = 512 bits
)(
    input  wire        clk,
    input  wire        rst_n,
    
    // Vector Instruction Interface
    input  wire        vop_valid_i,
    input  wire [6:0]  vop_opcode_i,     // Vector opcode
    input  wire [2:0]  vop_funct3_i,     // Vector operation type
    input  wire [5:0]  vop_funct6_i,     // Vector function
    input  wire [4:0]  vop_vd_i,         // Destination vector register
    input  wire [4:0]  vop_vs1_i,        // Source vector register 1
    input  wire [4:0]  vop_vs2_i,        // Source vector register 2
    input  wire [4:0]  vop_rs1_i,        // Scalar source register (from RF)
    input  wire [31:0] vop_rs1_data_i,   // Scalar data
    input  wire        vop_vm_i,         // Vector mask enable
    output wire        vop_ready_o,
    
    // Vector Load/Store Interface
    input  wire        vmem_valid_i,
    input  wire        vmem_we_i,
    input  wire [31:0] vmem_addr_i,
    input  wire [VLEN-1:0] vmem_wdata_i,
    output wire [VLEN-1:0] vmem_rdata_o,
    output wire        vmem_ready_o,
    
    // CSR Interface (vtype, vl, vstart)
    input  wire [31:0] vl_i,             // Vector length
    input  wire [31:0] vtype_i,          // Vector type (SEW, LMUL)
    
    // Result Output
    output wire        vresult_valid_o,
    output wire [4:0]  vresult_vd_o,
    output wire [VLEN-1:0] vresult_data_o
);

    // Vector Register File (32 x 512-bit registers)
    reg [VLEN-1:0] vreg_file [0:NUM_VREGS-1];
    
    // Mask Register (v0 is special)
    wire [VLEN-1:0] vmask = vreg_file[0];
    
    // Vector Type Decoding
    wire [2:0] vsew = vtype_i[5:3];     // Selected Element Width (8/16/32/64)
    wire [2:0] vlmul = vtype_i[2:0];    // Vector Length Multiplier
    
    // Element count based on SEW
    wire [6:0] num_elements = (vsew == 3'b000) ? 7'd64 :   // SEW=8: 64 elements
                              (vsew == 3'b001) ? 7'd32 :   // SEW=16: 32 elements
                              (vsew == 3'b010) ? 7'd16 :   // SEW=32: 16 elements
                              7'd8;                         // SEW=64: 8 elements
    
    // Vector Opcodes (RVV 1.0)
    localparam VOP_VADD  = 6'b000000;
    localparam VOP_VSUB  = 6'b000010;
    localparam VOP_VMUL  = 6'b100101;
    localparam VOP_VDIV  = 6'b100001;
    localparam VOP_VAND  = 6'b001001;
    localparam VOP_VOR   = 6'b001010;
    localparam VOP_VXOR  = 6'b001011;
    localparam VOP_VSLL  = 6'b100101;
    localparam VOP_VSRL  = 6'b101000;
    localparam VOP_VMIN  = 6'b000100;
    localparam VOP_VMAX  = 6'b000101;
    localparam VOP_VMACC = 6'b101101;  // Fused multiply-accumulate
    
    // Pipeline Stages
    reg        pipe_valid [0:3];
    reg [5:0]  pipe_funct6 [0:3];
    reg [4:0]  pipe_vd [0:3];
    reg [VLEN-1:0] pipe_vs1_data [0:3];
    reg [VLEN-1:0] pipe_vs2_data [0:3];
    reg [VLEN-1:0] pipe_vd_data [0:3];  // For accumulate operations
    
    // Execution Result
    reg [VLEN-1:0] vresult;
    
    // Pipeline Stage 0: Operand Read
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            pipe_valid[0] <= 0;
        end else begin
            pipe_valid[0] <= vop_valid_i;
            pipe_funct6[0] <= vop_funct6_i;
            pipe_vd[0] <= vop_vd_i;
            pipe_vs1_data[0] <= vreg_file[vop_vs1_i];
            pipe_vs2_data[0] <= vreg_file[vop_vs2_i];
            pipe_vd_data[0] <= vreg_file[vop_vd_i];
        end
    end
    
    // Pipeline Stage 1-2: Execute (parallel per-lane computation)
    // 16 lanes x 32-bit ALUs for SIMD execution
    genvar lane;
    generate
        for (lane = 0; lane < NUM_LANES; lane = lane + 1) begin : gen_lane
            wire [31:0] lane_a = pipe_vs1_data[0][lane*32 +: 32];
            wire [31:0] lane_b = pipe_vs2_data[0][lane*32 +: 32];
            wire [31:0] lane_acc = pipe_vd_data[0][lane*32 +: 32];
            reg [31:0] lane_result;
            
            always @(*) begin
                case (pipe_funct6[0])
                    VOP_VADD: lane_result = lane_a + lane_b;
                    VOP_VSUB: lane_result = lane_a - lane_b;
                    VOP_VMUL: lane_result = lane_a * lane_b;
                    VOP_VAND: lane_result = lane_a & lane_b;
                    VOP_VOR:  lane_result = lane_a | lane_b;
                    VOP_VXOR: lane_result = lane_a ^ lane_b;
                    VOP_VSLL: lane_result = lane_a << lane_b[4:0];
                    VOP_VSRL: lane_result = lane_a >> lane_b[4:0];
                    VOP_VMIN: lane_result = ($signed(lane_a) < $signed(lane_b)) ? lane_a : lane_b;
                    VOP_VMAX: lane_result = ($signed(lane_a) > $signed(lane_b)) ? lane_a : lane_b;
                    VOP_VMACC: lane_result = lane_acc + (lane_a * lane_b);
                    default: lane_result = 32'h0;
                endcase
            end
            
            always @(posedge clk) begin
                vresult[lane*32 +: 32] <= lane_result;
            end
        end
    endgenerate
    
    // Pipeline Stage 3: Writeback
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            pipe_valid[1] <= 0;
            pipe_valid[2] <= 0;
            pipe_valid[3] <= 0;
        end else begin
            pipe_valid[1] <= pipe_valid[0];
            pipe_valid[2] <= pipe_valid[1];
            pipe_valid[3] <= pipe_valid[2];
            pipe_vd[1] <= pipe_vd[0];
            pipe_vd[2] <= pipe_vd[1];
            pipe_vd[3] <= pipe_vd[2];
        end
    end
    
    // Writeback to Vector Register File
    always @(posedge clk) begin
        if (pipe_valid[2]) begin
            vreg_file[pipe_vd[2]] <= vresult;
            $display("[VUNIT] VRF[v%0d] <- %h (funct6=%b)", pipe_vd[2], vresult, pipe_funct6[0]);
        end
    end
    
    // Vector Load/Store
    assign vmem_rdata_o = vreg_file[vop_vs2_i];
    assign vmem_ready_o = 1'b1;  // Simplified: always ready
    
    always @(posedge clk) begin
        if (vmem_valid_i && vmem_we_i) begin
            vreg_file[vop_vd_i] <= vmem_wdata_i;
        end
    end
    
    // Status Outputs
    assign vop_ready_o = !pipe_valid[0] && !pipe_valid[1] && !pipe_valid[2];
    assign vresult_valid_o = pipe_valid[2];
    assign vresult_vd_o = pipe_vd[2];
    assign vresult_data_o = vresult;
    
    // Performance Counter
    reg [31:0] vec_ops_count;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) vec_ops_count <= 0;
        else if (pipe_valid[2]) vec_ops_count <= vec_ops_count + NUM_LANES;  // Count elements processed
    end
    
    // Initialization
    initial begin
        for (integer i = 0; i < NUM_VREGS; i = i + 1)
            vreg_file[i] = {VLEN{1'b0}};
    end

endmodule
