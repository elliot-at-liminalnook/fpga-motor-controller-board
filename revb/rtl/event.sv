// On-chip event history. One 256-bit record per 500 us. No backpressure output.
// Trigger is latched on the first assertion, even between sample times.
// A reset discards volatile state. Clear is permitted only while inhibited.
module event_store(
 input wire clk, rst, clear, inhibited, tick,
 input wire [191:0] payload, input wire [7:0] cause,
 input wire [11:0] address, output reg [15:0] word,
 output reg [7:0] count, oldest, first_code, output reg [63:0] first_time,
 output reg [31:0] gaps, output wire frozen
);

 reg [63:0] stamp;
 reg [255:0] shift;
 reg [7:0] slot;
 reg [4:0] remaining;
 reg [5:0] post;
 reg closing;
 wire hit=|cause;
 wire latched=|first_code;
 assign frozen=closing && remaining==0;
 wire ready=remaining==0;
 // Authorize one rising clear only after an inhibited, fault-free low.
 // Finish capturing post-trigger history before accepting an erase.
 reg clear_low;
 wire erasable=inhibited && !hit && ready && (!latched || frozen);
 wire erase=clear && clear_low && erasable;
 always @(posedge clk) clear_low<=!rst && !clear && erasable;
 wire [11:0] wa={slot,4'd0}+(5'd16-remaining);
 always @(posedge clk) begin
   if (rst) stamp<=0; else stamp<=stamp+1'b1;
   if (rst || erase) begin
     count<=0; oldest<=0; first_code<=0; first_time<=0;
     gaps<=0; remaining<=0; closing<=0; slot<=0; post<=0;
   end else begin
     if(hit && !latched) begin first_code<=cause; first_time<=stamp; end
     if(tick && (closing || !ready) && !(&gaps)) gaps<=gaps+1'b1;
     if(!ready)begin
       shift<=shift>>16;
       remaining<=remaining-1'b1;
       if(remaining==1)begin
         if(count<200) count<=count+1'b1;
         else oldest<=oldest==199 ? 0 : oldest+1'b1;
         slot<=slot==199 ? 0 : slot+1'b1;
       end
     end else if(tick && !closing) begin
       shift<={payload,stamp};
       remaining<=16;
       if(latched || hit)begin
         post<=post+1'b1;
         if(post==49) closing<=1;
       end
     end
   end
 end
 // Four 16-bit banks to avoid narrow block-RAM mode in the GW5A mapper.
 wire [15:0] rd[0:3];
 reg [1:0] bank;
 reg valid;
 genvar i;
 generate for(i=0;i<4;i=i+1)begin:banks
   reg [15:0] mem[0:1023];
   reg [15:0] q;
   always @(posedge clk)begin
     if(!ready && !rst && wa[11:10]==i)mem[wa[9:0]]<=shift[15:0];
     q<=mem[address[9:0]];
   end
   assign rd[i]=q;
 end endgenerate
 always @(posedge clk)begin
   bank<=address[11:10];
   valid<=!rst && !erase && frozen && address[11:4]<count;
 end
 always @* word=valid ? rd[bank]:16'd0;
endmodule
