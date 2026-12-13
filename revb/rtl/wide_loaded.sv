// Offline dual H integration trial. Independent support carries the load through
// transfer. No internal command may create torque proof or synthesize a lease.
module wide_loaded(
 input wire clk,rst,permit,clear,arm,safety_ok,
 input wire [1:0] stop_contact,lease_ok,feedback_ok,
 input wire [15:0] data,input wire [3:0] address,
 input wire write,commit,read_trace,
 output wire [191:0] observation,output wire [15:0] trace_word,
 input wire [1:0] support_sample,coherent,transfer_request,applied,released,torque_ok,
 // Trusted decoder withdraws this level until a fresh handle after release.
 input wire [1:0] handle_ok,
 input wire [31:0] sample_id,input wire [63:0] sample_age,
 output wire [11:0] gates, output wire [1:0] live,release_request,opened,trip,
 output wire [1:0] admitted, output wire sample,fault,
 output reg [15:0] first_raw,
 output reg [3:0] first_address,
 output reg first_overrange,first_outside
);
 // H-only. Preserve the first raw current that the signed control domain
 // cannot represent. Diagnostic capture never delays the feedback veto.
 wire [15:0] converted;
 wire usable,outside;
 range_h converter(.raw(data),.sample_ok(1'b1),.feedback(converted),
                   .feedback_ok(usable),.outside_swing(outside));
 wire a=write && address<3;
 wire b=write && address>=5 && address<8;
 wire [1:0] good=feedback_ok & {(!b || usable),(!a || usable)};
 wire [15:0] word=(a || b) ? converted : data;
 always @(posedge clk) begin
   if(rst)begin
     first_raw<=0;
     first_address<=0;
     first_overrange<=0;
     first_outside<=0;
   end else if(!first_overrange && !usable && ((a && live[0]) || (b && live[1])))begin
     first_raw<=data;
     first_address<=address;
     first_overrange<=1;
     first_outside<=outside;
   end
 end
 loaded_pair guarded(.data(word),.feedback_ok(good),.*);
endmodule
