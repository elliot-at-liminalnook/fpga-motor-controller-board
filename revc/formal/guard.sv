// Unconstrained inputs at the monitor clock boundary. Check edge history in
// the external timebase, independently of internal synchronizer counters.
module guard_check(input wire clk,reset,healthy,proof,key,beat,input wire [11:0] pwm);
    localparam QUICK=4, SLOW=8, COUNT=3;
    localparam FW=$clog2(QUICK+1), MW=$clog2(SLOW+1);
    reg [3:0] started=0;
    always @(posedge clk) started<={started[2:0],1'b1};
    wire reset_n=started[0] && !reset;
    wire permit,qualified;
    wire [3:0] reason;
    wire [FW-1:0] elapsed;
    wire [MW-1:0] elapsed_a,elapsed_b;
    pulse_guard #(.QUICK(QUICK),.MAX_PATTERN(SLOW),.QUALIFY(COUNT)) g(
        clk,reset_n,healthy,beat,pwm,key,proof,permit,reason,qualified,elapsed,elapsed_a,elapsed_b);
    reg [4:0] gap=0,a=0,b=0;
    reg [11:0] seen;
    reg prev;
    wire overlap=(|(pwm[2:0]&pwm[5:3])) || (|(pwm[8:6]&pwm[11:9]));
    reg was_on=0;
    reg tripped=0;
    always @(posedge clk) begin
        if(!reset_n || !healthy) begin
            assert(!permit);
            gap<=0; a<=0; b<=0;
        end else begin
            if(prev!=beat) gap<=0;
            else if(gap<31) gap<=gap+1'b1;
            if(pwm[5:0]==0 || pwm[5:0]!=seen[5:0]) a<=0;
            else if(a<31) a<=a+1'b1;
            if(pwm[11:6]==0 || pwm[11:6]!=seen[11:6]) b<=0;
            else if(b<31) b<=b+1'b1;
        end
        if(started[3]) begin
            if(gap>=QUICK+3 || a>=SLOW+3 || b>=SLOW+3) assert(!permit);
            if(permit && !$past(permit)) begin
                assert($past(key && proof && qualified));
                assert($past(!key && proof && qualified,2));
                assert($past(pwm,3)==0);
            end
            if($past(overlap,3)) assert(!permit);
            if(permit) assert(reason==0);
            assert(elapsed<QUICK && elapsed_a<SLOW && elapsed_b<SLOW);
            if(permit) was_on<=1;
            if(was_on && !permit && reason!=0) tripped<=1;
            cover(permit);
            cover(tripped && permit);
            cover(reason==1);
            cover(reason==2);
            cover(reason==4);
            cover(reason==8);
        end
        seen<=pwm;
        prev<=beat;
    end
endmodule
