// Comparison lemma for one fixed reader. Each event spans 1200 clocks.
// Bound only the net quadrature count, independent of actual motor speed.
module alias_check(input wire clk,reset,same,fine,input wire signed [15:0] change);
    localparam WIDTH=12;
    reg init=1;
    reg [15:0] full;
    reg [WIDTH-1:0] small_count;
    reg [2:0] stable;
    reg ended;
    wire [15:0] next_full=full+change;
    wire [WIDTH-1:0] next_small=small_count+change[WIDTH-1:0];
    wire bad_full=next_full>=5 && next_full<=65531;
    wire bad_small=next_small>=5 && next_small<=((1<<WIDTH)-5);
    wire ready=stable>=(fine?3:2);
    always @(posedge clk)begin
        if(init)assume(reset);
        init<=0;
        assume(change>=-1200 && change<=1200);
        if(reset)begin
            full<=0;small_count<=0;stable<=0;ended<=0;
        end else if(!ended)begin
            if(stable==0 || !same)begin
                full<=0;small_count<=0;stable<=1;
            end else begin
                if(ready)begin
                    assert(bad_full==bad_small);
                    if(bad_full)ended<=1;
                end
                full<=next_full;small_count<=next_small;
                if(stable<4)stable<=stable+1'b1;
            end
        end
        if(!init && !ended)begin
            assert(stable<=4);
            assert(small_count==full[WIDTH-1:0]);
            if(stable<=1)assert(full==0);
            if(stable==2)assert(full<=1200 || full>=65536-1200);
            if(stable==3)assert(full<=2400 || full>=65536-2400);
            if(stable==4)assert(full<=4 || full>=65536-4);
        end
    end
endmodule
