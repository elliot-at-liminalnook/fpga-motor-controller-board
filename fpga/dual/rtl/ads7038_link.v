`default_nettype none
// Reads a channel's two ADS7038 converters with the part's REAL frames (the trial's adc_spi.v was a stand-in), and
// sets the two filter switches through converter 1's spare pins. TI ADS7038, SBAS979C (pages in brackets).
//
// The two converters share the clock, the chip select and the data-in wire; each has its own data-out wire. A
// converter samples when chip select RISES [p25, table 7-9], so both sample at the same instant.
//
// "On-the-fly" mode [p26, figure 7-15]: a frame is 12 clocks. The first 5 bits sent are 1 and a 4-bit input number;
// that input is sampled when chip select rises at the end of the frame, and its result comes out in the NEXT frame,
// 12 bits, most significant first. Pairs sampled together (board/dual/circuit.py): input 0 = phase A and phase B,
// input 1 = phase C and the bus voltage.
//
//   once, after reset (24-bit register writes: 0x08, address, data [p23]; the same go to both converters):
//       PIN_CFG  0x05 = 0x60   inputs 5 and 6 are digital pins              [p36]
//       GPIO_CFG 0x07 = 0x60   ... and outputs                              [p36]
//       GPO_DRIVE 0x09 = 0x60  ... push-pull                                [p36]
//       GPO_VALUE 0x0B = filt  bit 5 = current filter, bit 6 = phase filter [p30]
//       SEQUENCE 0x10 = 0x02   on-the-fly mode                              [p25 table 7-9, p37]
//   then, every PWM period:
//       (chip select is low and input 0 is selected, since the end of the period before)
//       "sample" arrives      -> chip select rises: A and B are sampled, at the top of the PWM counter
//       frame 1                  results A and B come out; input 1 is asked for; chip select rises: C and bus sampled
//       frame 2                  results C and bus come out; input 0 is asked for; chip select STAYS LOW
//       done
//   when the filter setting has changed, one period's two frames are replaced by a GPO_VALUE write, then one frame
//   that asks for input 0 (so the next period starts as every other). That frame's data is input 0 again (A and
//   B), so it is NOT stored: "skip" marks it. The period gives no new readings: da, db, dc and vbus keep the
//   previous period's values, a matched set. "period" is still given, once, so that every period has exactly one:
//   channel_core.v's speed (turn <= angle - angle_then, on each period) requires this cadence. Only fresh data raises done. Until
//   2026-12-10 that frame's input-0 data went into dc and vbus (audit 2026-12-10, finding 24;
//   tests/test_ads7038_filter_change.py).
//
// Timing, in clocks of 27.8 ns: a bit is DIV = 4 clocks (9 MHz; the part allows 60 MHz [p6], the slack is for the
// FPGA's own pin delays, which are not known for the module). Chip select stays high GAP = 22 clocks (611 ns)
// after each sample: the conversion takes up to 600 ns [p7].
// NOT VERIFIED against the datasheet: that chip select may stay low, with the clock stopped, for most of a period
// before it rises to sample; that a register write in on-the-fly mode leaves the selected input alone.
module ads7038_link #(parameter DIV = 4, parameter GAP = 22, parameter SCAN = 0) (
    input  wire        clk, rst,
    input  wire        sample,              // one clock: the top of the PWM counter
    input  wire [1:0]  filt,                // bit 0 current filter slow, bit 1 phase filter in
    output reg         sclk, cs_n, mosi,
    input  wire        miso_a, miso_b,      // converter 1, converter 2
    output reg  [11:0] da, db, dc, vbus,
    output reg         done,        // one clock only for a complete NEW set
    output reg         period,      // timebase including a held set during a filter write
    output reg         ready,               // the converters are set up
    // Optional third frame, after the two current frames, without delaying done.
    // SBAS979C p26, p16 Table 7-2. AIN7 can only be pulled LOW, open drain.
    input wire         stimulate,
    output reg         stimulating, diag_valid,
    output reg [1:0]   diag_pair,           // 0,1,2,3 correspond to inputs 2,3,4,7
    output wire [11:0] diag_a, diag_b
);
    localparam S_GAP = 3'd0, S_SHIFT = 3'd1, S_HOLD = 3'd2, S_LATCH = 3'd3;
    reg [2:0]  state;
    reg [2:0]  init;                        // which set-up write comes next; 5 = finished
    reg [1:0]  phase;                       // 0: frame 1, 1: frame 2, 2: a register write
    reg [1:0]  filt_set;                    // what the converters were last told
    reg        rewrite;                     // the write in hand is a change of filter, not set-up
    reg        skip;                        // the frame in hand follows a filter write: its data is input 0, not stored
    reg [5:0]  bits;
    reg [7:0]  div;
    reg [23:0] out;
    reg [11:0] sha, shb;
    function [23:0] setup(input [2:0] k, input [1:0] f);
        case (k)
            3'd0: setup = 24'h08_05_60;
            3'd1: setup = SCAN ? 24'h08_07_e0 : 24'h08_07_60;
            3'd2: setup = 24'h08_09_60;
            3'd3: setup = {16'h08_0B, 1'b0, f, 5'b0};
            default: setup = 24'h08_10_02;
        endcase
    endfunction
    reg [1:0] scan_index;
    reg pin_write;
    wire [2:0] mux = scan_index == 3 ? 3'd7 : 3'd2 + scan_index;
    assign diag_a = sha;
    assign diag_b = shb;
    always @(posedge clk) begin
        diag_valid <= 1'b0;
        period <= 1'b0;
        done <= 1'b0;
        if (rst) begin
            stimulating <= 0; pin_write <= 0; scan_index <= 0; diag_pair <= 0;
            state <= S_GAP; init <= 0; phase <= 2'd2; filt_set <= 0; rewrite <= 1'b0; skip <= 1'b0; bits <= 0; div <= 0; out <= 0;
            sclk <= 1'b0; cs_n <= 1'b1; mosi <= 1'b0; da <= 0; db <= 0; dc <= 0; vbus <= 0; ready <= 1'b0; sha <= 0; shb <= 0;
        end else case (state)
            // chip select is high. After GAP clocks start the next frame.
            S_GAP: begin
                div <= div + 1'b1;
                if (div == GAP - 1) begin
                    div <= 0; cs_n <= 1'b0; state <= S_SHIFT;
                    if (init != 3'd5) begin                              // set-up write
                        phase <= 2'd2; bits <= 6'd24; out <= setup(init, filt); mosi <= 1'b0;
                        if (init == 3'd3) filt_set <= filt;
                    end else if (SCAN && pin_write) begin
                        // PIN_CFG selects input or open-drain. GPO bit 7 always zero.
                        phase <= 2'd2; bits <= 6'd24; out <= {16'h08_05, !stimulating, 7'h60}; mosi <= 1'b0;
                    end else if (rewrite) begin                          // a changed filter setting
                        phase <= 2'd2; bits <= 6'd24; out <= setup(3'd3, filt); mosi <= 1'b0; filt_set <= filt;
                    end else if (phase == 2'd0) begin                    // frame 1: ask for input 1
                        bits <= 6'd12; out <= {5'b10001, 19'b0}; mosi <= 1'b1;
                    end else if (SCAN && phase == 1 && ready && !skip) begin
                        bits <= 6'd12; out <= {2'b10, mux, 19'b0}; mosi <= 1'b1;
                    end else begin                                       // last frame: ask for input 0
                        bits <= 6'd12; out <= {5'b10000, 19'b0}; mosi <= 1'b1;
                    end
                end
            end
            // one bit is DIV clocks: clock low for half, high for half. Data is taken on the rising edge.
            S_SHIFT: begin
                div <= div + 1'b1;
                if (div == DIV / 2 - 1) begin sclk <= 1'b1; sha <= {sha[10:0], miso_a}; shb <= {shb[10:0], miso_b}; end
                if (div == DIV - 1) begin
                    sclk <= 1'b0; div <= 0; bits <= bits - 1'b1; out <= {out[22:0], 1'b0}; mosi <= out[22];
                    if (bits == 6'd1) state <= S_LATCH;
                end
            end
            S_LATCH: begin
                mosi <= 1'b0;
                if (phase == 2'd2) begin                                 // a write is finished
                    cs_n <= 1'b1; state <= S_GAP; div <= 0;
                    if (init != 3'd5) begin
                        init <= init + 1'b1;
                        if (init == 3'd4) phase <= 2'd1;                 // next: a frame that asks for input 0, then hold
                    end else begin
                        if (SCAN && pin_write) stimulating <= !stimulating;
                        pin_write <= 0; rewrite <= 1'b0; skip <= 1'b1; phase <= 2'd1;
                    end
                end else if (phase == 2'd0) begin                        // frame 1 is finished: A and B
                    da <= sha; db <= shb; cs_n <= 1'b1; state <= S_GAP; div <= 0; phase <= 2'd1;
                end else if (SCAN && phase == 3) begin
                    diag_valid <= 1; diag_pair <= scan_index; scan_index <= scan_index + 1'b1;
                    state <= S_HOLD;
                end else begin                                           // frame 2 is finished: C and the bus
                    if (ready && !skip) begin dc <= sha; vbus <= shb; end
                    done <= ready && !skip;
                    period <= ready;                                       // not for the very first frame after set-up
                    skip <= 1'b0; ready <= 1'b1; state <= S_HOLD;
                    if (SCAN && ready && !skip) begin
                        phase <= 3; cs_n <= 1; div <= 0; state <= S_GAP;
                    end
                end
            end
            // chip select low, input 0 selected, waiting for the top of the PWM counter
            S_HOLD: if (sample) begin
                cs_n <= 1'b1; state <= S_GAP; div <= 0;
                if (SCAN && stimulate != stimulating) begin pin_write <= 1; phase <= 2'd2; end
                else if (filt != filt_set) begin rewrite <= 1'b1; phase <= 2'd2; end
                else phase <= 2'd0;
            end
            default: state <= S_GAP;
        endcase
    end
endmodule
