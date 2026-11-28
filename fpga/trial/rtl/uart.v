`default_nettype none
// A plain serial port: 8 data bits, no parity, one stop bit. One bit takes BIT clocks (BIT at most 170).
// In both halves "tz" means "the bit timer has reached zero", worked out a clock early and kept in a flip-flop.
module uart_rx #(parameter BIT = 36) (
    input  wire       clk, rst, rx,
    output reg  [7:0] data,
    output reg        valid
);
    reg [2:0] s;
    reg [7:0] t;
    reg [3:0] n;
    reg       busy, tz;
    always @(posedge clk) begin
        s <= {s[1:0], rx};
        valid <= 1'b0;
        if (rst) begin busy <= 1'b0; t <= 0; tz <= 1'b0; n <= 0; data <= 0; end
        else if (!busy) begin
            // a falling edge starts a byte; the first sample is taken one and a half bits later, mid-bit
            if (s[2] && !s[1]) begin busy <= 1'b1; t <= BIT + BIT / 2 - 2; tz <= 1'b0; n <= 0; end
        end else if (!tz) begin
            t <= t - 1'b1; tz <= (t == 8'd1);
        end else begin
            t <= BIT - 1; tz <= 1'b0;
            if (n == 4'd8) begin busy <= 1'b0; valid <= s[1]; end      // the stop bit must be high
            else begin data <= {s[1], data[7:1]}; n <= n + 1'b1; end
        end
    end
endmodule

module uart_tx #(parameter BIT = 36) (
    input  wire       clk, rst, send,
    input  wire [7:0] data,
    output reg        tx,
    output reg        busy                 // high from the clock after "send" until the stop bit has finished
);
    reg [9:0] sh;
    reg [7:0] t;
    reg [3:0] n;
    reg       tz;
    always @(posedge clk) begin
        if (rst) begin tx <= 1'b1; n <= 0; t <= 0; tz <= 1'b1; sh <= 10'h3ff; busy <= 1'b0; end
        else if (!tz) begin
            t <= t - 1'b1; tz <= (t == 8'd1);
        end else if (n != 0) begin
            tx <= sh[0]; sh <= {1'b1, sh[9:1]}; n <= n - 1'b1; t <= BIT - 1; tz <= 1'b0;
        end else begin
            tx <= 1'b1;
            busy <= send;
            if (send) begin sh <= {1'b1, data, 1'b0}; n <= 4'd10; end
        end
    end
endmodule
