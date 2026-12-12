`default_nettype none
// The top of the FPGA design ON THE MODULE (Sipeed Tang Primer 25K, Gowin GW5A-LV25MG121N): the module's 50 MHz
// clock in, a PLL (the FPGA's own clock multiplier) making the 36 MHz that dual_top.v counts in, and dual_top.v itself.
// Its pins are in tang25k.cst, which make_cst.py writes from board/dual/circuit.py. test_cst.py checks both.
//
// SINCE 2026-12-10 the whole design is placed, routed, timed and packed with the open tools (../build.py).
// NOT DONE, AND SAID AGAIN IN README.md: nothing has been loaded into a module, and the PLL settings below have never
// run on the part.
//
// THE DOCUMENTS (board/datasheet-log.md, "The FPGA's clock and constraint files"):
//   UG306   Gowin UG306-1.0.9E, "Arora V Clock User Guide". Pages are the printed ones, "n(124)".
//   DS1103  Gowin DS1103-1.1.1E, the GW5A data sheet. Pages "n(87)".
//   UG304   Gowin UG304-1.3.8E, "Arora V Programmable IO (GPIO) User Guide". Pages "n(130)".
//   SOM     Sipeed's schematic of the module, board 52300.
//
// 1. THE CLOCK IN. 50 MHz from the module's oscillator Y1100, through 10 nF, to ball E2 (SOM p3). E2 is IOB12A in
//    bank 5, with the roles "GCLKT_10B" and "LPLL1_T_IN1" (Gowin UG985-1.9.5E, pin list MG121N): a clock input, and
//    the clock input of one of the PLLs on the left side ("Left/Right/Top/Bottom PLL clock input pin, T(True)", UG985,
//    pin definitions). FOUND BY ../build.py, 2026-12-10: nextpnr places the PLLA at one of the six PLLs (which one is
//    printed) and brings the 50 MHz to it over the ordinary clock network, not over a pin-to-PLL wire; apicula's own
//    table of such wires has no entry for this ball. It works on paper; what it costs in jitter is NOT KNOWN.
//    (E2 also has loading roles, D07 and SSPI_WPN. Sipeed wired the oscillator to it on the module, so it is not
//    ours to move. The board keeps the SSPI loading mode off with its pull-up on SSPI_CSN: circuit.py, "THE START-UP
//    RESISTORS".)
//
// 2. THE PLL: the primitive PLLA, which is the one UG306 lists for the GW5A-25 (table 5-11, p70). Its sums (UG306 p71):
//      Fpfd  = Fclkin / IDIV                 the frequency at the phase detector, the part that compares the two clocks
//      Fvco  = Fpfd x FBDIV x MDIV           with CLKFB_SEL = "INTERNAL" ("Fclkfb = Fpfd*FBDIV", "Fvco = Fclkfb*MDIV").
//                                            The VCO is the PLL's own oscillator, the thing the loop steers
//      Fout0 = Fvco / ODIV0
//    The limits for the GW5A-25 (DS1103 table 3-37, p71 and p72; the same in both speed grades):
//      clock in 19 to 800 MHz; phase detector 19 to 87.5 MHz; VCO 700 to 1400 MHz; clock out 5.469 to 1400 MHz;
//      lock within 6 ms at most.
//    The numbers chosen:
//      IDIV  = 1    Fpfd  = 50 / 1       = 50 MHz     allowed 19 to 87.5
//      FBDIV = 1
//      MDIV  = 18   Fvco  = 50 x 1 x 18  = 900 MHz    allowed 700 to 1400: 200 above the bottom, 500 below the top
//      ODIV0 = 25   Fout0 = 900 / 25     = 36 MHz     exactly: 50 x 18 / 25, no fraction used
//    Each is inside the range table 5-13 gives (UG306 p74: IDIV_SEL 1 to 64, FBDIV_SEL 1 to 64, MDIV_SEL 2 to 128,
//    ODIV0_SEL 1 to 128, FCLKIN "19" to "800"). The value written is the divider itself (tables 5-14 to 5-18, p81 to p83).
//    WHY THESE: with whole dividers, 36 MHz from 50 MHz needs Fvco = 36 x ODIV0 to be a multiple of Fpfd. With Fpfd
//    50 or 25 MHz the only such VCO frequency inside 700 to 1400 is 900 MHz. test_cst.py searches all the dividers
//    and fails if that stops being true or if these four numbers leave their limits.
//    FBDIV x MDIV must be 18. UG306 gives no rule for sharing it between the two. FBDIV = 1, MDIV = 18 follows the
//    one hint it has: "the recommended SSC MDIV actual value range is 16~24 (corresponding Fpfd of 50M)" (UG306 p73,
//    port SSCMDSEL; that feature is not used here). Otherwise: no reference, design decision.
//    A divider of 25 is odd. The output is still said to be half high, half low: DE0_EN = "FALSE" is "50% duty cycle"
//    (UG306 p79).
//    NOT VERIFIED, THE LOOP FILTER: ICP_SEL, LPF_RES and LPF_CAP set the loop's charge pump and filter. UG306 gives
//    no table for them. For ICP_SEL and LPF_RES its default is "X", which "indicates that Gowin Software will
//    automatically calculate and set this parameter" (UG306 p81); for LPF_CAP it says only "static setting", default
//    2'b00. Gowin's software is not open source and is not used here. All three are left at those defaults.
//    WHAT THE OPEN TOOLS DO WITH THEM (read from apicula 0.36, gowin_pack.py, 2026-12-10): gowin_pack does not look at
//    these three parameters at all. From the phase detector's 50 MHz and the oscillator's 900 MHz it works out a
//    charge-pump current and picks a filter resistor by a formula of its authors' own (its source credits Gowin's
//    guide for the older families, UG286), and always writes LPF_CAP as 0. ../build.py part 6 reads the result back
//    from the packed file. NOT VERIFIED: that Gowin's software would choose the same, or that the PLL locks with it.
//    Everything else is left at its default (table 5-13): the other six outputs off, no phase shift, no spread
//    spectrum, no power-down. RESET is driven: see 3a. Unused inputs are tied low.
//
// 3. WHEN THE PLL COUNTS AS LOCKED. "The output LOCK signal may generate glitches during the locking process, so it
//    must be continuously monitored for at least 2ms to confirm that the PLL has been locked" (UG306 p74, note 1).
//    So a counter on the 50 MHz clock counts while LOCK is high and is cleared the moment LOCK is low; "ok" is set
//    when it has counted 2^19 = 524,288 clocks without a break: 524,288 / 50 MHz = 10.49 ms. LOCK clears the counter
//    directly, not through the clock, so a low pulse shorter than a clock period is not missed and a stopped clock
//    does not hide it. "go" is "ok" brought into the 36 MHz clock by two registers, cleared directly in the same way.
//    From the end of loading to "go": the lock time, 6 ms at most (DS1103 p72), and 10.49 ms.
//
// 3a. RESETTING A PLL THAT DOES NOT LOCK. Gowin, under the PLLA port table: "If the PLL is already operating while
//    the input clock is still unstable, it must be reset after the input clock has stabilized" (UG306 p74). The PLL
//    runs from the end of loading, and nothing read here says the module's oscillator (through its 10 nF) has
//    settled by then; nor can the design tell when it has. What it can tell is that "ok" has not come. So: a counter
//    on the 50 MHz counts while "ok" is low; when it reaches 2^20 clocks (20.97 ms) RESET ("all reset signal of PLL;
//    reset digital circuit, active-high", UG306 table 5-12, p72) is held high for 16 clocks (320 ns), and the count
//    starts again. Added 2026-12-10 (audit 2026-12-10, finding 25; tests/test_pll_reset.py); until then RESET was
//    tied low and a PLL that never locked left the board dead until the power was cycled.
//      why 2^20: a start that is merely slow is never reset. The worst normal start is the lock time, 6 ms
//        (TLOCKMAX, DS1103 table 3-37, p72), and 10.49 ms of watching: 16.5 ms, well inside 21 ms.
//      why 16 clocks: RSTMINPULSE, the shortest reset pulse, is 10 ns (DS1103 table 3-37, p72). One clock would do;
//        16 is margin. No reference for 16: design decision.
//      the pulse comes from a register on the 50 MHz, which is running whatever the PLL does, so it has no glitch.
//      The same counter also restarts a PLL that locked and later lost its lock for good.
//    "ok" is cleared at once by LOCK, not by the 50 MHz clock, so the counter's reading of it can be caught
//    changing; the worst that does is one count more or less.
//    NOT KNOWN: whether a reset makes a real PLLA lock that did not; how the PLL's output behaves during the pulse
//    (dual_top.v is held then anyway, hold = !go).
//
// 4. WHAT EVERY OUTPUT PIN DOES, FROM POWER-UP ON.
//    a. While the FPGA is loading its design: every pin is an input with a weak pull-up (DS1103 and UG985, quoted in
//       board/dual/circuit.py under "WHILE THE MODULE IS LOADING"). The board's 1.5 kohm pull-downs win against it
//       (board/dual/check.py, part 10); the chip selects' 2.2 kohm pull-ups agree with it.
//    b. From the end of loading until "go" (the PLL not yet locked, or lock lost later):
//         inh[5:0], inl[5:0], fpga_en[1:0], trip_reset[1:0], wdt_kick     DRIVEN LOW. These are the 17 lines the board
//                                                                         pulls down: bridges off, no enable request,
//                                                                         no trip reset, no watchdog kick
//         adc_sclk[1:0], adc_mosi[1:0]                                    DRIVEN LOW (nothing on the board pulls them)
//         adc_cs_n[1:0], cs_drv_n[1:0], can_tx                            HIGH-IMPEDANCE (not driven). The board's
//                                                                         2.2 kohm pull-ups hold the chip selects high,
//                                                                         "not selected"; the isolator reads an open
//                                                                         CAN_TX as high, "bus left alone"
//                                                                         (circuit.py, "THE ISOLATOR")
//       This is done HERE, with gates between dual_top.v and the pins, so it does not rest on what dual_top.v does
//       while its clock is not yet right. The pins have no pull of their own after loading (PULL_MODE=NONE in
//       tang25k.cst; "After the configuration is complete, the I/O state is None", UG304 p5).
//    c. After "go": whatever dual_top.v drives.
//    BETWEEN a. AND b. (read 2026-12-10, Gowin UG714-1.0.6E, 4.2.4 "Wake-up", p54): the outputs are enabled while the
//    global set/reset still holds every flip-flop at its initial value, then it is released. Every flip-flop here
//    starts at 0, so "go" is 0 and the gates above give b. from the first instant. NOT STATED by Gowin: whether a
//    combinational output can pulse at that instant. ../POWERUP.md has the whole sequence, power-on to first PWM.
//
// 5. HOLDING dual_top.v IN RESET. dual_top.v has no reset input. It resets itself for the first 256 clocks after
//    loading, and those clocks come from a PLL that has not locked. AS IT STANDS, its logic then runs for up to about
//    9 ms on a clock of no promised frequency (the data sheet says nothing about the output before lock; if the VCO
//    sat at its top, 1400 / 25 = 56 MHz, faster than the design is built for), and is NOT reset when the clock comes
//    right. Its outputs are gated (4b), so no pin moves; what is not clean is its inside: registers that may have
//    taken wrong values and are never cleared. The same holds if lock is lost and comes back.
//    A CLEAN HOLD NEEDS A RESET INPUT ON dual_top.v. The change wanted there, two lines (not made: that file is not
//    this one's to edit; MADE on 2026-12-10, so DUAL_TOP_HOLD must now be defined):
//        input  wire clk,                                  ->  input  wire clk, hold,
//        always @(posedge clk) if (rst) por <= por + 1'b1; ->  always @(posedge clk) if (hold) por <= 9'd0; else if (rst) por <= por + 1'b1;
//    With that, define DUAL_TOP_HOLD when building this file: "hold" is then high until "go", and dual_top.v starts
//    its own 256-clock reset from a locked clock, each time lock comes. test_cst.py builds that version too, from a
//    copy of dual_top.v with the two lines changed, so the day the change is made this file is known to fit it.
//    (Stopping the clock instead, with Gowin's DCE primitive, would need no change to dual_top.v, but after a lost
//    lock it would carry on from old values, and whether the open tools support DCE on this part is not known here.)
module tang25k_top (
    input  wire clk50,                       // ball E2: the module's 50 MHz oscillator
    output wire [5:0] inh, inl,
    output wire [1:0] fpga_en, cs_drv_n,
    input  wire [1:0] nfault,
    output wire [1:0] adc_sclk, adc_cs_n, adc_mosi,
    input  wire [1:0] adc_miso_a, adc_miso_b,
    input  wire [1:0] enc_a, enc_b, enc_z,
    input  wire [1:0] trip,
    output wire [1:0] trip_reset,
    input  wire can_rx, sys_ok,
    output wire can_tx,
    output wire wdt_kick
);
    wire clk36, lock;
    reg  pll_reset = 1'b0;                   // 3a
    PLLA #(
        .FCLKIN("50"), .IDIV_SEL(1), .FBDIV_SEL(1), .MDIV_SEL(18), .MDIV_FRAC_SEL(0),
        .ODIV0_SEL(25), .ODIV0_FRAC_SEL(0), .CLKOUT0_EN("TRUE"), .CLKFB_SEL("INTERNAL")
        // ICP_SEL, LPF_RES, LPF_CAP: left at their defaults, see 2 above. NOT VERIFIED.
    ) pll (
        .CLKIN(clk50), .CLKFB(1'b0), .RESET(pll_reset), .PLLPWD(1'b0), .RESET_I(1'b0), .RESET_O(1'b0),
        .PSSEL(3'b000), .PSDIR(1'b0), .PSPULSE(1'b0), .SSCPOL(1'b0), .SSCON(1'b0), .SSCMDSEL(7'd0), .SSCMDSEL_FRAC(3'd0),
        .MDCLK(1'b0), .MDOPC(2'b00), .MDAINC(1'b0), .MDWDI(8'd0),
        .LOCK(lock), .CLKOUT0(clk36)
    );

    // TI ADS7038 SBAS979C p7 tPU allows 5 ms after AVDD rises.
    // The 10.49 ms guard also covers up to 5 ms rail skew after LOCK.
    // LOCK cannot prove rail timing. Verify the skew on the module.
    // 3: LOCK high without a break for 2^19 clocks of 50 MHz
    reg [18:0] seen = 19'd0;
    reg        ok = 1'b0;
    always @(posedge clk50 or negedge lock)
        if (!lock) begin seen <= 19'd0; ok <= 1'b0; end
        else if (&seen) ok <= 1'b1;
        else seen <= seen + 1'b1;
    reg [1:0] ok36 = 2'b00;
    always @(posedge clk36 or negedge ok)
        if (!ok) ok36 <= 2'b00;
        else ok36 <= {ok36[0], 1'b1};
    wire go = ok36[1];

    // 3a: "ok" low for 2^20 clocks of 50 MHz -> RESET high for 16 clocks, then count again
    localparam [20:0] WAIT = 21'd1048576, PULSE = 21'd16;
    reg [20:0] waited = 21'd0;
    always @(posedge clk50)
        if (ok) begin waited <= 21'd0; pll_reset <= 1'b0; end
        else if (waited == WAIT + PULSE - 1'b1) begin waited <= 21'd0; pll_reset <= 1'b0; end
        else begin waited <= waited + 1'b1; pll_reset <= (waited >= WAIT - 1'b1); end

    wire [5:0] d_inh, d_inl;
    wire [1:0] d_fpga_en, d_cs_drv_n, d_adc_sclk, d_adc_cs_n, d_adc_mosi, d_trip_reset;
    wire       d_can_tx, d_wdt_kick;
    dual_top dual (
        .clk(clk36),
`ifdef DUAL_TOP_HOLD
        .hold(!go),
`endif
        .inh(d_inh), .inl(d_inl), .fpga_en(d_fpga_en), .cs_drv_n(d_cs_drv_n), .nfault(nfault),
        .adc_sclk(d_adc_sclk), .adc_cs_n(d_adc_cs_n), .adc_mosi(d_adc_mosi), .adc_miso_a(adc_miso_a), .adc_miso_b(adc_miso_b),
        .enc_a(enc_a), .enc_b(enc_b), .enc_z(enc_z), .trip(trip), .trip_reset(d_trip_reset),
        .can_rx(can_rx), .sys_ok(sys_ok), .can_tx(d_can_tx), .wdt_kick(d_wdt_kick)
    );

    // 4b: low until "go"
    assign inh        = d_inh        & {6{go}};
    assign inl        = d_inl        & {6{go}};
    assign fpga_en    = d_fpga_en    & {2{go}};
    assign trip_reset = d_trip_reset & {2{go}};
    assign wdt_kick   = d_wdt_kick   & go;
    assign adc_sclk   = d_adc_sclk   & {2{go}};
    assign adc_mosi   = d_adc_mosi   & {2{go}};
    // 4b: not driven until "go"
    assign adc_cs_n[0] = go ? d_adc_cs_n[0] : 1'bz;
    assign adc_cs_n[1] = go ? d_adc_cs_n[1] : 1'bz;
    assign cs_drv_n[0] = go ? d_cs_drv_n[0] : 1'bz;
    assign cs_drv_n[1] = go ? d_cs_drv_n[1] : 1'bz;
    assign can_tx      = go ? d_can_tx      : 1'bz;
endmodule
