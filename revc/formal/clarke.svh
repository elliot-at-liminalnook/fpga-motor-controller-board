// Independent full-width subtraction. Capture both source operands as
// sampled at pipeline step 2. Other inputs may change freely afterwards.
reg seen_reset=0;
reg signed [26:0] expected0,expected1,expected2;
always @(posedge clk) begin
    if(rst) seen_reset<=1;
    expected0<=$signed({{11{ib[15]}},ib})-$signed({{11{ic[15]}},ic});
    expected1<=expected0;
    expected2<=expected1;
    if(seen_reset && oh[5] && !rst) begin
        assert(dsp_a==expected2);
        assert(mb_n==18'sd18919);
        cover(mul_checked && !mul_bad && expected2==27'sd65535);
        cover(mul_checked && !mul_bad && expected2==-27'sd65535);
    end
end
