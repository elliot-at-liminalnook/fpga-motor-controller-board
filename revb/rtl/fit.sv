// Logic utilization fixture only. A pin list is used as an I/O count bound.
// Synchronous one-bit shift register. The trusted upstream owns word framing.
module fit #(parameter HEAVY=0, parameter COMPENSATE=0)(
 input wire clk,rst,permit,clear,arm,
 input wire [1:0] lease_ok,feedback_ok,
 input wire din,shift,write,commit,read_trace,
 output wire [11:0] gates, output wire sample,fault,
 output wire [1:0] live, output wire dout
);
 reg [19:0] packet;
 reg [15:0] returned;
 wire [15:0] trace_word;
 reg [1:0] pending;
 always @(posedge clk) begin
   if(rst) begin packet<=0; returned<=0; pending<=0; end
   else begin
     pending<={pending[0],read_trace};
     if(shift) packet<={packet[18:0],din};
     if(pending[1]) returned<=trace_word;
     else if(shift) returned<={returned[14:0],1'b0};
   end
 end
 assign dout=returned[15];
 pair #(.HEAVY(HEAVY),.COMPENSATE(COMPENSATE)) unit(.clk(clk),.rst(rst),.permit(permit),.clear(clear),.arm(arm),
   .lease_ok(lease_ok),.feedback_ok(feedback_ok),.write(write),.commit(commit),
   .read_trace(read_trace),.data(packet[15:0]),.address(packet[19:16]),.gates(gates),
   .sample(sample),.fault(fault),.live(live),.trace_word(trace_word));
endmodule
