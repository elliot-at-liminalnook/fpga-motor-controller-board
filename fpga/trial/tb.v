// Test bench: the trial design drives a model of the motor, held still ("locked rotor"), through models of the six
// MOSFETs and the converter. It writes one line per PWM period and one per event to tb.log; check.py reads that.
//
// The motor model: three windings joined at a star point, each R ohms and L henries, no back-EMF because the rotor
// does not turn. A phase's bridge output is at VBUS when its high switch is on, at 0 when its low switch is on.
// With both off, the current keeps flowing through a MOSFET's built-in diode: to 0 V if it flows out of the
// bridge, to VBUS if it flows in (the diode's own 1 V or so is left out). With no current the phase is open.
`timescale 1ns/1ps
module tb;
    parameter DEAD = 15;
    parameter HALF = 900;
    parameter TIMEOUT = 40;                 // periods; short, to keep the run short
    parameter RAMP_STEP = 60;
    parameter integer SCENARIO = 0;         // 0: everything. 1: only the run to a steady current.
    parameter real VBUS = 50.4, R = 0.039, L = 16e-6, FS = 165.0, DT = 1.0 / 36e6;
    parameter integer IQ_TARGET = 5957;     // 30 A
    parameter integer KP = 2696, KI = 2629;

    reg clk = 0;
    always #13.888889 clk = ~clk;

    reg enc_a = 0, enc_b = 0, enc_z = 0, link_rx = 1, logic_present = 1, drv_nfault = 1;
    wire [2:0] inh, inl, led;
    wire drv_enable, adc_sclk, adc_cs_n, adc_mosi, link_tx, wdt_kick;
    reg  adc_miso_a = 0, adc_miso_b = 0;
    reg  break_b = 0;                       // 1: converter 2 reads zero current whatever flows (a broken sensor)
    trial_top #(.HALF(HALF), .DEAD(DEAD), .TIMEOUT(TIMEOUT), .RAMP_STEP(RAMP_STEP)) dut (.clk(clk), .inh(inh), .inl(inl),
        .drv_enable(drv_enable), .drv_nfault(drv_nfault), .adc_sclk(adc_sclk), .adc_cs_n(adc_cs_n),
        .adc_mosi(adc_mosi), .adc_miso_a(adc_miso_a), .adc_miso_b(adc_miso_b), .enc_a(enc_a), .enc_b(enc_b), .enc_z(enc_z), .link_rx(link_rx),
        .logic_present(logic_present), .link_tx(link_tx), .wdt_kick(wdt_kick), .led(led));

    integer f;
    initial f = $fopen("tb.log", "w");

    // ---- motor
    real i [0:2];
    real v [0:2];
    real vn, peak;
    real at_sample [0:2];                   // the three currents at the instant the converters sample A and B
    integer k, on, both, short_dead, on_while_off, off_for, kicks;
    reg kick_was;
    reg open [0:2];
    integer off_since [0:5];                // clocks since each of the six switches went off
    reg [5:0] was;
    initial begin
        i[0] = 0; i[1] = 0; i[2] = 0; both = 0; short_dead = 0; was = 0; peak = 0;
        on_while_off = 0; off_for = 0; kicks = 0; kick_was = 0;
        for (k = 0; k < 6; k = k + 1) off_since[k] = 1000;
    end
    always @(posedge clk) begin
        on = 0; vn = 0;
        for (k = 0; k < 3; k = k + 1) begin
            open[k] = 0;
            if (inh[k] && inl[k]) both = both + 1;
            if (inh[k] && drv_enable) v[k] = VBUS;
            else if (inl[k] && drv_enable) v[k] = 0;
            else if (i[k] > 0.02) v[k] = 0;
            else if (i[k] < -0.02) v[k] = VBUS;
            else open[k] = 1;
            if (!open[k]) begin on = on + 1; vn = vn + v[k]; end
        end
        if (on >= 2) begin
            vn = vn / on;
            for (k = 0; k < 3; k = k + 1)
                if (open[k]) i[k] = 0; else i[k] = i[k] + DT * (v[k] - vn - R * i[k]) / L;
        end else begin i[0] = 0; i[1] = 0; i[2] = 0; end
        for (k = 0; k < 3; k = k + 1) if (i[k] > peak) peak = i[k]; else if (-i[k] > peak) peak = -i[k];
        // dead time, as seen at the pins: when a switch turns on, how long has its partner been off?
        for (k = 0; k < 3; k = k + 1) begin
            if (inh[k] && !was[k]   && off_since[k + 3] < DEAD) short_dead = short_dead + 1;
            if (inl[k] && !was[k+3] && off_since[k]     < DEAD) short_dead = short_dead + 1;
            off_since[k]     = inh[k] ? 0 : off_since[k] + 1;
            off_since[k + 3] = inl[k] ? 0 : off_since[k + 3] + 1;
        end
        was = {inl, inh};
        // a switch commanded on more than 3 clocks after ENABLE went low
        off_for = drv_enable ? 0 : off_for + 1;
        if (off_for > 3 && (inh != 0 || inl != 0)) on_while_off = on_while_off + 1;
        if (wdt_kick !== kick_was && !dut.rst) kicks = kicks + 1;
        kick_was = wdt_kick;
    end

    // ---- the two converters. Both take their sample at the same falling chip select. Converter 1 gives phase A in
    //      the first frame of a round and phase C in the second; converter 2 gives phase B.
    integer frame = 0;
    reg [15:0] sha, shb;
    function [11:0] code(input real amps);
        integer c;
        begin
            c = 2048 + $rtoi(amps / FS * 2048.0 + (amps >= 0 ? 0.5 : -0.5));
            code = (c < 0) ? 12'd0 : (c > 4095) ? 12'd4095 : c[11:0];
        end
    endfunction
    always @(negedge adc_cs_n) begin
        sha = {code(frame == 0 ? i[0] : i[2]), 4'b0};
        shb = {break_b ? 12'd2048 : code(i[1]), 4'b0};
        adc_miso_a = sha[15]; adc_miso_b = shb[15];
        if (frame == 0) begin at_sample[0] = i[0]; at_sample[1] = i[1]; at_sample[2] = i[2]; end
    end
    always @(negedge adc_sclk) if (!adc_cs_n) begin
        sha = {sha[14:0], 1'b0}; shb = {shb[14:0], 1'b0};
        adc_miso_a = sha[15]; adc_miso_b = shb[15];
    end
    always @(posedge adc_cs_n) frame = (frame + 1) % 2;
    always @(posedge clk) if (dut.sample) frame = 0;          // each round starts again at the first frame

    // ---- one line per PWM period, when the current-loop sum is finished
    integer period = 0, since_sample = 0, latency = 0;
    always @(posedge clk) begin
        since_sample = dut.sample ? 0 : since_sample + 1;
        if (dut.foc_done) latency = since_sample;
    end
    always @(posedge clk) if (dut.foc_done) begin
        period = period + 1;
        $fdisplay(f, "REC %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %f %f %f",
            period, dut.ia, dut.ib, dut.ic, dut.angle, dut.foc.sin, dut.foc.cos, dut.id, dut.iq, dut.vd, dut.vq,
            dut.cmp_a, dut.cmp_b, dut.cmp_c, dut.id_ref, dut.iq_ref, dut.state, at_sample[0], at_sample[1], at_sample[2]);
    end
    // ---- events
    reg [1:0] st_was = 0;
    reg en_was = 0;
    always @(posedge clk) begin
        if (dut.heartbeat) $fdisplay(f, "EVT heartbeat %0d", period);
        if (dut.state != st_was) $fdisplay(f, "EVT state%0d %0d", dut.state, period);
        if (drv_enable != en_was) $fdisplay(f, "EVT enable%0d %0d %f %f %f %f", drv_enable, period, peak, i[0], i[1], i[2]);
        st_was = dut.state; en_was = drv_enable;
    end

    // ---- the logic side
    task automatic send_byte(input [7:0] b);
        integer n;
        begin
            link_rx = 0; #1000;
            for (n = 0; n < 8; n = n + 1) begin link_rx = b[n]; #1000; end
            link_rx = 1; #1000;
        end
    endtask
    reg busy = 0;
    task automatic send(input [7:0] addr, input [15:0] value);
        begin
            while (busy) #100;
            busy = 1;
            send_byte(8'hA5); send_byte(addr | 8'h80); send_byte(value[15:8]); send_byte(value[7:0]);
            busy = 0;
        end
    endtask
    reg beating = 0;
    always begin #500000; if (beating) send(8'd5, 16'd0); end      // a heartbeat every 0.5 ms
    task periods(input integer n);
        integer target;
        begin target = period + n; while (period < target) @(posedge clk); end
    endtask
    task mark(input [8*24-1:0] name);
        $fdisplay(f, "EVT %0s %0d", name, period);
    endtask

    // a design that stalls must not hang the test: stop at 60 ms (a full run takes 21 ms)
    initial begin #60000000; $fdisplay(f, "EVT timed_out 0"); $fclose(f); $finish; end

    integer n;
    initial begin
        #20000;
        // turn the encoder 100 counts: electrical angle 100 x 56 / 65536 of a turn = 30.8 degrees
        for (n = 0; n < 100; n = n + 1) begin
            case (n % 4) 0: enc_a = 1; 1: enc_b = 1; 2: enc_a = 0; default: enc_b = 0; endcase
            #200;
        end
        $fdisplay(f, "EVT count %0d", dut.count);
        send(8'd3, KP); send(8'd4, KI); send(8'd1, IQ_TARGET);
        beating = 1; send(8'd5, 0); send(8'd0, 16'd1);
        mark("run");
        periods(60);
        if (SCENARIO == 0) begin
            // 1. the heartbeat stops (a crashed computer)
            mark("silence"); beating = 0;
            periods(TIMEOUT + IQ_TARGET / RAMP_STEP + 20);
            mark("after_silence");
            // 2. the logic side loses power
            beating = 1; send(8'd5, 0); send(8'd0, 16'd3); send(8'd0, 16'd1);
            periods(40);
            mark("unplug"); logic_present = 0; beating = 0;
            periods(IQ_TARGET / RAMP_STEP + 20);
            mark("after_unplug");
            // 3. too much current is asked for: 90 A against the 80 A limit
            logic_present = 1; peak = 0; beating = 1; send(8'd5, 0); send(8'd1, 16'd17873); send(8'd0, 16'd3); send(8'd0, 16'd1);
            mark("overcurrent");
            periods(40);
            $fdisplay(f, "EVT status %0d %f", {dut.fault_sense, dut.fault_link, dut.fault_over, dut.run}, peak);
            // 4. a sensor breaks: converter 2 reads zero while 30 A flows
            send(8'd1, IQ_TARGET); send(8'd0, 16'd3); send(8'd0, 16'd1);
            periods(40);
            mark("sensor"); break_b = 1; peak = 0;
            periods(20);
            $fdisplay(f, "EVT status2 %0d %f", {dut.fault_sense, dut.fault_link, dut.fault_over, dut.run}, peak);
        end
        repeat (10) @(posedge clk);
        $fdisplay(f, "EVT both_on %0d", both);
        $fdisplay(f, "EVT short_dead %0d", short_dead);
        $fdisplay(f, "EVT on_while_off %0d", on_while_off);
        $fdisplay(f, "EVT latency %0d", latency);
        $fdisplay(f, "EVT kicks %0d %0d", kicks, period);
        $fclose(f);
        $finish;
    end
endmodule
