// Proof inside e_rim_step. Arbitrary accepted words and phase inputs.
// No spacing assumption on take. Alarm checks apply to legal spacing
// and remain conservative if an extra observation lands in the pipeline.
reg begun=0;
wire [6:0] extent={1'b0,up}+{1'b0,down};
wire signed [8:0] independent_up=$signed({3'b000,up})+$signed({{2{delta[6]}},delta});
wire signed [8:0] independent_down=$signed({3'b000,down})-$signed({{2{delta[6]}},delta});
always @(posedge clk)begin
    if(!begun)assume(reset);
    begun<=1;
    if(begun)begin
        if(!$past(reset) && |$past(fault))assert(fault==$past(fault));
        if(!$past(reset) && !$past(|fault))begin
            if($past(take && (pending || armed || !valid || count>=3200)))assert(|fault);
            if($past(armed && (independent_up>44 || independent_down>44)))assert(|fault);
            if($past(pending && move==2))assert(|fault);
        end
        if(!(|fault))begin
            assert(extent<=44);
            assert(!pending || !armed);
            if(armed)assert(delta>=-31 && delta<=31);
            if(primed)assert(history);
        end
        cover(fault==16);
        cover(primed && up>=25 && !fault);
    end
end
