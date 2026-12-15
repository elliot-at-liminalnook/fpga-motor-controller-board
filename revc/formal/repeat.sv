// Instrumentation exposes the original counter and the offset counter.
// Both see unconstrained edge and marker arrivals after an initial reset.
module repeat_proof(input wire clk,clear,enable,mark,arrival);
    reg started=0;
    wire reset=clear || !started;
    always @(posedge clk)started<=1;
    for(genvar j=0;j<2;j++)begin : checks
        wire ref_fail,small_fail;
        wire [10:0] elapsed,phase;
        wire [1:0] ref_count,small_count;
        ordinary #(.FALL(j)) a(clk,reset,enable,mark,arrival,ref_fail,elapsed,ref_count);
        offset #(.FALL(j)) b(clk,reset,enable,mark,arrival,small_fail,phase,small_count);
        wire [10:0] bias=j!=0 && ref_count==2 ? 11'd444:11'd446;
        wire [10:0] shadow=elapsed+bias;
        always @(posedge clk)if(started)begin
            assert(ref_count==small_count);
            assert(ref_fail==small_fail);
            if(!ref_fail && ^ref_count)begin
                assert(phase==shadow);
                if(j!=0 && ref_count==2)assert(elapsed<=1604);
                else assert(elapsed<=1602);
            end
            if(!$past(reset))begin
                if($past(ref_fail))assert(ref_fail);
                if($past(enable))begin
                    if($past(mark && (ref_count!=3 || arrival)))assert(ref_fail);
                    if($past(arrival && ref_count==3))assert(ref_fail);
                    if($past(^ref_count))begin
                        if($past(j!=0 && ref_count==2))begin
                            if($past(elapsed>=1604 || (arrival && elapsed<1595)))assert(ref_fail);
                        end else if($past(elapsed>=1602 || (arrival && elapsed<1597)))assert(ref_fail);
                    end
                end
            end
            cover(enable && ref_count==1 && !ref_fail && phase!=0);
            cover(ref_fail && small_fail);
        end
    end
endmodule
