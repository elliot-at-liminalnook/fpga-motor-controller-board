// Test bench for can_fd.v: two controllers, A and B, on one bus, each with its own clock (B's runs 0.3 % slow) and
// 100 ns of delay between the bus and each controller's input. Everything that happens is written to can.log;
// The bench changes its signals on the falling clock edge, so the controllers always see settled values.
// check.py reads that and compares it with canfd_ref.py and with sigrok's decoder.
`timescale 1ns/1ps
module tb;
    parameter integer NF = 1;               // frames in frames.hex, 67 words each: id, length code, BRS, 64 data bytes
    reg clka = 0, clkb = 0;
    always #13.888889 clka = ~clka;
    always #13.930556 clkb = ~clkb;
    reg rsta = 1, rstb = 1, inj = 1;
    wire txa, txb;
    wire bus = txa & txb & inj;
    wire #100 rxa = bus;
    wire #100 rxb = bus;

    reg         req_a = 0, req_b = 0, we_a = 0, we_b = 0;
    reg  [10:0] id_a, id_b;
    reg  [3:0]  dlc_a, dlc_b;
    reg         brs_a, brs_b;
    reg  [5:0]  wa_a, wa_b, ra_a = 0, ra_b = 0;
    reg  [7:0]  wd_a, wd_b;
    wire        done_a, done_b, val_a, val_b, pas_a, pas_b, off_a, off_b, err_a, err_b;
    wire [10:0] rid_a, rid_b;
    wire [3:0]  rdlc_a, rdlc_b;
    wire [7:0]  rd_a, rd_b, rec_a, rec_b;
    wire [8:0]  tec_a, tec_b;
    can_fd a (.clk(clka), .rst(rsta), .can_rx(rxa), .can_tx(txa), .tx_req(req_a), .tx_id(id_a), .tx_dlc(dlc_a),
        .tx_brs(brs_a), .tx_we(we_a), .tx_waddr(wa_a), .tx_wdata(wd_a), .tx_done(done_a), .rx_valid(val_a),
        .rx_id(rid_a), .rx_dlc(rdlc_a), .rx_raddr(ra_a), .rx_rdata(rd_a), .tec(tec_a), .rec(rec_a),
        .passive(pas_a), .busoff(off_a), .error(err_a));
    can_fd b (.clk(clkb), .rst(rstb), .can_rx(rxb), .can_tx(txb), .tx_req(req_b), .tx_id(id_b), .tx_dlc(dlc_b),
        .tx_brs(brs_b), .tx_we(we_b), .tx_waddr(wa_b), .tx_wdata(wd_b), .tx_done(done_b), .rx_valid(val_b),
        .rx_id(rid_b), .rx_dlc(rdlc_b), .rx_raddr(ra_b), .rx_rdata(rd_b), .tec(tec_b), .rec(rec_b),
        .passive(pas_b), .busoff(off_b), .error(err_b));

    integer f;
    initial f = $fopen("can.log", "w");
    always @(bus) $fdisplay(f, "BUS %0t %0d", $time, bus);
    always @(posedge clka) begin
        if (done_a) $fdisplay(f, "TXDONE A %0t", $time);
        if (err_a)  $fdisplay(f, "ERR A %0t", $time);
    end
    always @(posedge clkb) begin
        if (done_b) $fdisplay(f, "TXDONE B %0t", $time);
        if (err_b)  $fdisplay(f, "ERR B %0t", $time);
    end
    function [6:0] dlc2len(input [3:0] d);
        case (d) 9: dlc2len = 12; 10: dlc2len = 16; 11: dlc2len = 20; 12: dlc2len = 24; 13: dlc2len = 32;
                 14: dlc2len = 48; 15: dlc2len = 64; default: dlc2len = d; endcase
    endfunction
    // a received frame: read its bytes out of the controller's store, then log them as one line
    integer ia, ib;
    reg [7:0] got_a [0:63];
    reg [7:0] got_b [0:63];
    always @(posedge clkb) if (val_b) begin
        for (ib = 0; ib < dlc2len(rdlc_b); ib = ib + 1) begin
            ra_b = ib; @(negedge clkb); @(negedge clkb); got_b[ib] = rd_b;
        end
        $fwrite(f, "RX B %0t %0h %0d", $time, rid_b, rdlc_b);
        for (ib = 0; ib < dlc2len(rdlc_b); ib = ib + 1) $fwrite(f, " %02h", got_b[ib]);
        $fwrite(f, "\n");
    end
    always @(posedge clka) if (val_a) begin
        for (ia = 0; ia < dlc2len(rdlc_a); ia = ia + 1) begin
            ra_a = ia; @(negedge clka); @(negedge clka); got_a[ia] = rd_a;
        end
        $fwrite(f, "RX A %0t %0h %0d", $time, rid_a, rdlc_a);
        for (ia = 0; ia < dlc2len(rdlc_a); ia = ia + 1) $fwrite(f, " %02h", got_a[ia]);
        $fwrite(f, "\n");
    end

    reg [15:0] frames [0:67 * 64 - 1];
    integer n, j, guard;
    task load_a(input integer base);
        begin
            for (j = 0; j < 64; j = j + 1) begin
                @(negedge clka); we_a = 1; wa_a = j; wd_a = frames[base + 3 + j][7:0];
            end
            @(negedge clka); we_a = 0;
            id_a = frames[base][10:0]; dlc_a = frames[base + 1][3:0]; brs_a = frames[base + 2][0];
        end
    endtask
    task fill_b(input [7:0] v);
        begin
            for (j = 0; j < 64; j = j + 1) begin @(negedge clkb); we_b = 1; wa_b = j; wd_b = v + j; end
            @(negedge clkb); we_b = 0;
        end
    endtask
    task counters(input [8*12-1:0] name);
        $fdisplay(f, "CNT %0s %0t %0d %0d %0d %0d %0d %0d", name, $time, tec_a, rec_a, tec_b, rec_b, pas_a, off_a);
    endtask
    task wait_done_a;
        begin guard = 0; while (!done_a && guard < 400000) begin @(posedge clka); guard = guard + 1; end end
    endtask

    initial begin
        $readmemh("frames.hex", frames);
        #1000 rsta = 0; rstb = 0;
        #400000;                                                   // both wait for a quiet bus before joining
        // 1. every frame in the file, A to B
        $fdisplay(f, "MARK frames %0t", $time);
        for (n = 0; n < NF; n = n + 1) begin
            load_a(67 * n);
            @(negedge clka); req_a = 1; @(negedge clka); req_a = 0;
            wait_done_a;
            #20000;
        end
        counters("frames");
        // 2. both ask at once: B's identifier is lower, so B goes first and A follows by itself
        $fdisplay(f, "MARK arbitration %0t", $time);
        load_a(0); id_a = 11'h123; dlc_a = 4'd4; brs_a = 1;
        fill_b(8'h40); id_b = 11'h122; dlc_b = 4'd3; brs_b = 1;
        @(negedge clka); req_a = 1; req_b = 1; @(negedge clka); req_a = 0; @(negedge clkb); @(negedge clkb); req_b = 0;
        wait_done_a; #50000;
        counters("arbitration");
        // 3. the bus is forced dominant for 1100 ns (two fast bits) in the middle of A's data, which is all 1s
        $fdisplay(f, "MARK error %0t", $time);
        for (j = 0; j < 64; j = j + 1) begin @(negedge clka); we_a = 1; wa_a = j; wd_a = 8'hFF; end
        @(negedge clka); we_a = 0; id_a = 11'h155; dlc_a = 4'd8; brs_a = 1;
        @(negedge clka); req_a = 1; @(negedge clka); req_a = 0;
        #44000 inj = 0; #1100 inj = 1;
        wait_done_a; #50000;
        counters("error");
        // 4. A alone on the bus: nobody acknowledges
        $fdisplay(f, "MARK alone %0t", $time);
        rstb = 1;
        @(negedge clka); req_a = 1; @(negedge clka); req_a = 0;
        #4000000;
        counters("alone");
        rstb = 0;
        wait_done_a; #50000;
        counters("rejoined");
        $fdisplay(f, "MARK end %0t", $time);
        $fclose(f);
        $finish;
    end
    initial begin #200000000; $fdisplay(f, "MARK timed_out %0t", $time); $fclose(f); $finish; end
endmodule
