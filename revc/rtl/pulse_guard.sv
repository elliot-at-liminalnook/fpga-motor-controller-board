// Candidate external monitor. An independent 48 MHz clock observes a
// forwarded 18 MHz sample clock and gate contacts. All outputs are
// permissions only. There is no command that can force a power device on.
`default_nettype none
module pulse_guard #(
    parameter integer QUICK=16, MAX_PATTERN=2640, QUALIFY=16,
    parameter integer FW=$clog2(QUICK+1), MW=$clog2(MAX_PATTERN+1),
    parameter integer QW=$clog2(QUALIFY+1)
)(
    input wire monitor_clk,reset_n,hard_ok,
    input wire forward_clk,
    input wire [11:0] command,
    input wire restart,proof_valid,
    output wire allow,
    output reg [3:0] reason,
    output wire qualified,
    output wire [FW-1:0] clock_age,
    output wire [MW-1:0] hold_a,hold_b
);
    localparam [FW-1:0] FAST_LIMIT=QUICK-1;
    localparam [MW-1:0] PATTERN_LIMIT=MAX_PATTERN-1;
    localparam [QW-1:0] RISE_COUNT=QUALIFY;
    wire safe_n=reset_n && hard_ok;
    (* async_reg="true" *) reg [1:0] release_pipe;
    always @(posedge monitor_clk or negedge safe_n) begin
        if(!safe_n) release_pipe<=0;
        else release_pipe<={release_pipe[0],1'b1};
    end
    wire running=release_pipe[1];
    // restart and proof_valid are local sequencer signals synchronous
    // to monitor_clk. Only a fresh edge after a qualified low is valid.
    (* async_reg="true" *) reg [1:0] source_q;
    (* async_reg="true" *) reg [11:0] first,second;
    reg old_clock,issued,ready_for_edge;
    reg [11:0] previous;
    reg [FW-1:0] silent;
    reg [QW-1:0] edges;
    reg [MW-1:0] same_a,same_b;
    wire changed=source_q[1]!=old_clock;
    wire still_a=(second[5:0]!=0 && second[5:0]==previous[5:0]);
    wire still_b=(second[11:6]!=0 && second[11:6]==previous[11:6]);
    wire conflict=(|(second[2:0]&second[5:3])) || (|(second[8:6]&second[11:9]));
    wire missing=(!changed && silent>=FAST_LIMIT);
    wire stalled_a=still_a && same_a>=PATTERN_LIMIT;
    wire stalled_b=still_b && same_b>=PATTERN_LIMIT;
    wire [3:0] cause={conflict,stalled_b,stalled_a,missing};
    assign clock_age=silent;
    assign hold_a=same_a;
    assign hold_b=same_b;
    assign qualified=safe_n && running && edges==RISE_COUNT && cause==0;
    assign allow=safe_n && running && issued;
    always @(posedge monitor_clk or negedge running) begin
        if(!running) begin
            source_q<=0;
            first<=0;
            second<=0;
            previous<=0;
            old_clock<=0;
            same_a<=0;
            same_b<=0;
            silent<=0;
            edges<=0;
            issued<=0;
            ready_for_edge<=0;
            reason<=0;
        end else begin
            source_q<={source_q[0],forward_clk};
            first<=command;
            second<=first;
            previous<=second;
            old_clock<=source_q[1];
            if(changed) silent<=0;
            else if(!missing) silent<=silent+1'b1;
            if(missing) edges<=0;
            else if(changed && edges!=RISE_COUNT) edges<=edges+1'b1;
            if(!still_a) same_a<=0;
            else if(!stalled_a) same_a<=same_a+1'b1;
            if(!still_b) same_b<=0;
            else if(!stalled_b) same_b<=same_b+1'b1;
            if(issued) begin
                ready_for_edge<=0;
                if(cause!=0) begin
                    reason<=cause;
                    issued<=0;
                end
            end else begin
                ready_for_edge<=qualified && proof_valid && !restart && second==0;
                if(ready_for_edge && restart && qualified && proof_valid && second==0) begin
                    issued<=1;
                    reason<=0;
                end
            end
        end
    end
endmodule
`default_nettype wire
