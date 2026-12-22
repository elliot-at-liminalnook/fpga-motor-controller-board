// An observer may track frequency in the inactive part of the pulse.
// Never adjust a measurement, renew permission or change the data clocks.
// The original narrow phase and single-marker gates still run on every tick.
`default_nettype none
module e_pace (
    input wire clk, reset, marker,
    input wire [8:0] tick,
    output wire extend, shorten, drift
);
    reg [5:0] count;
    reg signed [6:0] total;
    reg add,sub;
    reg error;
    assign extend=add && tick==390;
    assign shorten=sub && tick==390;
    assign drift=error;
    // Consume the request once, even when holding the counter at 390.
    wire signed [6:0] value=total+(add?7'sd1:sub?-7'sd1:7'sd0);
    always @(posedge clk) begin
        if(reset)begin
            count<=0;total<=0;error<=0;add<=0;sub<=0;
        end else begin
            if(marker && tick>=6 && tick<=18)begin
                add<=tick>12;
                sub<=tick<12;
            end
            if(tick==390)begin
                if(value>7'sd16 || value< -7'sd16) error<=1;
                total<=value;
                add<=0;sub<=0;
            end
            if(tick==399)begin
                if(count==59)begin count<=0;total<=0;end
                else count<=count+1'b1;
            end
        end
    end
endmodule

// An earlier *absolute clock* cutoff in addition to e_age's 120 endings.
// 2 ms at a lower bound of 23.9976 MHz takes 47995.2 clock ticks.
// No grant may revive an expired running vote on its cutoff edge.
// Independent oscillator loss and expiry at a stopped clock remain external.
module e_deadline(
    input wire clk,reset,consent,accepted,
    output wire within_time
);
    reg [15:0] remain;
    always @(posedge clk) begin
        if(reset || !consent)remain<=0;
        else if(accepted)remain<=16'd47992;
        else if(|remain)remain<=remain-1'b1;
    end
    assign within_time=remain>1;
endmodule
`default_nettype wire
