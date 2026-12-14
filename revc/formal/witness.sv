`default_nettype none
module compare_proof(
    input wire signed [15:0] a,b
);
    wire [16:0] d;
    wire minor,major;
    current_difference dut(a,b,d,minor,major);
    // Ordered unsigned encoding avoids any dependence on the signed
    // subtraction and absolute value used by the implementation.
    wire [15:0] u=a^16'h8000;
    wire [15:0] v=b^16'h8000;
    wire [16:0] expected=u>=v ? u-v : v-u;
    wire [16:0] magnitude=v>=32768 ? v-32768 : 32768-v;
    always @* begin
        assert(d==expected);
        assert(minor==(expected>328+magnitude/16));
        assert(major==(expected>1311+magnitude/8));
        assert(!major || minor);
    end
endmodule

module witness_proof(input wire clk,reset,check,enabled,valid,use_sum,
                     input wire [2:0] channels,input wire [7:0] seq,
                     input wire [47:0] primary,reference);
    wire [3:0] fault;
    wire [2:0] suspect,severe;
    wire [16:0] largest;
    wire unbalanced;
    witness dut(clk,reset,check,enabled,valid,channels,use_sum,seq,primary,reference,
                fault,suspect,severe,largest,unbalanced);
    reg past=0;
    reg [2:0] before_bad;
    reg before_sum,watched;
    reg [7:0] last;
    wire enabled_test=enabled && check && !reset;
    wire stale=watched && seq!=(last+8'd1);
    wire [3:0] causes={|channels && (!valid || stale),use_sum && unbalanced && before_sum,
                       |(severe & channels),|(before_bad & suspect & channels)};
    reg [3:0] wanted;
    always @(posedge clk) begin
        if(!past) assume(reset);
        past<=1;
        if(past) begin
            assert(fault==wanted);
            if(!$past(reset)) assert(($past(fault)&fault)==$past(fault));
            if($past(enabled_test && |channels && !valid)) assert(fault[3]);
            if($past(enabled_test && |(severe & channels))) assert(fault[1]);
            if($past(reset)) assert(fault==0);
            cover(fault==1);
            cover(fault==2);
            cover(fault==4);
            cover(fault==8);
            cover(watched && last==8'hff && seq==0 && valid && enabled_test &&
                  |channels && causes==0 && fault==0);
        end
        if(reset) begin
            before_bad<=0; before_sum<=0; watched<=0; last<=0; wanted<=0;
        end else begin
            if(check) begin
                before_bad<=enabled ? suspect & channels : 0;
                before_sum<=enabled && unbalanced && use_sum;
                watched<=enabled && channels!=0;
                last<=seq;
            end
            if(enabled_test) wanted<=fault | causes;
            else wanted<=fault;
        end
    end
endmodule

module sum_proof(input wire clk,input wire [47:0] primary);
    wire alert;
    witness dut(.clk(clk),.reset(1'b1),.check(1'b0),.enabled(1'b0),.valid(1'b0),
                .channels(3'd0),.use_sum(1'b1),.sequence_id(8'd0),.primary(primary),
                .reference(48'd0),.unbalanced(alert));
    wire [16:0] pos[0:2],neg[0:2];
    for(genvar j=0;j<3;j=j+1) begin:q
        wire [15:0] a=primary[16*j+:16];
        assign pos[j]=a[15]?0:a;
        assign neg[j]=a[15]?65536-a:0;
    end
    wire [19:0] P=pos[0]+pos[1]+pos[2];
    wire [19:0] N=neg[0]+neg[1]+neg[2];
    wire [19:0] gap=P>N?P-N:N-P;
    always @* assert(alert==(gap>655+(P+N)/128));
endmodule
`default_nettype wire
