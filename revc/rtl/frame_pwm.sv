// Revision C experiment. A fixed control frame may contain several
// carrier cycles. Retain the 900-count controller and distribute fractions
// amongst complete PWM cycles. Each phase limits both near-rail commands.
`default_nettype none
module frame_pwm #(
    parameter integer MULT=2,
    parameter integer BLANK=1,
    parameter integer LOOK=5,
    parameter integer DISTRIBUTE=1,
    parameter integer FLOOR=72
)(
    input wire clk,rst,run,
    input wire [10:0] cmp_a,cmp_b,cmp_c,
    output wire [2:0] inh,inl,
    output wire sample,valley
);
    localparam integer HALF=900/MULT;
    localparam integer LOWER=(FLOOR+MULT-1)/MULT;
    localparam integer UPPER=HALF-LOWER;
    generate if(MULT<1 || MULT>5 || MULT*HALF!=900 || LOOK<=BLANK ||
             LOWER<=LOOK || UPPER<=LOWER) begin:unsupported
        frame_pwm_invalid_configuration invalid_setting();
    end endgenerate
    wire [10:0] demand[0:2];
    assign demand[0]=cmp_a;
    assign demand[1]=cmp_b;
    assign demand[2]=cmp_c;
    wire [10:0] command[0:2];
    for(genvar j=0;j<3;j=j+1) begin:leg
        reg [2:0] residual;
        wire [10:0] limited=demand[j]<LOWER*MULT ? LOWER*MULT :
                             demand[j]>UPPER*MULT ? UPPER*MULT : demand[j];
        wire [11:0] total=limited+(DISTRIBUTE ? residual : MULT/2);
        assign command[j]=total/MULT;
        // At valley the carrier just accepted the compare and the
        // controller holds the same demand for one following tick.
        always @(posedge clk) begin
            if(rst || !run) residual<=0;
            else if(valley) residual<=total%MULT;
        end
    end
    wire [2:0] hi,lo;
    pwm3 #(.HALF(HALF),.DEAD(BLANK),.MIN_CMD(LOOK)) driver(
        .clk(clk),.rst(rst),.run(run),
        .cmp_a(command[0]),.cmp_b(command[1]),.cmp_c(command[2]),
        .inh(hi),.inl(lo),.sample(sample),.valley(valley));
    assign inh=run && !rst ? hi : 0;
    assign inl=run && !rst ? lo : 0;
endmodule
