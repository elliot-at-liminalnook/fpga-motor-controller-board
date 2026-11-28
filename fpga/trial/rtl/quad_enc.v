`default_nettype none
// Incremental encoder: two square waves a quarter step apart (A and B) and a once-per-turn pulse (Z).
// count runs 0 .. CPR-1 and wraps; Z sets it to 0. PLACEHOLDER: the encoder is not chosen (questions.md, item 24).
module quad_enc #(parameter CPR = 8192, parameter W = 13) (
    input  wire         clk, rst, a, b, z,
    output reg  [W-1:0] count
);
    reg [2:0] sa, sb, sz;
    wire step = sa[2] ^ sa[1] ^ sb[2] ^ sb[1];
    wire fwd  = sa[1] ^ sb[2];
    always @(posedge clk) begin
        sa <= {sa[1:0], a}; sb <= {sb[1:0], b}; sz <= {sz[1:0], z};
        if (rst) count <= 0;
        else if (sz[1] && !sz[2]) count <= 0;
        else if (step) begin
            if (fwd) count <= (count == CPR - 1) ? 0 : count + 1'b1;
            else     count <= (count == 0) ? CPR - 1 : count - 1'b1;
        end
    end
endmodule
