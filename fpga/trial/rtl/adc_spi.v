`default_nettype none
// Reads the two converters together over SPI (clock idle low, data taken on the rising edge). They share the
// clock, the chip select and the data-in wire, and each has its own data-out wire. Sharing the chip select is the
// point: a converter samples on a chip-select edge, so both sample at the same instant.
//   frame 1: converter 1 gives phase A, converter 2 gives phase B        (the pair the current loop uses)
//   frame 2: converter 1 gives phase C                                   (one frame later: a cross-check only)
// Decided by the owner on 2026-11-28 ("two converters at once"), in place of A, B, C one after another.
// PLACEHOLDER PROTOCOL: frames of 16 clocks, the 12-bit result first, most significant bit first. The ADS7038's
// real frame and timing are in ../../looptime.py; this stands in for its size. One bit takes DIV clocks.
module adc_spi #(parameter DIV = 4) (
    input  wire        clk, rst, start,
    output reg         sclk, cs_n, mosi,
    input  wire        miso_a, miso_b,
    output reg  [11:0] da, db, dc,
    output reg         done
);
    reg        second;                      // 0: frame 1, 1: frame 2
    reg [4:0]  bits;
    reg [7:0]  div;
    reg [15:0] sha, shb;
    reg [1:0]  state;                       // 0 idle, 1 shifting, 2 gap after a frame
    always @(posedge clk) begin
        done <= 1'b0;
        if (rst) begin
            state <= 0; sclk <= 1'b0; cs_n <= 1'b1; mosi <= 1'b0; second <= 1'b0; bits <= 0; div <= 0;
            sha <= 0; shb <= 0; da <= 0; db <= 0; dc <= 0;
        end else case (state)
            2'd0: if (start) begin second <= 1'b0; cs_n <= 1'b0; bits <= 5'd16; div <= 0; state <= 2'd1; end
            2'd1: begin
                div <= div + 1'b1;
                if (div == DIV / 2 - 1) begin sclk <= 1'b1; sha <= {sha[14:0], miso_a}; shb <= {shb[14:0], miso_b}; end
                if (div == DIV - 1) begin
                    sclk <= 1'b0; div <= 0; bits <= bits - 1'b1;
                    mosi <= (bits == 5'd16) ? second : 1'b0;
                    if (bits == 5'd1) begin cs_n <= 1'b1; state <= 2'd2; end
                end
            end
            2'd2: begin
                div <= div + 1'b1;
                if (div == 0) begin
                    if (!second) begin da <= sha[15:4]; db <= shb[15:4]; end
                    else dc <= sha[15:4];
                end
                if (div == DIV - 1) begin
                    div <= 0;
                    if (second) begin state <= 2'd0; done <= 1'b1; end
                    else begin second <= 1'b1; cs_n <= 1'b0; bits <= 5'd16; state <= 2'd1; end
                end
            end
            default: state <= 2'd0;
        endcase
    end
endmodule
