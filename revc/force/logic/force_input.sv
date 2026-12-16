// Candidate six-group current adapter for offline experiments.
// All five converter words in one group must represent the same instant.
// The caller presents a completed buffer in six consecutive clocks.
// No physical converter, bus or missing-buffer deadline is implemented.
`default_nettype none

module force_word(
    input wire clk,rst,load,divide,physical,
    input wire signed [16:0] value,
    output wire signed [15:0] word_out,
    output wire too_big
);
    // The first phase may have the three-phase mean removed. All
    // numerators include a factor of three for the common data format.
    // 20 Q15 units per count on the normalized reference or 22 on
    // a 150 mV/A input with 3.3 V reference. Six readings and the
    // shared factor of three give multipliers of 10/9 and 11/9.
    // Round to nearest. Division by nine has no ties for integer inputs.
    wire [16:0] magnitude=value[16] ? -$unsigned(value) : $unsigned(value);
    wire [19:0] in_word={magnitude,3'b0}+{2'b0,magnitude,1'b0}+20'd4+
                         (physical ? {3'b0,magnitude} : 20'd0);
    assign too_big = in_word >= (value[16] ? 20'd294921 : 20'd294912);
    reg [19:0] bits;
    reg [3:0] rem9;
    reg negative;
    wire [4:0] whole={rem9,bits[19]};
    wire take=whole>=5'd9;
    wire [4:0] difference=take ? whole-5'd9 : whole;
    always @(posedge clk) begin
        if(rst) begin
            bits<=0; rem9<=0; negative<=0;
        end else if(load) begin
            bits<=in_word;
            rem9<=0;
            negative<=value[16];
        end else if(divide) begin
            bits<={bits[18:0],take};
            rem9<=difference[3:0];
        end
    end
    assign word_out=negative ? -$signed(bits[15:0]) : $signed(bits[15:0]);
endmodule

module force_input(
    input wire clk,rst,locked,strobe,
    input wire [2:0] slot,
    input wire [11:0] sample_u,sample_v,sample_w,second_u,second_v,
    input wire center,nearest,physical,
    input wire [15:0] turn_in,
    output wire signed [15:0] word_u,word_v,word_w,
    output reg [15:0] turn_out,
    output reg [4:0] fault,
    output reg ready
);
    reg [2:0] next_slot;
    reg [4:0] remaining;
    reg [2:0] pending;
    reg signed [16:0] a,b,c,aw,bw;
    reg remove_mean,eleven;
    wire signed [16:0] sum=a+b+c;
    wire signed [16:0] ua=a+(a<<<1)-(remove_mean ? sum : 17'sd0);
    wire signed [16:0] ub=b+(b<<<1);
    wire signed [16:0] uc=c+(c<<<1);
    wire [2:0] overflow;
    wire load=next_slot==6 && fault==0;
    wire divide=remaining!=0 && fault==0;
    force_word ca(clk,rst,load,divide,eleven,ua,word_u,overflow[0]);
    force_word cb(clk,rst,load,divide,eleven,ub,word_v,overflow[1]);
    force_word cc(clk,rst,load,divide,eleven,uc,word_w,overflow[2]);

    function automatic signed [16:0] shifted(input [11:0] v);
        shifted=$signed({5'b0,v})-17'sd2048;
    endfunction
    function automatic rail(input [11:0] v);
        rail=(v==0 || v==12'hfff);
    endfunction
    function automatic [23:0] mag(input signed [16:0] v);
        mag={7'd0,(v[16] ? -$unsigned(v) : $unsigned(v))};
    endfunction
    wire clipped=rail(sample_u)||rail(sample_v)||rail(sample_w)||rail(second_u)||rail(second_v);
    // Compare raw sums before subtracting any mean. The thresholds are
    // the rational equivalents of Revision C's calibrated float checks.
    wire [23:0] da=mag(a-aw),db=mag(b-bw);
    wire [23:0] ax=mag(aw),bx=mag(bw);
    wire [27:0] unit=eleven ? 28'd11 : 28'd10;
    wire [2:0] suspicious;
    assign suspicious[0]=da*unit*28'd80 > 28'd78720+ax*unit*28'd5;
    assign suspicious[1]=db*unit*28'd80 > 28'd78720+bx*unit*28'd5;
    assign suspicious[2]=mag(sum)*unit*28'd128 > 28'd251520+unit*(mag(a)+mag(b)+mag(c));
    wire immediate=(da*unit*28'd40 > 28'd157320+ax*unit*28'd5) ||
                   (db*unit*28'd40 > 28'd157320+bx*unit*28'd5);
    wire repeated=|(suspicious&pending);
    wire partial=(next_slot!=0 && next_slot!=6);
    wire invalid=(strobe && (locked || slot!=next_slot || load || divide || ready)) ||
                 (partial && !strobe) ||
                 (locked && (partial || load || divide || ready));
    always @(posedge clk) begin
        ready<=0;
        if(rst) begin
            next_slot<=0; remaining<=0; pending<=0; fault<=0;
            a<=0; b<=0; c<=0; aw<=0; bw<=0;
            turn_out<=0; remove_mean<=0; eleven<=0;
        end else if(fault==0) begin
            if(invalid) fault<=5'b00001;
            else if(strobe) begin
                if(clipped) fault<=5'b00010;
                else begin
                    a<=(slot==0 ? 17'sd0 : a)+shifted(sample_u);
                    b<=(slot==0 ? 17'sd0 : b)+shifted(sample_v);
                    c<=(slot==0 ? 17'sd0 : c)+shifted(sample_w);
                    aw<=(slot==0 ? 17'sd0 : aw)+shifted(second_u);
                    bw<=(slot==0 ? 17'sd0 : bw)+shifted(second_v);
                    if(slot==5) begin
                        turn_out<=turn_in+(nearest ? 16'd32 : 16'd0);
                        remove_mean<=center; eleven<=physical;
                    end
                    next_slot<=next_slot+1'b1;
                end
            end else if(load) begin
                fault<={|overflow,repeated,immediate,2'b00};
                pending<=suspicious;
                remaining<=5'd20;
                next_slot<=0;
            end else if(divide) begin
                remaining<=remaining-1'b1;
                if(remaining==1) ready<=1;
            end
        end
    end
endmodule
`default_nettype wire
