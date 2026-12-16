// Bind these assertions to the adapter itself. Prove the local transition
// rules after one reset clock for arbitrary input words and strobes.
reg f_started=0;
always @(posedge clk) begin
    f_started<=1;
    if(!f_started) assume(rst);
    if(f_started) begin
        assert(!(ready && |fault));
        if($past(rst)) begin
            assert(!ready && !fault && next_slot==0 && remaining==0 && pending==0);
        end else begin
            if($past(|fault)) assert(fault==$past(fault) && !ready);
            if($past(strobe && (sample_u==0 || sample_u==4095 ||
                     sample_v==0 || sample_v==4095 || sample_w==0 || sample_w==4095 ||
                     second_u==0 || second_u==4095 || second_v==0 || second_v==4095)))
                assert(|fault);
            if($past(strobe && (locked || next_slot!=slot || ready ||
                      next_slot==6 || remaining!=0))) assert(|fault);
            if($past(!strobe && next_slot>0 && next_slot<6)) assert(|fault);
            if($past(next_slot==6 && (|overflow || |(suspicious&pending) || immediate)))
                assert(|fault);
            if(!$past(|fault) && !$past(rst)) begin
                if(!$past(locked || strobe) && $past(remaining)==1) assert(ready);
                if(ready) assert(!$past(locked || strobe) && $past(remaining)==1);
                if(!$past(locked) && $past(strobe && slot==next_slot && next_slot<6 &&
                        !ready && remaining==0 && !clipped)) begin
                    assert(!fault);
                    assert(next_slot==$past(next_slot)+1);
                end
            end
        end
        assert(next_slot<=6 && remaining<=20);
        if(remaining!=0) assert(next_slot==0);
        if(ready) assert(next_slot==0 && remaining==0);
    end
end
