// Passive duplicate of a single half-duplex UART at 2 Mbit/s. The bus
// receiver must remain enabled while sending. Authorizes no motion itself.
`default_nettype none
module e_tap(
    input wire clk,reset,level,outgoing,
    output reg start,done,fault,
    output reg [7:0] value,
    output reg sender,
    output reg busy
);
    reg [2:0] link;
    reg [1:0] drive;
    reg [3:0] left,bit_number;
    wire falling=link[2] && !link[1];
    always @(posedge clk)begin
        if(reset)begin
            link<=7;drive<=0;busy<=0;left<=0;bit_number<=0;
            start<=0;done<=0;fault<=0;value<=0;sender<=0;
        end else begin
            link<={link[1:0],level};
            drive<={drive[0],outgoing};
            start<=0;done<=0;
            if(!busy)begin
                if(falling)begin
                    // At 24 MHz a nominal bit spans 12 clocks.
                    busy<=1;start<=1;sender<=drive[1];
                    left<=5;bit_number<=0;
                end
            end else if(left!=0)left<=left-1'b1;
            else begin
                left<=11;bit_number<=bit_number+1'b1;
                if(bit_number==9)begin
                    if(!link[1])fault<=1;
                    else done<=1;
                    busy<=0;
                end else begin
                    if(drive[1]!=sender)fault<=1;
                    if(bit_number==0)begin
                        if(link[1])fault<=1;
                    end else value<={link[1],value[7:1]};
                end
            end
        end
    end
endmodule


module e_travel(
    input wire clk,reset,level,outgoing,qa,qb,
    // Static strap or supervisory setting. 0 AMT12, 1 AMT14, 2 OA1 long.
    input wire [1:0] reader,
    output wire veto,
    output reg [3:0] cause
`ifdef E_POSITION_TRACE
    ,output wire [10:0] phase,
    output wire [15:0] actual,
    output wire [13:0] acquired,
    output wire [2:0] observed
`endif
);
    wire start,done,bad,sender,busy;
    wire [7:0] value;
    e_tap serial(.clk(clk),.reset(reset),.level(level),.outgoing(outgoing),
        .start(start),.done(done),.fault(bad),.value(value),.sender(sender),.busy(busy));

    // Reset aligns this counter four carrier periods before the first
    // modeled actuation. The final decision precedes it by one period.
    reg [1:0] select;
    reg [10:0] tick;
    wire oa=select==2, fine_word=select==1, last=tick==1199;
    reg [2:0] words;
    reg [8:0] gap;
    reg [7:0] crc;
    reg [3:0] left;
    reg [15:0] data;
    reg [7:0] received;
    wire [13:0] raw=data[13:0];
    wire [2:0] count=oa?6:3;
    wire ctime=oa?(tick>=355 && tick<=371):(tick>=739 && tick<=755);
    wire rtime=words==1 ? (gap>=176 && gap<=212):(gap>=113 && gap<=132);
    wire shape=oa ? (data[15:12]==0 && crc==received) :
        (^(data & 16'haaaa) && ^(data & 16'h5555) && (fine_word || data[1:0]==0));
    reg error;
    always @(posedge clk)begin
        if(reset)begin
            select<=reader;tick<=0;words<=0;gap<=0;
            data<=0;crc<=0;received<=0;left<=0;error<=0;
        end else begin
            tick<=last?0:tick+1'b1;
            if(select!=reader || select==3 || bad)error<=1;
            if(start)begin
                if(words>=count || (words==0 ? (!sender || !ctime):(sender || !rtime)))error<=1;
                gap<=1;
            end else if(gap<511)gap<=gap+1'b1;
            if(done)begin
                words<=words+1'b1;
                if(words==0 && value!=(oa?8'h43:8'h54))error<=1;
                if(words==1)data[7:0]<=value;
                if(words==2)data[15:8]<=value;
                if(words>0 && words<5)begin
                    crc<=crc^value;
                    left<=8;
                end
                if(words==5)received<=value;
            end else if(left!=0)begin
                crc<={crc[6:0],1'b0}^(crc[7]?8'h07:8'h00);
                left<=left-1'b1;
            end
            if(tick==1193 && (words!=count || busy || !shape || (oa && left!=0)))error<=1;
            if(last)begin
                words<=0;crc<=0;left<=0;
            end
        end
    end

    // Incremental sensor. Only one wire may change per observed edge.
    reg [1:0] first,second,previous;
    reg [2:0] valid;
    reg [15:0] pos;
    reg invalid;
    always @(posedge clk)begin
        if(reset)begin
            first<=0;second<=0;previous<=0;valid<=0;invalid<=0;pos<=0;
        end else begin
            first<={qa,qb};second<=first;previous<=second;
            valid<={valid[1:0],1'b1};
            if(valid[2])begin
                if((second^previous)==3)invalid<=1;
                else if(second!=previous)begin
                    if(previous[0]^second[1])pos<=pos-1'b1;
                    else pos<=pos+1'b1;
                end
            end
        end
    end

    // One optical snapshot per incoming absolute word suffices. The C
    // history used k-3, k-5 and k-4 respectively. Capture k-3 in the
    // current window and the other two in the preceding window. Three
    // extra cycles pay for synchronizing and registering the edge.
    reg [15:0] sample,delayed,anchor;
    reg [1:0] warm;
    reg [13:0] prior;
    reg [2:0] stable;
    wire [15:0] disc=select==0?sample:delayed;
    wire [15:0] motion=disc-anchor;
    wire pass=select==0?warm[0]:warm[1];
    wire unchanged=stable>=(fine_word?3:2) && raw==prior;
    always @(posedge clk)begin
        if(reset)begin
            sample<=0;delayed<=0;warm<=0;anchor<=0;
            prior<=0;stable<=0;cause<=0;
        end else begin
            if(tick==(oa?1003:(fine_word?603:203)))sample<=pos;
            if(invalid)cause[1]<=1;
            if(error)cause[2]<=1;
            if(select!=reader || select==3)cause[3]<=1;
            if(last)begin
                delayed<=sample;warm<={warm[0],1'b1};
                if(pass)begin
                    if(stable==0 || raw!=prior)begin
                        anchor<=disc;prior<=raw;stable<=1;
                    end else if(stable<4)stable<=stable+1'b1;
                    if(unchanged && motion>=5 && motion<=65531)cause[0]<=1;
                end
            end
        end
    end
    assign veto=|cause;
`ifdef E_POSITION_TRACE
    assign phase=tick;
    assign actual=disc;
    assign acquired=raw;
    assign observed=words;
`endif
endmodule
`default_nettype wire
