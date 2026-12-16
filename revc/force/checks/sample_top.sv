// Instrument both the standalone divider and the actual input circuit.
`default_nettype none
module sample_top(
    input wire clk,rst,load,advance,locked,strobe,center,nearest,physical,
    input wire signed [16:0] numerator,
    input wire [2:0] slot,
    input wire [11:0] sample_u,sample_v,sample_w,second_u,second_v,
    input wire [15:0] angle,
    output wire ready,large_word,
    output wire [4:0] fault,
    output wire signed [15:0] result,word_u,word_v,word_w,
    output wire [15:0] turn_out
);
    force_word word_checker(clk,rst,load,advance,physical,numerator,result,large_word);
    force_input window_checker(clk,rst,locked,strobe,slot,sample_u,sample_v,sample_w,
        second_u,second_v,center,nearest,physical,angle,word_u,word_v,word_w,turn_out,fault,ready);
endmodule
`default_nettype wire
