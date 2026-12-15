// Offset the gap counter so that the first late interval coincides
// with wrap. This replaces separate upper and lower magnitude decoders.
`default_nettype none
module repeat_edge #(
    parameter integer FALL=0
) (
    input wire clk,reset,active,mark,arrival,
    output reg fault
);
    reg [10:0] phase;
    reg [1:0] seen;
    wire extra=(FALL!=0) && seen==2;
    wire near=(&phase[10:4]) && (extra ? phase[3:0]>=7 : phase[3:0]>=11);
    wire pending=^seen;
    wire bad=(mark && (seen!=3 || arrival)) ||
             (arrival && (seen==3 || (pending && !near))) || (pending && phase==0);
    always @(posedge clk) begin
        if(reset)fault<=0;
        else if(active && bad)fault<=1;
        if(reset || !active || mark)seen<=0;
        else if(arrival)seen<=seen+1;
        if(arrival)phase<=((FALL!=0) && seen==1) ? 11'd444:11'd446;
        else phase<=phase+1;
    end
endmodule
`default_nettype wire
