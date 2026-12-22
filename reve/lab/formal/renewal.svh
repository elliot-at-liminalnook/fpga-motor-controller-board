    // A 60-period monitor cannot begin another read in 1536 clocks.
    // Exclude only a second launch while the preceding read is underway.
    // Installation data and clock quality may be wrong.
    reg seen=0;
    wire [1:0] serial_total={1'b0,prior}+{1'b0,increment}+{1'b0,carry};
    always @(posedge clk)begin
        if(!seen)assume(reset);
        seen<=1;
        if(seen)begin
            assume(!launch || !reading);
            assert(slot<60 && phase<=1536);
            assert(blocked==(expired || !qualified));
            if(reading)assert(select);
            if(shift_clock)assert(select);
            if(renew)begin
                assert(qualified && !blocked && !waiting && pulse && slot==59);
                assert(phase==1536 && crc==32'hdebb20e3);
                assert(!overflow && !rejected);
            end
            if(bit_time && stored)begin
                assert({propagate,value}==serial_total);
                if(index<96)assert(!increment && !carry && value==prior);
                if(index>=96 && index<128)assert(increment==(index==96));
                if(index>=128)assert(increment==((64'd1000>>(index-128))&1));
            end
            if($past(reset))begin
                assert(first && slot==0 && !expired && !waiting && !renew);
            end else begin
                if($past(expired || !qualified))assert(expired);
                if($past(due))begin
                    assert(!first && slot==0);
                    assert(waiting==!$past(renew));
                    if($past(waiting || (!renew && first)))assert(expired);
                end
                if($past(overflow))assert(overflow);
                if($past(rejected && !launch))assert(rejected);
                if($past(bit_time && bad_bit))assert(rejected);
                if($past(launch))begin
                    assert(!phase && !rejected && !carry && select);
                    assert(crc==32'hffffffff);
                end
            end
        end
    end
