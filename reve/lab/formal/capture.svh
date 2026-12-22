    // Check the actual ID pipeline and the disposition of a frozen bank.
    // Monitor inputs remain entirely free, including identity and commands.
    reg initial_edge=1;
    always @(posedge clk)begin
        if(initial_edge)assume(reset);
        initial_edge<=0;
        if(!initial_edge)begin
            assert(tick<=399);
            assert(history<=149);
            assert(remain<=50);
            assert(!frozen || !collecting);
            if(authorized && tick>200 && tick<=328)begin
                assert(!boot && residue==0 && session!=0);
                assert(cmd[79:48]==session && cmd[47:32]==snapshot && cmd[31:16]==events);
            end
            if(tick>=329 && tick<=384)begin
                if(frozen && push)begin
                    // The final write to the just-completed bank is legal.
                    // The bank must never be changed again before clearing.
                    if(!$past(reset))assert(into[9]==0);
                end
            end
            if(!$past(reset))begin
                if(events!=$past(events))begin
                    assert($past(tick==328 && incident && events!=65535));
                    assert(events==$past(events)+1'b1);
                end
                if($past(tick==328 && incident))begin
                    assert(pinned);
                    assert(events!=0);
                    if($past(events)!=65535)assert(events==$past(events)+1'b1);
                    else assert(events==65535);
                    assert((causes & $past(level))==$past(level));
                end
                if(snapshot!=$past(snapshot))begin
                    assert($past(tick==328 && !frozen && !collecting && snapshot!=65535));
                    assert(snapshot==$past(snapshot)+1'b1);
                end
                if(($past(frozen) && !frozen) || ($past(pinned) && !pinned))begin
                    assert($past(tick==328 && frozen && present && offer && authorized));
                    assert($past(idle && !permission && !consent && hard_ok && level==0));
                    assert($past(snapshot!=65535 && events!=65535 && op==CLEAR));
                end
                if($past(pinned) && pinned)begin
                    assert(first_slot==$past(first_slot) && first_cause==$past(first_cause));
                    assert((causes & $past(causes))==$past(causes));
                end
                if($past(frozen) && frozen)begin
                    assert(mark==$past(mark) && origin==$past(origin) && bank==$past(bank));
                    assert(extent==$past(extent) && snapshot==$past(snapshot));
                end
            end
        end
    end
