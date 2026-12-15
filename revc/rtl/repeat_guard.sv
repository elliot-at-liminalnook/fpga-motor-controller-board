// Additional veto only. Count each occurrence of a rising or falling edge
// at an independent 96 MHz. The first-cycle width comparison still belongs
// to the separate request receiver. The asynchronous hard veto is external.
`default_nettype none
`ifndef COMPACT
module repeat_edge #(
    parameter integer FALL=0
) (
    input wire clk,reset,active,mark,arrival,
    output reg fault
);
    reg [10:0] gap;
    reg [1:0] seen;
    // gap=0 in the sample immediately AFTER the previous occurrence.
    // Allow the final falling edge to move by four drive clocks.
    wire extra=(FALL!=0) && seen==2;
    wire early=extra ? gap<1595 : gap<1597;
    wire late=extra ? gap>=1604 : gap>=1602;
    wire bounded=(seen==1 || seen==2);
    wire bad=(mark && (seen!=3 || arrival)) ||
             (arrival && (seen==3 || (bounded && early))) || (bounded && late);
    always @(posedge clk) begin
        if(reset)fault<=0;
        else if(active && bad)fault<=1;
        if(reset || !active || mark)begin
            gap<=0;
            seen<=0;
        end else if(arrival)begin
            gap<=0;
            seen<=seen+1;
        end else gap<=gap+1;
    end
endmodule

`endif

module repeat_pair(
    input wire clk,reset,active,mark,high,low,settled,
    output wire bad_edge,
    output reg bad_pair
);
    reg previous,seen,was_high;
    reg [2:0] blank;
    wire rise=high && !previous;
    wire fall=!high && previous;
    wire up,down;
    repeat_edge u(.clk(clk),.reset(reset),.active(active),.mark(mark),.arrival(rise),.fault(up));
    repeat_edge #(.FALL(1)) v(.clk(clk),.reset(reset),.active(active),.mark(mark),.arrival(fall),.fault(down));
    assign bad_edge=up || down;
    wire short_wait=blank<4;
    wire resumed=high || low;
    wire invalid=high && low;
    wire change=(high!=was_high);
    wire bad=invalid || (mark && !low) || (!seen && (high || (settled && !low))) ||
             (seen && (!resumed ? blank>=7 : (change ? short_wait : blank!=0)));
    always @(posedge clk) begin
        previous<=high;
        if(reset)bad_pair<=0;
        else if(active && bad)bad_pair<=1;
        if(reset || !active)begin
            blank<=0;
            seen<=0;
            was_high<=0;
        end else if(resumed)begin
            was_high<=high;
            seen<=1;
            blank<=0;
        end else if(seen)blank<=blank+1;
    end
endmodule

module repeat_guard(
    input wire monitor_clk,reset_n,hard_ok,arm,proof_valid,
    input wire marker,forwarded,
    input wire [2:0] high,low,
    output wire allow,qualified,
    output wire [2:0] reason
);
    wire safe=reset_n && hard_ok;
    (* async_reg="true" *) reg [1:0] start;
    always @(posedge monitor_clk or negedge safe)
        if(!safe)start<=0;
        else start<={start[0],1'b1};
    wire reset=!start[1];
    (* async_reg="true" *) reg [6:0] sample,stable;
    reg prev;
    wire mark=stable[6] && !prev;
    wire rate_ok;
    repeat_clock rate(.clk(monitor_clk),.reset(reset),.forwarded(forwarded),.qualified(rate_ok));
    assign qualified=safe && !reset && rate_ok && proof_valid;
    reg armed,active,low_key,fail;
    reg [12:0] elapsed;
    wire [2:0] edge_error,pair_error;
    // Keep the wide marker counter off the blanking decision path.
    reg settled;
    always @(posedge monitor_clk)begin
        if(reset || !active || mark)settled<=0;
        else if(elapsed[4:0]==23)settled<=1;
    end
    for(genvar k=0;k<3;k++)begin : channels
        repeat_pair phase(.clk(monitor_clk),.reset(reset),.active(active),.mark(mark),
              .high(stable[k]),.low(stable[k+3]),.settled(settled),
              .bad_edge(edge_error[k]),.bad_pair(pair_error[k]));
    end
    // The arm and proof signals come from a separate synchronous
    // sequencer. The independently observed marker follows their grant.
    // Look for a missing pulse before the end-of-frame count arrives.
    // Sample the center of the guaranteed high and low intervals.
`ifdef COUNT_ONLY
    wire missing_level=1'b0;
`else
    reg high_now,low_now;
    always @(posedge monitor_clk)begin
        high_now<=elapsed==798 || elapsed==2398 || elapsed==3998;
        low_now<=elapsed==30 || elapsed==1598 || elapsed==3198 || elapsed==4764;
    end
    wire missing_level=active && ((high_now && stable[5:0]!=6'b000111) ||
                                  (low_now && stable[5:0]!=6'b111000));
`endif
    wire late=elapsed>=4823;
    wire early=elapsed<4776;
    wire timing=(armed && late) || (active && mark && early);
    always @(posedge monitor_clk)begin
        sample<={marker,low,high};
        stable<=sample;
        prev<=stable[6];
        if(reset)begin
            elapsed<=0;
            armed<=0;
            active<=0;
            low_key<=0;
            fail<=0;
        end else begin
            low_key<=!arm;
            if(!armed && low_key && arm && qualified && stable[5:0]==0)armed<=1;
            if(armed && mark)active<=1;
            if(!armed || mark)elapsed<=0;
            else elapsed<=elapsed+1;
            if(missing_level || timing || (armed && (!proof_valid || !rate_ok)) || (armed && mark && |stable[2:0]))fail<=1;
        end
    end
    assign reason={fail,|pair_error,|edge_error};
    assign allow=safe && !reset && active && reason==0;
endmodule
`default_nettype wire
