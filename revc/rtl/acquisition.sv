`default_nettype none
// Experimental receive logic for the C test bench. No pin or timing closure.
// Bit at the previous rising sample clock is captured at this rising edge.
// Three rolling 128-bit windows allow a coherent read on any carrier tick.
module current_stream #(
    parameter integer WAKE_BITS = 9000
)(
    input wire clk, reset, capture, stream,
    output wire signed [15:0] current,
    output reg [21:0] filtered,
    output wire ready, output reg rail,
    output wire excess
);
    reg [13:0] age;
    reg [8:0] fill;
    reg [6:0] at;
    reg [6:0] repeats;
    reg last;
    reg delayed_bit [0:127];
    reg [7:0] delayed_one [0:127];
    reg [14:0] delayed_two [0:127];
    reg [7:0] one;
    reg [14:0] two;
    wire pending = age < 14'(WAKE_BITS);
    wire warm = fill >= 9'd128;
    // Once the first 128 writes have replaced all addresses, subtract the
    // overwritten entry. The old contents of these memories are immaterial.
    always @(posedge clk) begin
        if (reset || pending) begin
            if (reset) age <= 0;
            else if (capture) age <= age + 1'b1;
            one <= 0;
            two <= 0;
            filtered <= 0;
            fill <= 0;
            at <= 0;
            repeats <= 0;
            last <= 0;
            rail <= 0;
        end else if (capture) begin
            delayed_bit[at] <= stream;
            delayed_one[at] <= one;
            delayed_two[at] <= two;
            one <= one + {7'd0,stream} - {7'd0,(warm && delayed_bit[at])};
            two <= two + {7'd0,one} - {7'd0,(warm ? delayed_one[at] : 8'd0)};
            filtered <= filtered + {7'd0,two} - {7'd0,(warm ? delayed_two[at] : 15'd0)};
            at <= at + 1'b1;
            if (fill < 9'd384) fill <= fill + 1'b1;
            last <= stream;
            if (fill == 0 || stream != last) repeats <= 7'd1;
            else if (repeats != 7'd127) repeats <= repeats + 1'b1;
            if (stream == last && repeats >= 7'd95) rail <= 1;
        end
    end
    // Ideal 500 uohm. +30 A gives -15 mV, 49/128 ones, result +12288.
    // Magnitude in units of 1/8192 A. Map to 80 A full scale, ties to even.
    wire signed [22:0] delta = 23'sd1048576 - $signed({1'b0,filtered});
    wire [22:0] mag = delta[22] ? $unsigned(-delta) : $unsigned(delta);
    wire [22:0] trunc_q = mag / 23'd20;
    wire [22:0] rem_q = mag % 23'd20;
    wire round_up = rem_q > 10 || (rem_q == 10 && trunc_q[0]);
    wire [22:0] rounded = trunc_q + {22'b0,round_up};
    wire complete = fill == 9'd384;
    // Saturate symmetrically. Never send a wrapped value or accept a rail.
    assign excess = complete && rounded > 23'd32767;
    assign ready = complete && !rail && !excess;
    assign current = !complete ? 16'sd0 :
        (excess ? (delta[22] ? -16'sd32767 : 16'sd32767) :
        (delta[22] ? -$signed(rounded[15:0]) : $signed(rounded[15:0])));
endmodule

// A/B/Z fixture. 1024 lines, x4 decoding, seven pole pairs. A unique
// one-count-wide index at Gray 00 establishes the electrical zero.
module rotor_count(
    input wire clk, reset, a, b, z,
    output reg [11:0] count,
    output wire [15:0] angle,
    output reg aligned, illegal, index_error,
    output wire ready
);
    reg [2:0] sync1, sync2;
    reg [1:0] prev, fill;
    wire [1:0] ab = sync2[1:0];
    wire jump = &(prev ^ ab);
    // 00 -> 01 -> 11 -> 10 -> 00 advances the count.
    wire fwd = prev[1] ^ ab[0];
    wire [11:0] candidate = (ab == prev || jump) ? count :
                            (fwd ? count + 1'b1 : count - 1'b1);
    always @(posedge clk) begin
        if (reset) begin
            prev <= 0;
            count <= 0;
            aligned <= 0;
            illegal <= 0;
            index_error <= 0;
            sync1 <= 0;
            sync2 <= 0;
            fill <= 0;
        end else begin
            sync1 <= {z,a,b};
            sync2 <= sync1;
            if (fill != 3) fill <= fill + 1'b1;
            prev <= ab;
            if (fill >= 2) begin
                if (fill == 3 && jump) illegal <= 1;
                if (!aligned) begin
                    if (sync2[2] && ab == 0) begin
                        count <= 0;
                        aligned <= 1;
                    end else if (sync2[2]) index_error <= 1;
                end else begin
                    count <= candidate;
                    if ((candidate == 0) != sync2[2]) index_error <= 1;
                end
            end
        end
    end
    assign angle = {count,4'd0} * 16'd7;
    assign ready = aligned && !illegal && !index_error;
endmodule

module acquisition(
    input wire clk, reset, stream, a, b, z,
    output reg sample_clk,
    output wire [21:0] filtered,
    output wire signed [15:0] current,
    output wire rail, excess, current_ready,
    output wire [11:0] count,
    output wire [15:0] angle,
    output wire aligned, illegal, index_error, rotor_ready
);
    always @(posedge clk)
        if (reset) sample_clk <= 0;
        else sample_clk <= !sample_clk;
    current_stream adc(.clk(clk),.reset(reset),.capture(!sample_clk),.stream(stream),
        .current(current),.filtered(filtered),.ready(current_ready),.rail(rail),.excess(excess));
    rotor_count sensor(.clk(clk),.reset(reset),.a(a),.b(b),.z(z),.count(count),
        .angle(angle),.aligned(aligned),.illegal(illegal),.index_error(index_error),.ready(rotor_ready));
endmodule
`default_nettype wire
