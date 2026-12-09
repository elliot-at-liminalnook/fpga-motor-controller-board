`default_nettype none
// The channel board's FPGA, ball for ball: the trial design (../trial/rtl) with the board's own names on its ports.
// Every port below is a net on the board with exactly that name (board/channel/circuit.py, FPGA_BALLS); which ball each
// is on is in channel.lpf, which pins.py writes from circuit.py. check.py fails if the three disagree.
//
// Since 2026-11-29 the FPGA is a Lattice ECP5 (LFE5U-45F, board/decisions.md, 33), and the board has every feature: this
// file drives the new pins to safe levels and leaves their use to the work still to do.
//
// What this file adds to the trial:
//   - the clock: the board's oscillator gives 12 MHz on ball A7; the ECP5's PLL makes the 36 MHz the trial was written for:
//     12 x CLKFB_DIV / CLKI_DIV = 12 x 3 / 1 = 36 MHz, with the PLL's oscillator at 36 x CLKOP_DIV = 36 x 17 = 612 MHz,
//     inside 400 to 800 MHz (Lattice FPGA-DS-02012 p72). The numbers are ecppll's (prjtrellis); check.py asks it again.
//   - commands over CAN FD (can_regs.v) in place of the trial's serial port;
//   - the encoder from the board's first encoder port (ENC1_A, B, Z);
//   - the power hold: once loaded, the FPGA keeps the battery switch on;
//   - the overcurrent trip's latch is re-armed (a rising edge on TRIP_RESET) while the bridge is commanded off.
// NOT DONE, each a PLACEHOLDER below:
//   - the gate driver is never written to (CS_DRV stays high): it runs on its power-on settings, wrong for these MOSFETs;
//   - both filter switches are left open (the fast setting);
//   - the brake resistor's switch and the holding brake are left off (the brake holds); the comparator still runs the
//     brake resistor by itself above 57 V;
//   - the second encoder port, the Hall sensors, the limit switches, the force converter, the motion sensor, the
//     identity memory and the expansion pins are read by nothing;
//   - the sensor supply is switched on at 3.3 V for the encoder; nothing watches its fault line;
//   - converter channels beyond the three currents are not read.
module channel_top (
    input  wire CLK12,
    output wire INH_A, INL_A, INH_B, INL_B, INH_C, INL_C,
    output wire FPGA_EN,
    input  wire nFAULT,
    output wire SCLK, MOSI, CS_ADC, CS_DRV,
    input  wire MISO, MISO2,
    output wire FLASH_CS, FLASH_DI,
    input  wire FLASH_DO,
    input  wire CAN_RX_R, RUN_R, LOGIC_LOST_R,
    output wire CAN_TX,
    output wire WDT_KICK,
    output wire LED_RUN, LED_FAULT, LED_LINK,
    output wire CURR_FILTER, PHASE_FILTER,
    input  wire ENC1_A, ENC1_B, ENC1_Z, ENC2_A, ENC2_B, ENC2_Z,
    output wire ENC1_CLK, ENC2_CLK,
    input  wire HALL_A_N, HALL_B_N, HALL_C_N, LIM1, LIM2,   // the Hall lines arrive INVERTED since 2026-12-06 (board/channel/circuit.py)
    input  wire TRIP, OV_HW, PWR_FLT_I, PWR_FLT_T, SENS_FAULT_N, BTN_N, USB_ABSENT,
    output wire CHOP_FPGA, BRAKE_PWM, TRIP_RESET, POWER_HOLD, SENS_5V_SEL, SENS_ON,
    output wire S_SCLK, S_MOSI, CS_LOAD, CS_IMU, ID_SCL,
    input  wire S_MISO, LOAD_DRDY, IMU_INT1, IMU_INT2, ID_SDA,
    input  wire X0, X1, X2, X3, X4, X5, X6, X7, X8, X9, X10, X11, X12, X13, X14, X15
);
    wire clk, locked;
    (* FREQUENCY_PIN_CLKI="12" *) (* FREQUENCY_PIN_CLKOP="36" *)
    EHXPLLL #(.PLLRST_ENA("DISABLED"), .INTFB_WAKE("DISABLED"), .STDBY_ENABLE("DISABLED"), .DPHASE_SOURCE("DISABLED"),
              .OUTDIVIDER_MUXA("DIVA"), .OUTDIVIDER_MUXB("DIVB"), .OUTDIVIDER_MUXC("DIVC"), .OUTDIVIDER_MUXD("DIVD"),
              .CLKI_DIV(1), .CLKOP_ENABLE("ENABLED"), .CLKOP_DIV(17), .CLKOP_CPHASE(8), .CLKOP_FPHASE(0),
              .FEEDBK_PATH("CLKOP"), .CLKFB_DIV(3)) pll (
        .RST(1'b0), .STDBY(1'b0), .CLKI(CLK12), .CLKOP(clk), .CLKFB(clk), .CLKINTFB(),
        .PHASESEL0(1'b0), .PHASESEL1(1'b0), .PHASEDIR(1'b1), .PHASESTEP(1'b1), .PHASELOADREG(1'b1),
        .PLLWAKESYNC(1'b0), .ENCLKOP(1'b0), .LOCK(locked));

    wire [2:0] inh, inl, led;
    wire run;
    // "The logic side is there and says run": LOGIC_LOST is high when the logic side has no power, RUN is low for stop.
    // Either one makes the FPGA ramp the current down. The enable chain's hardware acts on both without the FPGA.
    wire logic_present = !LOGIC_LOST_R && RUN_R;
    trial_top #(.USE_CAN(1)) core (.clk(clk),
        .inh(inh), .inl(inl), .drv_enable(run), .drv_nfault(nFAULT && locked),
        .adc_sclk(SCLK), .adc_cs_n(CS_ADC), .adc_mosi(MOSI), .adc_miso_a(MISO), .adc_miso_b(MISO2),
        .enc_a(ENC1_A), .enc_b(ENC1_B), .enc_z(ENC1_Z),
        .link_rx(CAN_RX_R), .link_tx(CAN_TX), .logic_present(logic_present),
        .wdt_kick(WDT_KICK), .led(led));
    assign {INH_C, INH_B, INH_A} = inh;
    assign {INL_C, INL_B, INL_A} = inl;
    assign FPGA_EN = run;
    // The trip latch takes a rising edge on TRIP_RESET to re-arm (board/channel/circuit.py, the hardware overcurrent trip).
    // While the bridge is commanded off, a slow square wave gives it one every 7 ms or so; while it runs, none.
    reg [17:0] slow = 0;
    always @(posedge clk) slow <= slow + 1'b1;
    assign TRIP_RESET = !run && slow[17];
    assign POWER_HOLD = 1'b1;           // once loaded, keep the battery switch on (the push button started it)
    assign CS_DRV = 1'b1;               // PLACEHOLDER: the gate driver is not written to
    assign FLASH_CS = 1'b1;             // the flash is not selected
    assign FLASH_DI = 1'b0;
    assign CURR_FILTER = 1'b0;          // PLACEHOLDER: switches open, the fast setting (circuit.py: high = closed)
    assign PHASE_FILTER = 1'b0;
    assign CHOP_FPGA = 1'b0;            // PLACEHOLDER: the comparator alone runs the brake resistor
    assign BRAKE_PWM = 1'b0;            // PLACEHOLDER: the holding brake's coil off, the brake holds
    assign SENS_5V_SEL = 1'b0;          // PLACEHOLDER: the sensor supply at 3.3 V ...
    assign SENS_ON = 1'b1;              // ... and on, for the encoder
    assign ENC1_CLK = 1'b0;             // PLACEHOLDER: no absolute encoder read
    assign ENC2_CLK = 1'b0;
    assign S_SCLK = 1'b0;               // PLACEHOLDER: the sensors' bus idle, nothing selected
    assign S_MOSI = 1'b0;
    assign CS_LOAD = 1'b1;
    assign CS_IMU = 1'b1;
    assign ID_SCL = 1'b1;               // PLACEHOLDER: the identity memory not read
    // The lights are lit while their pin is low (circuit.py, STATUS LIGHTS).
    assign LED_RUN   = !led[1];
    assign LED_FAULT = !(led[2] || TRIP || !PWR_FLT_I);
    assign LED_LINK  = !led[0];         // PLACEHOLDER: one clock per heartbeat, too short to see
endmodule
