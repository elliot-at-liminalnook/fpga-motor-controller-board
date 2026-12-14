// Package size study. Keep internal counters off the package.
`default_nettype none
module guard_pins (
    input wire monitor_clk,reset_n,hard_ok,forward_clk,restart,proof_valid,
    input wire [11:0] command,
    output wire allow,qualified,
    output wire [3:0] reason
);
    pulse_guard u(.monitor_clk(monitor_clk),.reset_n(reset_n),.hard_ok(hard_ok),
        .forward_clk(forward_clk),.restart(restart),.proof_valid(proof_valid),
        .command(command),.allow(allow),.qualified(qualified),.reason(reason),
        .clock_age(),.hold_a(),.hold_b());
endmodule
`default_nettype wire
