// Self-checking testbench: compares the block against a simple reference written in the testbench itself,
// for every start value, and prints PASS or FAIL (the same convention as the NUL testbenches).
module tb_my_timer;
    reg clk = 0, rst = 1, load = 0; reg [7:0] value = 0;
    wire [7:0] count; wire done;
    my_timer #(.W(8)) dut (.clk(clk), .rst(rst), .load(load), .value(value), .count(count), .done(done));
    always #5 clk = ~clk;
    integer v, i, errors = 0, expect_count, expect_done;
    initial begin
        repeat (2) @(posedge clk); rst = 0;
        for (v = 1; v < 40; v = v + 1) begin
            @(negedge clk); value = v; load = 1;
            @(negedge clk); load = 0;
            expect_count = v;
            for (i = 0; i < v + 2; i = i + 1) begin
                // state after this posedge
                @(posedge clk); #1;
                expect_done = (expect_count == 1);
                if (expect_count != 0) expect_count = expect_count - 1;
                if (count !== expect_count[7:0] || done !== expect_done[0]) begin
                    errors = errors + 1;
                    $display("MISMATCH v=%0d step=%0d count=%0d (want %0d) done=%b (want %0d)", v, i, count, expect_count, done, expect_done);
                end
            end
        end
        if (errors == 0) $display("PASS my_timer"); else $display("FAIL my_timer (%0d errors)", errors);
        $finish;
    end
endmodule
