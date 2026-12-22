// V3, mode 5 only. A matching word can request the prior short observer
// lease. This path never arms, overrides, authenticates or restarts a motor.
// A trusted separate installer supplies bits 0..191 of the expected FIRST
// word synchronously on the first read. Qualify the installer, clock, session,
// actual power and data source independently. Read bits least significant first.
`default_nettype none
module e_renewal (
    input wire clk, reset, pulse, qualified, reference, incoming,
    output wire selected_n, shift_clock, renew, blocked
);
    reg [5:0] slot;
    reg [10:0] phase;
    reg first, rejected, expired, waiting, carry, overflow, select;
    reg [31:0] crc;
    wire [8:0] index=phase[10:2];
    wire [1:0] part=phase[1:0];
    wire reading=index<9'd384;
    wire bit_time=reading && part==2;
    wire launch=pulse && slot==47;
    wire due=pulse && slot==59;
    // One registered read at least a clock before the corresponding write.
    (* ram_style = "block" *) reg next_bit[0:255];
    reg old;
    wire stored=index<192;
    wire prior=first?reference:old;
    wire numbered=index>=96 && index<128;
    // Serial arithmetic for (sequence + 1, date + 1000 us).
    // Bits set in 1000 are 3,5,6,7,8 and 9.
    wire increment=(index==96) || (index==131) || (index>=133 && index<=137);
    wire value=prior^increment^carry;
    wire propagate=(prior && increment) || ((prior || increment) && carry);
    wire bad_bit=(index<352) && (incoming!=(stored && prior));
    wire [31:0] residue=(crc>>1)^((crc[0]^incoming)?32'hedb88320:32'd0);
    always @(posedge clk) begin
        old<=next_bit[index[7:0]];
        if(!reset && bit_time && stored)next_bit[index[7:0]]<=value;
    end

    // Both external outputs are single registered bits. Keep select one
    // more clock after the last falling edge. No binary decode on the pins.
    assign selected_n=!select;
    assign shift_clock=part[1];
    // The sender updates on falling edges. Sample one clock after rising.
    assign blocked=!qualified || expired;
    assign renew=due && !blocked && !waiting && !reading && !overflow &&
                 !rejected && crc==32'hdebb20e3;
    always @(posedge clk) begin
        if(reset)begin
            slot<=0;phase<=1536;first<=1;rejected<=1;
            expired<=0;waiting<=0;carry<=0;overflow<=0;crc<=0;select<=0;
        end else begin
            if(!qualified)expired<=1;
            if(pulse)slot<=due ? 0 : slot+1'b1;
            if(launch)begin
                phase<=0;rejected<=0;carry<=0;crc<=32'hffffffff;select<=1;
            end else if(reading)phase<=phase+1'b1;
            else select<=0;
            if(bit_time)begin
                crc<=residue;
                if(bad_bit)rejected<=1;
                if(index==127 || index==191)begin
                    if(propagate)overflow<=1;
                    carry<=0;
                end else carry<=(numbered || (index>=128 && stored)) && propagate;
            end
            if(due)begin
                first<=0;
                waiting<=!renew;
                if((!renew && first) || waiting || overflow || reading)expired<=1;
            end
        end
    end
endmodule
`default_nettype wire
