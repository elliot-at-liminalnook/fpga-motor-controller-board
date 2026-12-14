// One transition from any register combination. No motion hypothesis.
// This local proof does not assert that the inputs represent the shaft.
reg proof_started=0;
wire [31:0] width_ref=span;
wire [31:0] tick_ref={19'b0,age}+1;
wire [11:0] next_count=reverse ? last-12'd1 : last+12'd1;
wire gap_ref=(tick_ref*2>width_ref+6);
wire soon_ref=(tick_ref*8+24<width_ref);
wire enabled_ref=active && seen>=5 && width_ref>=256 &&
                 width_ref<=15360 && width_ref<=span_limit;
wire over_ref=enabled_ref && (gap_ref ||
               ((rotor!=last) && ((rotor!=next_count) || soon_ref)));
wire [31:0] sum_ref=tick_ref+a+b+c;
always @(posedge clk) begin
    proof_started<=1;
    assert(watching==enabled_ref);
    if(proof_started) begin
        assert(last==$past(rotor));
        if($past(reset)) assert(!fault);
        else assert(fault==($past(fault) || $past(over_ref)));
        if($past(reset || !active || (age==8191))) begin
            assert(seen==0);
            assert(age==0);
            assert(span==0);
        end
        if($past(!reset && active && age<8191 && rotor==last)) begin
            assert(age==$past(tick_ref));
            assert(span==$past(span));
        end
        if($past(!reset && active && age<8191 && (rotor==next_count))) begin
            assert(span==$past(sum_ref));
            assert(age==0);
            assert(a==$past(tick_ref) && b==$past(a) && c==$past(b));
        end
    end
end
