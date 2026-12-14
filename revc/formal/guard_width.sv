// Prove local counter and restart steps with the actual widths. A permit
// surviving a nonzero static upstream pattern must consume an age count.
module guard_width(input wire clk,reset,hard,proof,key,beat,input wire [11:0] pwm);
    reg [4:0] valid=0;
    always @(posedge clk) valid<={valid[3:0],1'b1};
    wire reset_n=valid[0] && !reset;
    wire permit,qualified;
    wire [3:0] reason;
    wire [4:0] elapsed;
    wire [11:0] a,b;
    pulse_guard u(clk,reset_n,hard,beat,pwm,key,proof,permit,reason,qualified,elapsed,a,b);
    wire overlap=(|(pwm[2:0]&pwm[5:3])) || (|(pwm[8:6]&pwm[11:9]));
    always @(posedge clk) begin
        if(!reset_n || !hard) assert(!permit);
        if(valid[4]) begin
            assert(elapsed<16 && a<2640 && b<2640);
            if(permit) begin
                assert(reason==0);
                assert(!$past(overlap,3));
                if(!$past(permit)) begin
                    assert($past(key && proof && qualified));
                    assert($past(!key && proof && qualified,2));
                    assert($past(pwm,3)==0);
                end else begin
                    if($past(beat,3)==$past(beat,4))
                        assert(elapsed==$past(elapsed)+1);
                    if($past(pwm[5:0],3)!=0 && $past(pwm[5:0],3)==$past(pwm[5:0],4))
                        assert(a==$past(a)+1);
                    if($past(pwm[11:6],3)!=0 && $past(pwm[11:6],3)==$past(pwm[11:6],4))
                        assert(b==$past(b)+1);
                end
            end
        end
    end
endmodule
