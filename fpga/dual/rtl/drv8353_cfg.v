`default_nettype none
// Writes the gate driver's five setting registers over its serial port, reads each one back, and says whether they
// match. TI DRV8353RS, SLVSDY6A (pages in brackets). Why, and where each word comes from: ../DRV8353.md.
//
// WHY IT EXISTS. With its registers at their reset values the driver pushes 1 A into each gate and pulls 2 A out
// [p60, p61], which lesson 08 says must never be used with this MOSFET, and it loses every register each time its
// ENABLE pin goes low [p53, 8.4.1.1]. So this runs after EVERY rise of ENABLE, before the bridge may switch.
//
// THE FRAME [p54, p55]. 16 bits, most significant first: 1 = read / 0 = write, a 4-bit address, 11 bits of data.
// The clock rests LOW. The driver takes each bit of SDI on the FALLING edge of the clock and changes SDO on the
// RISING edge. A word is thrown away unless it has exactly 16 clocks. Its answer is 5 bits to ignore, then the
// register's 11 bits (on a write: what the register held before).
//   This is NOT the converters' clocking: the ADS7038 takes its bits on the rising edge (SBAS979C p22, SPI-00 after
//   power-up). The two share the clock and data wires and take turns, each behind its own chip select.
//
// TIMING, in clocks of 27.8 ns (36 MHz). A "slot" is 16 clocks, 444 ns; a word is 32 slots, 14.2 us. "c" counts
// the clocks of a word: its top five bits are the slot.
//     slots 1 to 14   chip select HIGH               6.2 us   (at least 400 ns between words [p18, tHI_nSCS])
//     slot 15         chip select low, clock low     472 ns   (at least 50 ns before the first clock [p18, tSU_nSCS])
//     slots 16 to 31  one bit each: clock high for 8 clocks, low for 8. 2.25 MHz (at most 10 MHz: tCLK 100 ns,
//                     high and low 50 ns each [p18]). SDI changes with the rising edge, so it is steady 222 ns
//                     before and 222 ns after the falling edge that takes it (20 and 30 ns needed [p18])
//     slot 0          chip select still low, clock low: 639 ns from the last falling edge to chip select rising
//                     (50 ns needed [p18, tH_nSCS])
// SDO IS AN OPEN-DRAIN PIN [p54, p55]: the driver can only pull it low, and the board's 4.7 kohm (circuit.py) pulls it
// high, slowly. So each bit is read as LATE as it can be: 14 clocks, 389 ns, after the rising edge that put it out
// (the next edge is at 16). The driver takes up to 30 ns [p18, tD_SDO], which leaves 359 ns for the wire to rise:
// enough for 4.7 kohm with up to 82 pF on it (to 2.0 V of 3.3 V takes 0.93 x R x C). What is on the wire has not
// been added up; ../DRV8353.md says so.
//
// THE ORDER: write 2, read 2, write 3, read 3, ... write 6, read 6, then read register 0 (the faults).
// 11 words, 156 us.
//
// SMALL, because the FPGA is nearly full: nothing is loaded in parallel. Each bit sent is picked from the constants
// by the slot number, and each bit that comes back is compared with the same constant bit as it arrives. The only
// shift register is the 11 flip-flops that keep the last answer for whoever wants to show it.
//
// HAND-SHAKE. "go" is a level: hold it high from when ENABLE has been high for 1 ms [p18, tREADY; p12, tWAKE] until
// ENABLE is taken low again. While go is high the sequence runs ONCE:
//     busy   it is running: the three wires are this module's
//     ok     finished, every register read back as written, and the driver's FAULT bit [p57] was clear
//     fail   a register read back differently, or FAULT was set. It rises as soon as that is seen and stays
// go low: everything stops at once (chip select high, clock low) and busy, ok and fail are cleared. The next time go
// is high the whole sequence runs again. Chip select is high for at least 6 us before any word, however go moves.
// ok means "they were right when read". It does not watch the driver afterwards: whoever uses it must take go low
// whenever ENABLE may have fallen.
//
// rd_valid is high for one clock when a read has finished: rd_addr is the register, rd_data what it held.
module drv8353_cfg #(
    parameter [10:0] W2 = 11'h400,       // Driver Control  [p59]: a short-circuit trip turns off all three half-bridges
    parameter [10:0] W3 = 11'h343,       // Gate Drive HS   [p60]: unlocked; 300 mA into the gate, 300 mA out
    parameter [10:0] W4 = 11'h243,       // Gate Drive LS   [p61]: no restart on a PWM edge; 2000 ns drive time; 300 mA, 300 mA
    parameter [10:0] W5 = 11'h329,       // OCP Control     [p62]: 400 ns dead time; a trip LATCHES; 4 us; 0.6 V
    parameter [10:0] W6 = 11'h2A3        // CSA Control     [p63]: the unused amplifiers' own trip is off
) (
    input  wire        clk, rst,
    input  wire        go,
    input  wire        miso,
    output reg         sclk, cs_n, mosi,
    output wire        busy, ok,
    output reg         fail,
    output reg  [10:0] rd_data,
    output wire [3:0]  rd_addr,
    output reg         rd_valid
);
    reg [8:0]  c;                        // clock within the word: {slot, clock within the slot}
    reg [2:0]  a;                        // register in hand: 2 to 6, then 0
    reg        r;                        // 0: writing it, 1: reading it back
    reg        active;                   // not finished yet
    reg        miso_q;
    wire       bits = c[8];              // slots 16 to 31
    wire [3:0] n    = c[7:4];            // which bit: 0 is sent first
    wire       t15  = (c[3:0] == 4'd15);
    // a word with its bits in the order they are sent: slot n carries turned(word)[n]; data is slots 5 to 15
    function [15:0] turned(input [10:0] x);
        integer i;
        begin turned = 16'd0; for (i = 0; i < 11; i = i + 1) turned[15 - i] = x[i]; end
    endfunction
    wire [15:0] w = (a == 3'd2) ? turned(W2) : (a == 3'd3) ? turned(W3) : (a == 3'd4) ? turned(W4) : (a == 3'd5) ? turned(W5) : turned(W6);
    wire       e    = w[n];                                  // this slot's bit of the word for register a
    wire       data = n[3] | (n[2] & (n[1] | n[0]));         // n >= 5
    wire       last = (a == 3'd0);
    // sent: read/write, address bit 3 (always 0), address bits 2 to 0, then the data (zeros when reading)
    wire       tx   = data ? (!r && e) : (n == 4'd0) ? r : (n == 4'd2) ? a[2] : (n == 4'd3) ? a[1] : (n == 4'd4) ? a[0] : 1'b0;
    assign rd_addr = {1'b0, a};
    assign busy = go && active;
    assign ok   = !active && !fail;
    always @(posedge clk) begin
        miso_q <= miso;
        rd_valid <= 1'b0;
        if (rst || !go) begin
            c <= 9'h010; a <= 3'd2; r <= 1'b0; active <= 1'b1; fail <= 1'b0; sclk <= 1'b0; cs_n <= 1'b1; mosi <= 1'b0;
        end else if (active) begin
            c <= c + 1'b1;
            sclk <= bits && !c[3];
            mosi <= bits && tx;
            if (t15) begin
                if (bits) begin                                          // the bit put out at the start of this slot
                    rd_data <= {rd_data[9:0], miso_q};
                    if (r && (last ? (n == 4'd5 && miso_q) : (data && miso_q != e))) fail <= 1'b1;
                    if (n == 4'd15) rd_valid <= r;
                end
                if (c[8:4] == 5'd14) cs_n <= 1'b0;
                if (c[8:4] == 5'd0) begin                                // the word is over
                    cs_n <= 1'b1;
                    if (!r) r <= 1'b1;
                    else if (last) active <= 1'b0;
                    else if (a == 3'd6) a <= 3'd0;
                    else begin a <= {a[2] | (a[1] & a[0]), a[1] ^ a[0], !a[0]}; r <= 1'b0; end      // a + 1
                end
            end
        end
    end
endmodule
