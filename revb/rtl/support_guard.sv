// Simulation candidate only. External support and independent de-energize path required.
// "session" comes from a separately validated arming sequence. Inputs are synchronous
// except the direct veto. The veto must stay asserted until externally reset.
module support_guard #(
 parameter integer FRESH=36000, TRANSFER=720000
)(
 input wire clk,rst,session,permit,lease_ok,torque_ok,
 input wire sample,coherent,request,applied,released,
 input wire [15:0] sample_id,
 output wire release_request,motion_allowed,output reg trip
);
 localparam integer FW=$clog2(FRESH+1), TW=$clog2(TRANSFER+1);
 localparam [FW-1:0] LAST_SAMPLE=FW'(FRESH-1);
 localparam [TW-1:0] LAST_WAIT=TW'(TRANSFER-1);
 reg [FW-1:0] age;
 reg [TW-1:0] elapsed;
 reg armed,prepared,pending,opened,observed,previous;
 reg [15:0] prior_id;
 wire [15:0] advance=sample_id-prior_id;
 wire replay=observed && (advance==0 || advance[15]);
 wire allowed=session && permit && lease_ok && torque_ok && !rst;
 wire contradiction=applied && released;
 wire stale=observed && age>=LAST_SAMPLE;
 wire late=pending && !opened && elapsed>=LAST_WAIT;
 wire failed=!allowed || stale || late || (sample &&
   (!coherent || contradiction || (opened && !released) || (pending && !request)));
 assign release_request=allowed && armed && pending && !trip && !failed;
 assign motion_allowed=release_request && opened;
 always @(posedge clk) begin
   if(rst || !session) begin
     // Require an observed inactive session after reset before accepting proof.
     armed<=!rst && !session;
     prepared<=0; pending<=0; opened<=0; observed<=0; previous<=1;
     age<=0; elapsed<=0; trip<=0; prior_id<=0;
   end else if(!armed || failed || (sample && replay) || trip) begin
     trip<=1; prepared<=0; pending<=0; opened<=0;
   end else begin
     if(observed) age<=age+1'b1;
     if(pending && !opened) elapsed<=elapsed+1'b1;
     if(sample) begin
       observed<=1; age<=0; previous<=request; prior_id<=sample_id;
       if(!request) prepared<=applied && !released;
       else if(!previous && prepared && applied) begin
         pending<=1; prepared<=0; elapsed<=0;
       end
       if(pending && released) opened<=1;
     end
   end
 end
endmodule
