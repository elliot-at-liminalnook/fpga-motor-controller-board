// Same physical clock and package, separate logic and per-motor vetoes.
`default_nettype none
module repeat_two(
    input wire monitor_clk,reset_n,
    input wire [1:0] hard_ok,arm,proof_valid,marker,forwarded,
    input wire [5:0] high,low,
    output wire [1:0] allow,qualified,
    output wire [5:0] reason
);
    for(genvar i=0;i<2;i++)begin : drives
        repeat_guard u(.monitor_clk(monitor_clk),.reset_n(reset_n),
            .hard_ok(hard_ok[i]),.arm(arm[i]),.proof_valid(proof_valid[i]),
            .marker(marker[i]),.forwarded(forwarded[i]),
            .high(high[3*i+:3]),.low(low[3*i+:3]),
            .allow(allow[i]),.qualified(qualified[i]),.reason(reason[3*i+:3]));
    end
endmodule
`default_nettype wire
