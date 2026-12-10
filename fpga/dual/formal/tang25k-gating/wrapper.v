// Properties for tang25k_top.v (fpga/dual/rtl). The yosys script first flattens tang25k_top with
// PLLA and dual_top as empty stubs, makes every stub output a free input (the solver picks any value
// at every step, so LOCK and the 36 MHz clock may glitch, stop or run at any rate, and dual_top may
// drive anything), exposes the internal nets lock, go and dual.hold as outputs, and renames the
// module "dut". This wrapper then states the properties on those nets and the real output pins.
module wrapper (output wire ok_gate, output wire ok_hold, output wire ok_lock, output wire ok_spi);
    wire [5:0] inh, inl;
    wire [1:0] fpga_en, trip_reset, adc_sclk, adc_mosi;
    wire       wdt_kick, lock, go, hold;
    dut d (
        .inh(inh), .inl(inl), .fpga_en(fpga_en), .trip_reset(trip_reset), .wdt_kick(wdt_kick),
        .adc_sclk(adc_sclk), .adc_mosi(adc_mosi),
        .lock(lock), .go(go), .\dual.hold (hold)
    );
    // 1. While go is low, no gate command, enable request, trip reset or watchdog kick reaches a pin.
    assign ok_gate = go | (inh == 6'd0 && inl == 6'd0 && fpga_en == 2'd0 && trip_reset == 2'd0 && wdt_kick == 1'b0);
    // 2. While go is low, dual_top is held in reset (its hold input is high).
    assign ok_hold = go | hold;
    // 3. go is low at every instant LOCK is low: it falls within 0 clocks of LOCK falling,
    //    with no clock edge needed on either clock.
    assign ok_lock = lock | !go;
    // 4. (extra) the ADC clock and data lines are also low while go is low.
    assign ok_spi  = go | (adc_sclk == 2'd0 && adc_mosi == 2'd0);
endmodule
