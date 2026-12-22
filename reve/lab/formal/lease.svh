    // Cross-check a countdown with an elapsed-time limit. A held high
    // is only a single renewal, even when it spans many complete periods.
    reg first=1;
    reg [7:0] elapsed=0;
    reg armed=0;
    reg past_low=0;
    wire pulse=!first && consent && renew && past_low;
    always @(posedge clk)begin
        if(first)assume(reset);
        first<=0;
        past_low<=!renew && !reset && consent;
        if(reset || !consent)begin elapsed<=0;armed<=0;end
        else if(pulse)begin elapsed<=0;armed<=1;end
        else if(armed && finish && elapsed<LIMIT)elapsed<=elapsed+1'b1;
        if(!first)begin
            assert(update==pulse);
            if(fresh)assert(armed && consent && elapsed<LIMIT);
            if(armed && elapsed==LIMIT-1 && finish && !pulse)assert(!fresh);
            if(!finish && !reset && armed && consent && elapsed<LIMIT)assert(fresh);
            cover(fresh && elapsed==LIMIT-1);
        end
    end
