// C study. The independent converter and tag source are modeled.
// Compare complete signed samples per motor. No reset from an advisory flag.
`default_nettype none
module current_difference(
    input wire signed [15:0] main_word, check_word,
    output wire [16:0] distance,
    output wire suspicious, severe
);
    wire signed [16:0] delta = {main_word[15],main_word}-{check_word[15],check_word};
    assign distance=delta[16] ? -delta : delta;
    wire [15:0] magnitude=check_word[15] ? -check_word : check_word;
    assign suspicious=distance>(17'd328+({1'b0,magnitude}>>4));
    assign severe=distance>(17'd1311+({1'b0,magnitude}>>3));
endmodule

module witness(
    input wire clk,reset,check,enabled,valid,
    input wire [2:0] channels,
    input wire use_sum,
    input wire [7:0] sequence_id,
    input wire [47:0] primary,reference,
    output reg [3:0] fault,
    output wire [2:0] suspect,
    output wire [2:0] severe,
    output wire [16:0] largest,
    output wire unbalanced
);
    wire [16:0] distance[0:2];
    wire signed [15:0] current[0:2];
    wire [15:0] magnitude[0:2];
    for(genvar k=0;k<3;k=k+1) begin:g
        assign current[k]=primary[16*k+:16];
        assign magnitude[k]=current[k][15] ? -current[k] : current[k];
        current_difference compare(.main_word(current[k]),.check_word(reference[16*k+:16]),
            .distance(distance[k]),.suspicious(suspect[k]),.severe(severe[k]));
    end
    wire [16:0] first=distance[0]>distance[1]?distance[0]:distance[1];
    assign largest=first>distance[2]?first:distance[2];
    // Three balanced windings cannot deliver current to a neutral.
    wire signed [17:0] total=$signed(current[0])+$signed(current[1])+$signed(current[2]);
    wire [17:0] residual=total[17] ? -total : total;
    wire [17:0] norm=magnitude[0]+magnitude[1]+magnitude[2];
    assign unbalanced=residual>18'd655+(norm>>7);
    reg primed;
    reg [7:0] previous;
    reg [2:0] pending;
    reg bad_sum;
    wire reference_used=|channels;
    wire missing=reference_used && (!valid || (primed && sequence_id!=previous+8'd1));
    wire [3:0] observed={missing,(use_sum && unbalanced && bad_sum),|(channels & severe),
                           |(channels & pending & suspect)};
    always @(posedge clk) begin
        if(reset) begin
            fault<=0; primed<=0; previous<=0; pending<=0; bad_sum<=0;
        end else if(check) begin
            primed<=enabled && reference_used;
            previous<=sequence_id;
            pending<=enabled ? (channels & suspect) : 3'b0;
            bad_sum<=enabled && use_sum && unbalanced;
            if(enabled) fault<=fault|observed;
        end
    end
endmodule
`default_nettype wire
