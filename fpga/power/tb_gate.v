// Test bench for counting switching activity: the BUILT trial design (the netlist yosys makes, not the Verilog
// source) drives the same motor model as ../trial/tb.v, held still at 30 A. Only the design's pins are used, since
// the built design has no internal names left. power.py adds the probes and reads the counts.
`timescale 1ns/1ps
module tb;
    parameter real VBUS = 50.4, R = 0.039, L = 16e-6, FS = 165.0, DT = 1.0 / 36e6;
    reg clk = 0;
    always #13.888889 clk = ~clk;
    reg enc_a = 0, enc_b = 0, enc_z = 0, link_rx = 1, logic_present = 1, drv_nfault = 1;
    wire [2:0] inh, inl, led;
    wire drv_enable, adc_sclk, adc_cs_n, adc_mosi, link_tx, wdt_kick;
    reg  adc_miso_a = 0, adc_miso_b = 0;
    trial_top dut (.clk(clk), .inh(inh), .inl(inl), .drv_enable(drv_enable), .drv_nfault(drv_nfault),
        .adc_sclk(adc_sclk), .adc_cs_n(adc_cs_n), .adc_mosi(adc_mosi), .adc_miso_a(adc_miso_a), .adc_miso_b(adc_miso_b), .enc_a(enc_a),
        .enc_b(enc_b), .enc_z(enc_z), .link_rx(link_rx), .logic_present(logic_present), .link_tx(link_tx),
        .wdt_kick(wdt_kick), .led(led));

    // ---- motor (as ../trial/tb.v)
    real i [0:2];
    real v [0:2];
    real vn;
    integer k, on_n;
    reg open [0:2];
    initial begin i[0] = 0; i[1] = 0; i[2] = 0; end
    always @(posedge clk) begin
        on_n = 0; vn = 0;
        for (k = 0; k < 3; k = k + 1) begin
            open[k] = 0;
            if (inh[k] === 1'b1 && drv_enable === 1'b1) v[k] = VBUS;
            else if (inl[k] === 1'b1 && drv_enable === 1'b1) v[k] = 0;
            else if (i[k] > 0.02) v[k] = 0;
            else if (i[k] < -0.02) v[k] = VBUS;
            else open[k] = 1;
            if (!open[k]) begin on_n = on_n + 1; vn = vn + v[k]; end
        end
        if (on_n >= 2) begin
            vn = vn / on_n;
            for (k = 0; k < 3; k = k + 1)
                if (open[k]) i[k] = 0; else i[k] = i[k] + DT * (v[k] - vn - R * i[k]) / L;
        end else begin i[0] = 0; i[1] = 0; i[2] = 0; end
    end
    // ---- the two converters (as ../trial/tb.v); a new round of two frames starts after chip select has rested
    integer frame = 0, rest = 0;
    reg [15:0] sha, shb;
    function [11:0] code(input real amps);
        integer c;
        begin
            c = 2048 + $rtoi(amps / FS * 2048.0 + (amps >= 0 ? 0.5 : -0.5));
            code = (c < 0) ? 12'd0 : (c > 4095) ? 12'd4095 : c[11:0];
        end
    endfunction
    always @(posedge clk) begin rest = (adc_cs_n === 1'b0) ? 0 : rest + 1; if (rest > 100) frame = 0; end
    always @(negedge adc_cs_n) begin
        sha = {code(frame == 0 ? i[0] : i[2]), 4'b0};
        shb = {code(i[1]), 4'b0};
        adc_miso_a = sha[15]; adc_miso_b = shb[15];
    end
    always @(negedge adc_sclk) if (adc_cs_n === 1'b0) begin
        sha = {sha[14:0], 1'b0}; shb = {shb[14:0], 1'b0};
        adc_miso_a = sha[15]; adc_miso_b = shb[15];
    end
    always @(posedge adc_cs_n) frame = (frame + 1) % 2;
    // ---- the logic side
    task automatic send_byte(input [7:0] b);
        integer n;
        begin
            link_rx = 0; #1000;
            for (n = 0; n < 8; n = n + 1) begin link_rx = b[n]; #1000; end
            link_rx = 1; #1000;
        end
    endtask
    task automatic send(input [7:0] addr, input [15:0] value);
        begin send_byte(8'hA5); send_byte(addr | 8'h80); send_byte(value[15:8]); send_byte(value[7:0]); end
    endtask

    // ---- the counting window: PERIODS PWM periods of steady running
    parameter integer PERIODS = 10;
    reg counting = 0;
    integer clocks = 0, pwm_edges = 0, n;
    always @(posedge clk) if (counting) clocks = clocks + 1;
    always @(inh[0]) if (counting) pwm_edges = pwm_edges + 1;
    probes p ();
    initial begin
        #20000;
        for (n = 0; n < 100; n = n + 1) begin
            case (n % 4) 0: enc_a = 1; 1: enc_b = 1; 2: enc_a = 0; default: enc_b = 0; endcase
            #200;
        end
        send(8'd3, 2696); send(8'd4, 2629); send(8'd1, 5957); send(8'd5, 0); send(8'd0, 16'd1);
        // heartbeats every 0.5 ms; 40 periods to settle, then count
        for (n = 0; n < 5; n = n + 1) begin #460000; send(8'd5, 0); end
        @(posedge clk); counting = 1;
        fork
            begin #(PERIODS * 50000); end
            begin #250000; send(8'd5, 0); end
        join
        @(posedge clk); counting = 0;
        $display("CLOCKS %0d", clocks);
        $display("PWM_EDGES %0d", pwm_edges);
        $display("CURRENT %f", i[1]);
        p.show;
        $finish;
    end
endmodule
