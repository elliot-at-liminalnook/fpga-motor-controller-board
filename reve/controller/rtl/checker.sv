// Period-level checks on already sampled, centered streams. Each token is
// assumed complete in this clock domain. Values are not gate commands.
`default_nettype none
module e_compare (
    input wire clk, reset,
    input wire accept,
    input wire [15:0] primary_angle, witness_angle,
    input wire signed [15:0] u,v,w,du,dv,
    input wire [15:0] reference,
    input wire clipped, flat, jump, repeated_emf, copy_clip, transport_error,
    output reg ready,
    output reg [11:0] violations
);
    function automatic [15:0] dist16(input [15:0] offset);
        dist16=offset[15] ? 16'd0-offset : offset;
    endfunction
    function automatic outside(input signed [15:0] x);
        outside=(x< -16'sd24564 || x>16'sd24552);
    endfunction
    // Put a single read at a time on the history RAM. Unfilled entries
    // are ignored. Reinitialization must start a new qualification period.
    reg [31:0] prior [0:63];
    reg [5:0] pos,age;
    reg [31:0] first,word,retired;
    reg [2:0] phase;
    wire [15:0] gap=primary_angle-witness_angle;
    wire [5:0] index=pos-((phase==1) ? 6'd12 : 6'd48);
    wire [31:0] back=age<((phase==2)?6'd12:6'd48) ? first : retired;
    reg [15:0] moved,slip12,slip48;
    reg [11:0] flags;
    reg no_change;
    reg signed [16:0] pair0,pair1,pair2;
    reg signed [15:0] last;
    reg signed [17:0] zero;
    always @(posedge clk) begin
        if(accept && phase==0) prior[pos]<={primary_angle,gap};
        retired<=prior[index];
    end
    always @(posedge clk) begin
        ready<=0;
        if(reset) begin
            age<=0;pos<=0;phase<=0;violations<=0;
        end else if(accept && phase!=0) begin
            ready<=1;violations<=12'h800;
            pos<=0;age<=0;phase<=0;
        end else case(phase)
            0:if(accept) begin
                word<={primary_angle,gap};
                if(age==0)first<={primary_angle,gap};
                pair0<=u+v;last<=w;pair1<=u-du;pair2<=v-dv;
                flags[0]<=clipped || outside(u) || outside(v) || outside(w);
                flags[3]<=copy_clip || outside(du) || outside(dv);
                flags[7]<=repeated_emf;
                flags[8]<=jump;
                flags[10]<=reference<16'd3055 || reference>16'd3151;
                flags[11]<=transport_error;
                no_change<=flat;
                phase<=1;
            end
            1:begin
                zero<=$signed({pair0[16],pair0})+$signed({{2{last[15]}},last});
                flags[2]<=pair1>17'sd144 || pair1< -17'sd144 ||
                          pair2>17'sd144 || pair2< -17'sd144;
                flags[6]<=dist16(word[15:0])>16'd4608;
                phase<=2;
            end
            2:begin
                flags[1]<=zero>18'sd72 || zero< -18'sd72;
                moved<=word[31:16]-back[31:16];
                slip12<=word[15:0]-back[15:0];
                phase<=3;
            end
            3:begin
                slip48<=word[15:0]-back[15:0];
                flags[4]<=dist16(slip12)>16'd1536;
                flags[9]<=no_change && dist16(moved)>16'd640;
                phase<=4;
            end
            4:begin
                flags[5]<=dist16(slip48)>16'd1536;
                phase<=5;
            end
            5:begin
                violations<=flags;
                ready<=1;
                phase<=0;pos<=pos+1'b1;
                if(age<48)age<=age+1'b1;
            end
            default:begin
                ready<=1;violations<=12'h800;
                pos<=0;age<=0;phase<=0;
            end
        endcase
    end
endmodule
`default_nettype wire
