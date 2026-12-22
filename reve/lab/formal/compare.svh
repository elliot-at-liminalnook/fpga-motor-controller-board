    // One transaction, arbitrary signed input words. Extend to 32 bits
    // before summing. Check all thresholds including the half-turn.
    reg [3:0] sample_age=0;
    wire signed [31:0] su={{16{u[15]}},u};
    wire signed [31:0] sv={{16{v[15]}},v};
    wire signed [31:0] sw={{16{w[15]}},w};
    wire signed [31:0] xu={{16{du[15]}},du};
    wire signed [31:0] xv={{16{dv[15]}},dv};
    wire signed [31:0] total=su+sv+sw;
    wire signed [31:0] dif_u=su-xu,dif_v=sv-xv;
    wire [15:0] d=primary_angle-witness_angle;
    wire [11:0] reference_alarm={
        transport_error,
        reference>3151 || reference<3055,
        1'b0,jump,repeated_emf,
        d>4608 && d<65536-4608,
        2'b00,
        copy_clip || xu< -24564 || xu>24552 || xv< -24564 || xv>24552,
        dif_u>144 || dif_u< -144 || dif_v>144 || dif_v< -144,
        total>72 || total< -72,
        clipped || su< -24564 || su>24552 || sv< -24564 || sv>24552 || sw< -24564 || sw>24552
    };
    reg [11:0] initial_alarm;
    always @(posedge clk)begin
        assume(reset==(sample_age==0));
        assume(accept==(sample_age==1));
        if(accept)initial_alarm<=reference_alarm;
        if(sample_age<9)sample_age<=sample_age+1'b1;
        if(sample_age>0)assert(ready==(sample_age==7));
        if(sample_age==7)begin
            cover(ready && initial_alarm==0);
            cover(ready && initial_alarm==12'hdcf);
            assert(violations==initial_alarm);
        end
    end
