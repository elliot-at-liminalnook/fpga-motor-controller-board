// Real PWM and deadtime sources from the unchanged trial library.
module pwm_check(input wire clk,rst,run,input wire [10:0] a,b,c);
  wire [2:0] high,low;
  wire sample,valley;
  pwm3 #(.DEAD(24),.MIN_CMD(24)) timing(clk,rst,run,a,b,c,high,low,sample,valley);
  always @(posedge clk) begin
    if ($initstate) assume(rst);
    else begin
      assert(!( |(high & low)));
      if ($past(rst)) assert(!( |(high | low)));
    end
  end
endmodule

// The output cell receives arbitrary requests, even two simultaneously.
// Require 24 complete sampled low intervals between opposite active edges.
module dead_check(input wire clk,rst,want_h,want_l);
  wire h,l;
  deadtime #(.DEAD(24)) dut(clk,rst,want_h,want_l,h,l);
  reg [23:0] recent_h=0, recent_l=0;
  reg saw_high=0;
  always @(posedge clk) begin
    if ($initstate) assume(rst);
    else begin
      recent_h <= {recent_h[22:0],h};
      recent_l <= {recent_l[22:0],l};
      saw_high <= saw_high || h;
      assert(!(h && l));
      if (h) assert(recent_l==0);
      if (l) assert(recent_h==0);
      cover(saw_high && l);
    end
  end
endmodule
