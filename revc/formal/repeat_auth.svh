    // Assertions bound inside repeat_guard. Assume a startup reset only.
    reg [3:0] history=0;
    always @(posedge monitor_clk)begin
        if(!history[0])assume(!reset_n);
        history<={history[2:0],1'b1};
        if(history[2])begin
            if(!safe || reset || reason!=0)assert(!allow);
            if(active)assert(armed);
            if($past(reset))assert(!armed && !active && !allow);
            if(!$past(reset))begin
                if($past(reason)!=0)assert((reason & $past(reason))==$past(reason));
                if($past(armed && (!proof_valid || !rate_ok)))assert(!allow);
                if($past(active && |(stable[2:0] & stable[5:3])))assert(!allow);
                if($past(armed && elapsed>=4823))assert(!allow);
                if($past(active && mark && elapsed<4776))assert(!allow);
                if($past(armed))assert(armed);
                if($past(active))assert(active);
                if(armed && !$past(armed))begin
                    assert($past(arm && low_key && qualified && stable[5:0]==0));
                    assert(!$past(arm,2));
                end
                if(active && !$past(active))assert($past(armed && mark));
            end
            if(!reset && !$past(reset))assert(low_key==!$past(arm));
        end
    end
