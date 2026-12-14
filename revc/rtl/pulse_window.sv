// Revision C. A temporal check on decoded mechanical counts. Keep an
// independent comparison of absolute position, plus analog shutdown.
`default_nettype none
module pulse_window(
    input wire clk,reset,active,
    input wire [11:0] rotor,
    input wire [14:0] span_limit,
    output reg fault,
    output wire watching
);
    reg [11:0] last;
    reg reverse;
    reg [2:0] seen;
    reg [12:0] age,a,b,c;
    reg [14:0] span;
    wire [11:0] change=rotor-last;
    wire step=(change==12'd1 || change==12'hfff);
    wire turnover=change[11]!=reverse;
    wire [13:0] elapsed={1'b0,age}+14'd1;
    wire [14:0] updated={1'b0,elapsed}+{2'b0,a}+{2'b0,b}+{2'b0,c};
    wire late={elapsed,1'b0}>span+15'd6;
    wire early={elapsed,3'b0}+17'd24<{2'b0,span};
    assign watching=active && seen>=5 && span<=span_limit && span<=15360 && span>=256;
    always @(posedge clk) begin
        last<=rotor;
        if(reset) fault<=0;
        else if(watching && (late || (change!=0 && (!step || turnover || early))))
            fault<=1;
        if(reset || !active || (&age) || (change!=0 && !step)) begin
            reverse<=0;
            seen<=0;
            age<=0;
            span<=0;
            a<=0;b<=0;c<=0;
        end else if(step) begin
            age<=0;
            reverse<=change[11];
            if(seen==0 || turnover) seen<=1;
            else if(seen<5) seen<=seen+1'b1;
            span<=updated;
            a<=elapsed[12:0];
            b<=a;c<=b;
        end else age<=age+1'b1;
    end
endmodule
`default_nettype wire
