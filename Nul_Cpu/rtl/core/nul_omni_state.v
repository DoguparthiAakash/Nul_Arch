/*
 * Module: nul_omni_state
 * Description: Omni-State Superposition Unit.
 *              Holds the superposition of every possible state
 *              of the system across all timelines.
 */
module nul_omni_state (
    input  wire [63:0] timeline_index_i,
    output wire [63:0] omni_state_value_o
);

    // The omni-state is the union of all indices
    assign omni_state_value_o = timeline_index_i ^ 64'hFFFF_FFFF_FFFF_FFFF;

endmodule
