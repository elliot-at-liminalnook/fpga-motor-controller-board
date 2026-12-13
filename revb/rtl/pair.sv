// Internal synchronous integration fixture. Never connect directly to a bridge.
// An external independent latch must hold permit low through any trip.
// Software decoder provides validated atomic data on a 16-bit internal bus.
module pair #(parameter HEAVY=0, parameter COMPENSATE=0)(
`ifdef REVB_STUDY
 input wire signed [15:0] trial_ff,
`endif
`ifdef REVB_SUPPORT
 input wire [1:0] admitted,
`endif
 input wire clk, rst, permit, clear, arm,
 input wire safety_ok, input wire [1:0] stop_contact,
 input wire [1:0] lease_ok, feedback_ok,
 input wire [15:0] data, input wire [3:0] address,
 input wire write, commit, read_trace,
 output wire [191:0] observation,
 output wire [11:0] gates, output wire sample, output reg [15:0] trace_word,
 output reg [1:0] live, output wire fault
);
`ifndef REVB_SUPPORT
 wire [1:0] admitted=2'b11;
`endif
 reg [15:0] shadow[0:9];
 reg [9:0] written;
 reg [15:0] active[0:9];
 wire [1:0] bad,checked;
 wire complete=&written;
 // Contact bits are asserted on stop. A separate supervisor qualifies rails,
 // watchdog and other trips even while the stop contacts are asserted.
 wire inhibited=!permit || !safety_ok || (|stop_contact);
 wire veto=rst || inhibited || (|bad);
 reg armed,proved,cleared,stop_seen;
 reg [1:0] fresh;
 reg [1:0] loaded;
 reg [1:0] started;
 wire [1:0] valid=lease_ok & feedback_ok;
 wire timeout=sample && (|(live & ~fresh));
 // Hold the entire committed observation through the last use by either running core.
 wire [1:0] done;
 reg [1:0] busy;
 always @(posedge clk) begin
   if(rst || inhibited || !armed) busy<=0;
   else if(sample) busy<=live & valid & fresh & admitted;
   else busy<=busy & ~done & live;
 end
 wire invalid_commit=commit && (!complete || sample || write || (|busy));
 reg rejected;
 always @(posedge clk) rejected<=!rst && invalid_commit;
 assign fault=veto || timeout || rejected;
 // The register file is an internal interface, synchronous to clk.
 integer j;
 always @(posedge clk) begin
   if(rst || inhibited || commit || !armed) written<=0;
   else if(write && address<10) begin
     shadow[address]<=data;
     written[address]<=1'b1;
   end
   if(commit && complete && !invalid_commit && !fault && armed)
     for(j=0;j<10;j=j+1) active[j]<=shadow[j];
 end
 // Accumulate proof only within one uninterrupted, healthy inhibit interval.
 // Skewed release is permissible if permit stays low until both contacts clear.
 reg prev_clear,prev_arm;
 always @(posedge clk) begin
   stop_seen<=!rst && !permit && safety_ok && (&feedback_ok) && !(|bad) && !invalid_commit &&
              ((&stop_contact) || stop_seen);
   prev_clear<=clear || fault || !(&feedback_ok);
   prev_arm<=arm;
   if(fault || invalid_commit) begin
     proved<=0;
     armed<=0;
     live<=0;
     cleared<=0;
     fresh<=0;
   end else if(!armed) begin
     // A sensor dropout before arm invalidates prior manual authorization.
     // A new stop proof and a new clear are required, even after recovery.
     if(!(&feedback_ok)) begin
       cleared<=0;
       proved<=0;
     end else if(stop_seen) begin
       proved<=1;
     end else if(proved && clear && !prev_clear && !arm && (&checked)) begin
       cleared<=1;
       proved<=0;
     end
     if(cleared && arm && !prev_arm && !clear && (&valid)) begin
       armed<=1;
       live<=2'b11;
       cleared<=0;
     end
   end else begin
     live<=live & valid;
     if(commit && complete) fresh<=live & valid;
     else if(sample) fresh<=0;
     if(!( |(live & valid))) armed<=0;
   end
 end
 wire [5:0] high,low;
 wire [1:0] samples,valley;
 wire [15:0] actual[0:1];
 assign sample=samples[0];
 // Previous completed q values, then the staged observations at this epoch.
 assign observation={actual[1],actual[0],active[9],active[8],active[7],active[6],active[5],
                     active[4],active[3],active[2],active[1],active[0]};
 genvar m;
 generate for(m=0;m<2;m=m+1) begin:axis
   localparam integer O=5*m;
   localparam signed [15:0] LIM=HEAVY ? 16'sd12288 : 16'sd8192;
   wire signed [15:0] req=active[O+4];
   wire signed [15:0] limited=(req>LIM)?LIM:((req< -LIM)? -LIM:req);
   wire [10:0] a,b,c;
   wire en=live[m] && valid[m] && admitted[m] && !fault;
   reg result;
   always @(posedge clk) begin
     if(!en) begin
       loaded[m]<=0; started[m]<=0; result<=0;
     end else begin
       if(sample) loaded[m]<=fresh[m];
       if(done[m] && loaded[m]) result<=1;
       if(valley[m] && result) started[m]<=1;
     end
   end
`ifdef REVB_STUDY
   wire signed [15:0] bias=limited==0 ? 16'sd0 : limited<0 ? -trial_ff:trial_ff;
`else
   wire signed [15:0] bias;
   if(COMPENSATE) begin:experiment
     correction #(.HEAVY(HEAVY)) correction_unit(.angle(active[O+3]),.request(limited),.bias(bias));
   end else begin:plain
     assign bias=0;
   end
`endif
   foc_core2 core(.clk(clk),.rst(rst || inhibited),.start(sample && en && fresh[m]),.hold(!en),
     .ia(active[O]),.ib(active[O+1]),.ic(active[O+2]),.angle(active[O+3]),
     .id_ref(16'd0),.iq_ref(limited),.kp(HEAVY ? 16'd1285 : 16'd15229),
     .ki(HEAVY ? 16'd1333 : 16'd2392),.open(1'b0),.vd_set(16'd0),.ff(bias),
     .angle_out(active[O+3]),.id(),.vd(),.vq(),.iq(actual[m]),.cmp_a(a),.cmp_b(b),.cmp_c(c),
     .done(done[m]),.mul_checked(checked[m]),.mul_bad(bad[m]));
   pwm3 #(.DEAD(24),.MIN_CMD(24)) carrier(.clk(clk),.rst(rst),.run(en && started[m]),
     .cmp_a(a),.cmp_b(b),.cmp_c(c),.inh(high[3*m+:3]),.inl(low[3*m+:3]),
     .sample(samples[m]),.valley(valley[m]));
   assign gates[6*m+:6]=en && started[m] ? {high[3*m+:3],low[3*m+:3]}:6'd0;
 end endgenerate
 // Rolling last 256 pairs of measured q-current, read port cannot stall the cores.
 reg [31:0] history[0:255];
 reg [7:0] ptr;
 reg [31:0] rd;
 reg half;
 always @(posedge clk) begin
   if(rst) ptr<=0;
   else if((&done) && (|live)) begin
     history[ptr]<={actual[1],actual[0]};
     ptr<=ptr+1'b1;
   end
   if(read_trace) begin rd<=history[data[7:0]];half<=data[8];end
   trace_word<=half ? rd[31:16]:rd[15:0];
 end
endmodule
