// Exercise actual state transitions with a concrete good input and a
// shared error that survives centring in the raw fault check.
reg [6:0] f_age=0;
always @(posedge clk) begin
    if(f_age!=7'h7f) f_age<=f_age+1;
    assume(rst==(f_age==0));
    assume(!locked && center && nearest);
    assume(strobe==(f_age>=1 && f_age<=6 || f_age>=29 && f_age<=34));
    if(strobe) assume(slot==(f_age<29 ? f_age-1 : f_age-29));
    assume(sample_u==2060 && sample_v==2060 && sample_w==2060 &&
           second_u==2060 && second_v==2060);
    cover(ready && !fault && word_u==0);
    cover(fault==5'd8);
end
