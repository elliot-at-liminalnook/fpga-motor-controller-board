    // Count up since the last authorization. Remain saturated on timeout.
    reg first=1;
    reg [15:0] elapsed;
    always @(posedge clk) begin
        first<=0;
        if(first)assume(reset);
        if(reset || !consent)elapsed<=47992;
        else if(accepted)elapsed<=0;
        else if(elapsed<47992)elapsed<=elapsed+1'b1;
        if(!first) begin
            assert(within_time==(elapsed<47991));
            assert(elapsed<=47992);
            assert({1'b0,elapsed}+{1'b0,remain}==47992);
        end
    end
