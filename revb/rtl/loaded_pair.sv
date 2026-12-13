// Offline dual H integration trial. Independent support carries the load through
// transfer. No internal command may create torque proof or synthesize a lease.
module loaded_pair(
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
 output wire [1:0] admitted, output wire sample,fault
);
 wire [1:0] healthy;
 genvar m;
 generate for(m=0;m<2;m=m+1)begin:axis
   reg observed_low,confirmed,loaded;
   reg [4:0] staged;
   wire revoked=confirmed && !handle_ok[m];
   assign healthy[m]=feedback_ok[m] && !trip[m] && !revoked;
   support_guard guard(.clk(clk),.rst(rst),.session(live[m]),
     .permit(!fault && feedback_ok[m] && !revoked),
     .lease_ok(lease_ok[m]),.torque_ok(torque_ok[m]),
     .sample(support_sample[m]),.sample_id(sample_id[16*m+:16]),
     .sample_age(sample_age[32*m+:32]),.coherent(coherent[m]),
     .request(transfer_request[m]),.applied(applied[m]),.released(released[m]),
     .release_request(release_request[m]),.motion_allowed(opened[m]),.trip(trip[m]));
   always @(posedge clk) begin
     if(rst || !opened[m])begin
       observed_low<=0;
       confirmed<=0;
     end else begin
       if(!handle_ok[m])observed_low<=1;
       if(observed_low && handle_ok[m])confirmed<=1;
     end
   end
   wire accept=opened[m] && confirmed && handle_ok[m];
   integer j;
   always @(posedge clk) begin
     if(rst || !accept)begin
       staged<=0;
       loaded<=0;
     end else if(commit)begin
       staged<=0;
       // The core independently rejects partial, busy and colliding commits.
       loaded<=&staged && !write && !sample;
     end else if(write)begin
       for(j=0;j<5;j=j+1)
         if(address==5*m+j) staged[j]<=1;
     end
   end
   assign admitted[m]=accept && loaded;
 end endgenerate
 pair #(.HEAVY(1)) core(.clk(clk),.rst(rst),.permit(permit),.clear(clear),.arm(arm),
   .safety_ok(safety_ok),.stop_contact(stop_contact),.lease_ok(lease_ok),
   .feedback_ok(healthy),.admitted(admitted),.write(write),.commit(commit),.address(address),
   .data(data),.read_trace(read_trace),.observation(observation),.trace_word(trace_word),.gates(gates),
   .sample(sample),.live(live),.fault(fault));
endmodule
