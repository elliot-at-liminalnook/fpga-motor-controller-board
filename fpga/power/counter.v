`default_nettype none
// N counters of WIDTH bits, as in the published measurements this estimator is fitted to
// (tinyVision "ice40_power": "External 12 MHz + 28 bit counter", and 2, 4, 8 of them). Written here from that
// description; their own source was not downloaded. The top bits are XORed to one pin so nothing is optimised away.
module counter #(parameter N = 1, parameter WIDTH = 28) (input wire clk, output wire out);
    reg [WIDTH-1:0] c [0:N-1];
    wire [N-1:0] top;
    genvar g;
    generate for (g = 0; g < N; g = g + 1) begin : k
        initial c[g] = 0;
        always @(posedge clk) c[g] <= c[g] + 1'b1;
        assign top[g] = c[g][WIDTH-1];
    end endgenerate
    assign out = ^top;
endmodule
