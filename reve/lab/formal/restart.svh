    // Clock-sampled properties. No assumptions on combinations of events
    // other than reset on the first sampled clock.
    reg live=0;
    reg [5:0] completed=0;
    reg requested=0,granted=0,unpressed=0,tapped=0;
    reg was_fault=0;
    wire observed_failure=broken || (observation && alarm!=0);
    wire down=reset || !command_ok || !hard_ok || observed_failure;
    always @(posedge clk)begin
        if(!live)assume(reset);
        live<=1;
        if(down)begin
            completed<=0;requested<=0;granted<=0;unpressed<=0;tapped<=0;
        end else begin
            if(observation && completed<FILL)completed<=completed+1'b1;
            if(test_start)begin
                requested<=!proof && completed!=0;
                granted<=0;unpressed<=0;tapped<=0;
            end else if(!proof)begin
                if(granted)requested<=0;
                granted<=0;unpressed<=0;tapped<=0;
            end else if(!granted)begin
                if(requested && grant)granted<=1;
            end else if(completed==FILL)begin
                if(!ack)unpressed<=1;
                if(ack && unpressed)tapped<=1;
            end
        end
        if(live)begin
            if(!hard_ok || reset)assert(!permit);
            if(permit)begin
                assert(completed==FILL);
                assert(requested && granted && unpressed && tapped);
                assert($past(!down && proof && !test_start));
            end
            if($past(down))assert(!permit);
            if(!$past(permit) && permit)assert($past(finish && pending));
            if($past(reason!=0 && !reset) && !running)assert(reason==$past(reason));
            if($past(!reset && reason==0 && observation && alarm!=0))
                assert(reason[11:0]==$past(alarm));
            if(eligible)assert(history_ok && proof && requested && granted);
            if($past(permit && !reset && observed_failure))was_fault<=1;
            if(reset)was_fault<=0;
            cover(permit);
            cover(permit && was_fault);
        end
    end
