// Logic utilization fixture only. A pin list is used as an I/O count bound.
// Synchronous one-bit shift register. The trusted upstream owns word framing.
module fit #(parameter HEAVY=0, parameter COMPENSATE=0)(
`ifdef REVB_SUPPORT
 input wire support_shift,support_load,input wire [1:0] torque_ok,
 output wire [1:0] release_request,
`endif
 input wire clk, rst, permit, clear, arm,
 input wire safety_ok, input wire [1:0] stop_contact,
 input wire [1:0] lease_ok,feedback_ok,
 input wire trigger,clear_event,
 input wire din,shift,write,commit,read_trace,
 output wire [11:0] gates, output wire sample,fault,
 output wire [1:0] live, output wire dout, frozen
);
 reg [19:0] packet;
 reg [15:0] returned;
 wire [15:0] fast_word,event_word;
 wire [191:0] observation;
 wire [7:0] count,oldest,first_code;
 wire [31:0] gaps;
 wire [63:0] first_time;
 reg [3:0] divider;
 reg [1:0] last_live;
 reg running;
 always @(posedge clk)begin
   if(rst)begin divider<=0;running<=0;last_live<=0;end
   else begin
     if(sample)divider<=divider==9 ? 0 : divider+1'b1;
     last_live<=live;
     if(|live) running<=1;
     else if(clear_event) running<=0;
   end
 end
`ifdef REVB_SUPPORT
 wire [1:0] trip;
 wire transfer_fault=|trip;
`else
 wire transfer_fault=1'b0;
`endif
 wire [7:0] cause={trigger,transfer_fault,running && !permit,running && fault,
                   last_live & ~live,live & ~feedback_ok};
 event_store store(.clk(clk),.rst(rst),.clear(clear_event),.inhibited(~|live),
   .tick(sample && divider==9),.payload(observation),.cause(cause),.address(packet[11:0]),
   .word(event_word),.count(count),.oldest(oldest),.first_code(first_code),
   .first_time(first_time),.gaps(gaps),.frozen(frozen));
 reg [15:0] metadata;
 always @* case(packet[2:0])
   0:metadata={oldest,count};
   1:metadata={8'd0,first_code};
   2:metadata=gaps[15:0]; 3:metadata=gaps[31:16];
   4:metadata=first_time[15:0]; 5:metadata=first_time[31:16];
   6:metadata=first_time[47:32]; default:metadata=first_time[63:48];
 endcase
 wire [15:0] trace_word=packet[13]?metadata:packet[12]?event_word:fast_word;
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
`ifdef REVB_SUPPORT
 // Resource fixture only. The upstream owns framing, monotonic age and
 // independent torque proof. Shifting never changes active observations.
 reg [107:0] transfer_buffer,transfer_frame;
 reg strobe;
 always @(posedge clk)begin
   if(rst)begin transfer_buffer<=0;transfer_frame<=0;strobe<=0;end
   else begin
     if(support_shift)transfer_buffer<={transfer_buffer[106:0],din};
     if(support_load)transfer_frame<=transfer_buffer;
     strobe<=support_load;
   end
 end
 loaded_pair unit(.release_request(release_request),.torque_ok(torque_ok),.trip(trip),
   .sample_id(transfer_frame[31:0]),.sample_age(transfer_frame[95:32]),
   .support_sample(transfer_frame[97:96] & {2{strobe}}),.coherent(transfer_frame[99:98]),
   .transfer_request(transfer_frame[101:100]),.applied(transfer_frame[103:102]),
   .released(transfer_frame[105:104]),.handle_ok(transfer_frame[107:106]),
   .opened(),.admitted(),
`elsif H_RANGE_STUDY
 wide_pair #(.COMPENSATE(COMPENSATE)) unit(
`else
 pair #(.HEAVY(HEAVY),.COMPENSATE(COMPENSATE)) unit(
`endif
   .clk(clk),.rst(rst),.permit(permit),.safety_ok(safety_ok),.stop_contact(stop_contact),.clear(clear),.arm(arm),
   .lease_ok(lease_ok),.feedback_ok(feedback_ok),.write(write),.commit(commit),
   .read_trace(read_trace),.data(packet[15:0]),.address(packet[19:16]),.gates(gates),
   .sample(sample),.fault(fault),.live(live),.trace_word(fast_word),.observation(observation));
endmodule
