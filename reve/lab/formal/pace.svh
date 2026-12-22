    reg used=0;
    always @(posedge clk) begin
        if(!used) assume(reset);
        used<=1;
        if(used)begin
            assert(!(add && sub));
            if(extend || shorten)assert(tick==390 && !(extend && shorten));
            if(!reset)begin
                if($past(reset))assert(!drift && !extend && !shorten && total==0 && count==0);
                else begin
                    if($past(drift))assert(drift);
                    if($past(tick==390))begin
                        assert(!extend && !shorten);
                        if($past(extend && total>=16) || $past(shorten && total<=-16))
                            assert(drift);
                        if(!$past(drift) && !drift)begin
                            if($past(extend))assert(total==$past(total)+7'sd1);
                            else if($past(shorten))assert(total==$past(total)-7'sd1);
                            else assert(total==$past(total));
                        end
                    end
                    if($past(tick==399))begin
                        if($past(count)==59)assert(total==0 && count==0);
                        else assert(total==$past(total) && count==$past(count)+1'b1);
                    end else begin
                        assert(count==$past(count));
                        if(!$past(tick==390))assert(total==$past(total));
                    end
                end
            end
            assert(count<60);
            if(!error)assert(total>=-16 && total<=16);
        end
    end
