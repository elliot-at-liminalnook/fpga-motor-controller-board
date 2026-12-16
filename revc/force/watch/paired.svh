// Local properties at the accepted-frame boundary. External independent
// sensing, fail-safe power paths and the external clock are assumptions.
reg started=0;
wire signed [31:0] diff_h={{16{h[15]}},h}-$signed({{16{target_h[15]}},target_h});
wire signed [31:0] diff_e={{16{e[15]}},e}-$signed({{16{target_e[15]}},target_e});
always @(posedge clk)begin
    started<=1;
    if(!started)assume(reset);
    if(started)begin
        assert(slot<10);
        if(energise || admit)begin
            assert(!reset && running && stop_ok && rails_ok && support_ok && power_ok);
            assert(time_ok && acquisition_ok && epoch_ok);
            assert(boot==session && bound==profile_limit && bound>0 && bound<=9830);
        end
        if(admit)begin
            assert(cmd_valid && cmd_boot==boot && sequence_id==frame);
            assert(frame<8000 && (slot==0)==judge_valid);
            if(slot==0)assert(judge_boot==boot && through==frame+10);
            assert(diff_h>=-1 && diff_h<=1 && diff_e>=-1 && diff_e<=1);
            assert(h<=top_h && h>=-top_h && e<=9830 && e>=-9830);
            assert(target_h<=top_h && target_h>=-top_h && target_e<=9830 && target_e>=-9830);
        end
        if(!running)assert(!loaded && frame==0 && slot==0 && !selected_h && !selected_e);
        if(running)begin
            assert(!tested && session!=0 && bound>0 && bound<=9830);
            assert(frame<=8000);
        end
        if(tested && !$past(tested))begin
            assert($past(!running && !manual && !old_test && test_pass && live));
            assert(checked_boot==$past(boot) && checked_cap==$past(profile_limit));
        end
        if($past(reset || !live || (running && !admit)))begin
            assert(!running && !tested && !loaded && !selected_h && !selected_e);
        end
        if(running && !$past(running))begin
            assert($past(manual && !old_manual && tested && !test_pass && live));
            assert($past(boot>session && !cmd_valid && !judge_valid));
            assert(session==$past(boot) && session==$past(checked_boot));
            assert(bound==$past(profile_limit) && bound==$past(checked_cap));
            assert(frame==0 && slot==0 && !loaded);
        end
        if(loaded)begin
            assert($past(admit));
            assert(selected_h==$past(h) && selected_e==$past(e));
            assert(frame==$past(frame)+1);
            assert(session==$past(session));
            if($past(slot)==9)assert(slot==0);
            else assert(slot==$past(slot)+1);
        end
        if($past(admit))begin
            assert(loaded && running);
            assert(held_h==$past(target_h) && held_e==$past(target_e));
        end
    end
end
