// H-only simulation wrapper. Convert phase words, leave angle and request alone.
module wide_pair #(parameter COMPENSATE=0)(
 input wire clk, rst, permit, clear, arm,
 input wire safety_ok, input wire [1:0] stop_contact,
 input wire [1:0] lease_ok, feedback_ok,
 input wire [15:0] data, input wire [3:0] address,
 input wire write, commit, read_trace,
 output wire [191:0] observation,
 output wire [11:0] gates, output wire sample, output wire [15:0] trace_word,
 output wire [1:0] live, output wire fault
);
 wire [15:0] converted;
 wire ok;
 range_h convert(.raw(data),.sample_ok(1'b1),.feedback(converted),.feedback_ok(ok),.outside_swing());
 wire a=write && address<3;
 wire b=write && address>=5 && address<8;
 wire [1:0] healthy=feedback_ok & {(!b || ok),(!a || ok)};
 wire [15:0] word=(a || b) ? converted : data;
 pair #(.HEAVY(1),.COMPENSATE(COMPENSATE)) core(.data(word),.feedback_ok(healthy),.*);
endmodule
