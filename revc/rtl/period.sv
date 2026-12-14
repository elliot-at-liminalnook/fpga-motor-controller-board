// The slower feedback path complements the short-window health checks.
// Two 32-bit box filters and a decimating average over 900 stream bits.
// At 18 MHz this places a zero at every harmonic of the 20 kHz carrier.
`default_nettype none
module period_current #(
    parameter integer WAKE_BITS=9000
)(
    input wire clk,reset,capture,stream,mark,
    output reg signed [15:0] current,
    output wire ready,rail,excess,
    output reg cadence,
    output reg [19:0] result
);
    wire fast_valid,fast_over;
    current_stream #(.WAKE_BITS(WAKE_BITS)) health(
        .clk(clk),.reset(reset),.capture(capture),.stream(stream),.current(),.filtered(),
        .ready(fast_valid),.rail(rail),.excess(fast_over));
    reg [4:0] at;
    reg [6:0] fill;
    reg delayed_bit [0:31];
    reg [5:0] delayed_one [0:31];
    reg [5:0] one;
    reg [10:0] two;
    reg [19:0] sum;
    reg [9:0] count;
    reg primed,full,clean,publish;
    wire warm=fill>=32;
    wire [19:0] final_sum=sum+two;
    wire valid_window=(count==899 && full);
    reg [25:0] remainder,denom;
    reg [15:0] bits;
    reg [4:0] left;
    reg negative,waiting,valid,out_of_range;
    wire take=remainder>=denom;
    wire [15:0] next_bits={bits[14:0],take};
    assign excess=fast_over || out_of_range;
    assign ready=fast_valid && valid && !cadence && !out_of_range;
    always @(posedge clk) begin
        if(reset) begin
            fill<=0; at<=0; one<=0; two<=0;
            sum<=0; count<=0; primed<=0; full<=0; clean<=0; publish<=0;
            cadence<=0; result<=0; waiting<=0;
            left<=0; valid<=0; current<=0; out_of_range<=0;
            negative<=0; bits<=0; remainder<=0; denom<=0;
        end else begin
            if(mark && !capture) cadence<=1;
            if(capture) begin
                delayed_bit[at]<=stream;
                delayed_one[at]<=one;
                one<=one+{5'd0,stream}-{5'd0,(warm && delayed_bit[at])};
                two<=two+one-(warm ? delayed_one[at] : 0);
                if(fill<64) fill<=fill+1'b1;
                at<=at+1'b1;
                if(mark) begin
                    if(primed && (count!=899 || left!=0 || waiting)) cadence<=1;
                    result<=final_sum;
                    // Compute diagnostic data on invalid windows too. Validity
                    // requires a full clean window after a fast-path error.
                    waiting<=valid_window && primed;
                    publish<=clean && fast_valid;
                    clean<=fast_valid;
                    primed<=1;
                    full<=fill>=64;
                    count<=0;
                    sum<=0;
                end else begin
                    if(count<900) count<=count+1'b1;
                    else if(primed) cadence<=1;
                    if(count==899 && primed) cadence<=1;
                    if(count<900) sum<=final_sum;
                end
            end
            // 0.5 mOhm, density response 256 A per unit fraction.
            // (460800 - sum) * 128 / 1125. The divisor is odd.
            if(waiting) begin
                negative<=result>460800;
                remainder<=((result>460800 ? result-460800 : 460800-result)<<7)+562;
                denom<=26'd36864000;
                bits<=0;
                left<=16;
            end else if(left!=0) begin
                if(take) remainder<=remainder-denom;
                bits<=next_bits;
                denom<=denom>>1;
                left<=left-1'b1;
                if(left==1) begin
                    out_of_range<=next_bits[15];
                    valid<=publish;
                    if(next_bits[15]) current<=negative ? -16'sd32767 : 16'sd32767;
                    else current<=negative ? -$signed(next_bits) : $signed(next_bits);
                end
            end
            if(waiting) waiting<=0;
            if(!fast_valid) begin
                clean<=0;
                publish<=0;
                valid<=0;
            end
        end
    end
endmodule
`default_nettype wire
