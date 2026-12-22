// Separate coarse quadrature observation and 3200-count motor report.
// No positioning, reset authorization, current control or gate generation.
`default_nettype none
module e_rim_step(
    input wire clk,reset,take,valid,
    input wire [11:0] count,
    input wire [1:0] beams,
    output reg [4:0] fault,
    output reg primed
);
    wire [1:0] gray={beams[1],^beams};
    reg [11:0] last;
    reg [1:0] phase;
    reg history,pending;
    // 13 bits cover the signed raw difference through wrap.
    reg [12:0] span;
    reg [1:0] move;
    reg armed;
    reg signed [6:0] delta;
    reg [5:0] up,down;
    // Widen before addition. A valid excursion of 44 plus 31 must
    // produce an alarm rather than wrap negative in 7 bits.
    wire signed [7:0] grow=$signed({2'b00,up})+$signed({delta[6],delta});
    wire signed [7:0] fall=$signed({2'b00,down})-$signed({delta[6],delta});
    wire signed [6:0] edge_delta=move==1 ? -7'sd25 : move==3 ? 7'sd25 : 7'sd0;
    always @(posedge clk)begin
        if(reset)begin
            last<=0;phase<=0;history<=0;pending<=0;armed<=0;delta<=0;
            span<=0;move<=0;up<=0;down<=0;fault<=0;primed<=0;
        end else if(!(|fault))begin
            armed<=pending;
            pending<=take && history;
            if(take)begin
                history<=1;
                last<=count;
                phase<=gray;
                span<={1'b0,count}-{1'b0,last};
                move<=gray-phase;
                if(!valid || count>=3200 || pending || armed)fault<=1;
            end
            if(pending)begin
                if(move==2)fault<=8;
                case(span)
                   0: delta<=edge_delta;
                   1,13'd4993: delta<=edge_delta+7'sd3;
                   2,13'd4994: delta<=edge_delta+7'sd6;
                   13'd8191,13'd3199: delta<=edge_delta-7'sd3;
                   13'd8190,13'd3198: delta<=edge_delta-7'sd6;
                   default: fault<=4;
                endcase
            end
            if(armed)begin
                if(grow>8'sd44 || fall>8'sd44)fault<=16;
                else begin
                    up<=grow[7]?0:grow[5:0];
                    down<=fall[7]?0:fall[5:0];
                    primed<=1;
                end
            end
        end
    end
endmodule

// Share only the select and clock of the existing 96-bit permissions
// transfer. A third input provides a counter at every third select.
// Inputs for this motor must be aligned at select. Verify arrival times
// and hold externally. A missing slot cannot update the observation.
module e_rim_port(
    input wire clk,reset,ss_n,sclk,shaft,
    input wire [1:0] beams,
    output reg healthy,
    output wire [4:0] fault,
    output reg protocol
);
    reg [1:0] a,b,held;
    reg [8:0] clock_count;
    reg [1:0] group;
    reg [15:0] serial;
    reg [31:0] data;
    reg [7:0] crc;
    wire transfer=clock_count>=120 && clock_count<313;
    wire active=(group==0);
    wire take=active && clock_count==200;
    wire valid=(crc==0 && data[31:16]==serial && data[3:0]==4'hc);
    wire broken=ss_n==transfer || sclk!=(transfer && clock_count[0]);
    wire primed;
    e_rim_step compare(.clk(clk),.reset(reset),.take(take),.valid(valid),
        .count(data[15:4]),.beams(held),.fault(fault),.primed(primed));
    always @(posedge clk)begin
        if(reset)begin
            clock_count<=0;group<=0;serial<=0;a<=0;b<=0;held<=0;
            data<=0;crc<=0;protocol<=0;healthy<=0;
        end else begin
            a<=beams;
            b<=a;
            if(broken)protocol<=1;
            if(broken || protocol || |fault)healthy<=0;
            else if(primed)healthy<=1;
            if(clock_count==399)begin
                clock_count<=0;
                if(group==2)begin group<=0;serial<=serial+1'b1;end
                else group<=group+1'b1;
            end else clock_count<=clock_count+1'b1;
            if(clock_count==120)begin
                crc<=8'hc3;
                held<=b;
            end
            if(active && clock_count>=121 && clock_count<200 && clock_count[0])begin
                if(clock_count<185)data<={data[30:0],shaft};
                crc<={crc[6:0],1'b0} ^ ((crc[7]^shaft) ? 8'h07 : 8'h00);
            end
        end
    end
endmodule
`default_nettype wire
