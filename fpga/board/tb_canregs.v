// Test bench for can_regs.v: a second CAN FD controller plays the computer ("host") on the same bus, with its own
// clock (0.3 % slow) and 100 ns of delay each way, as in ../can/tb_can.v. It writes registers, reads them back, and
// sends frames that must be ignored. Everything seen is written to regs.log, which check.py compares with the
// values worked out by hand there. Signals change on the falling clock edge.
`timescale 1ns/1ps
module tb;
    reg clk = 0, clkh = 0;
    always #13.888889 clk = ~clk;
    always #13.930556 clkh = ~clkh;
    reg rst = 1;
    wire txd, txh;
    wire bus = txd & txh;
    wire #100 rxd = bus;
    wire #100 rxh = bus;

    wire run_req, clear_fault, heartbeat;
    wire signed [15:0] iq_cmd, id_cmd, kp, ki;
    can_regs #(.ID(11'h100)) dut (.clk(clk), .rst(rst), .can_rx(rxd), .can_tx(txd), .run_req(run_req), .clear_fault(clear_fault),
        .heartbeat(heartbeat), .iq_cmd(iq_cmd), .id_cmd(id_cmd), .kp(kp), .ki(ki),
        .status(16'hBEEF), .id(16'h1111), .iq(-16'sd2), .angle(16'hA5A5));

    reg         req = 0, we = 0;
    reg  [10:0] hid;
    reg  [3:0]  hdlc;
    reg  [5:0]  wa, ra = 0;
    reg  [7:0]  wd;
    wire        done, val, pas, off, err;
    wire [10:0] rid;
    wire [3:0]  rdlc;
    wire [7:0]  rd, rec;
    wire [8:0]  tec;
    can_fd host (.clk(clkh), .rst(rst), .can_rx(rxh), .can_tx(txh), .tx_req(req), .tx_id(hid), .tx_dlc(hdlc), .tx_brs(1'b0),
        .tx_we(we), .tx_waddr(wa), .tx_wdata(wd), .tx_done(done), .rx_valid(val), .rx_id(rid), .rx_dlc(rdlc),
        .rx_raddr(ra), .rx_rdata(rd), .tec(tec), .rec(rec), .passive(pas), .busoff(off), .error(err));

    integer f, beats = 0, clears = 0, errors = 0, replies = 0, i;
    reg [7:0] got [0:2];
    always @(posedge clk) begin
        if (heartbeat) beats = beats + 1;
        if (clear_fault) clears = clears + 1;
    end
    always @(posedge clkh) if (err) errors = errors + 1;
    always @(posedge clkh) if (val) begin
        for (i = 0; i < 3; i = i + 1) begin ra = i; @(negedge clkh); @(negedge clkh); got[i] = rd; end
        replies = replies + 1;
        $fdisplay(f, "REPLY %0h %0d %02x %02x %02x", rid, rdlc, got[0], got[1], got[2]);
    end

    task send(input [10:0] id, input [3:0] dlc, input [7:0] b0, input [7:0] b1, input [7:0] b2);
        begin
            @(negedge clkh); we = 1; wa = 0; wd = b0;
            @(negedge clkh); wa = 1; wd = b1;
            @(negedge clkh); wa = 2; wd = b2;
            @(negedge clkh); we = 0; hid = id; hdlc = dlc; req = 1;
            @(negedge clkh); req = 0;
            @(posedge done);
            #400000;                // 0.4 ms: time for a reply frame, if one is coming
        end
    endtask
    task state(input [255:0] label);
        $fdisplay(f, "STATE %0s run=%0d iq=%0d id=%0d kp=%0d ki=%0d beats=%0d clears=%0d", label, run_req, iq_cmd, id_cmd, kp, ki, beats, clears);
    endtask

    initial begin
        f = $fopen("regs.log", "w");
        #2000 rst = 0;
        #500000;
        send(11'h100, 3, 8'h83, 8'h12, 8'h34);  state("kp");            // write kp = 0x1234
        send(11'h100, 3, 8'h84, 8'h00, 8'h07);  state("ki");            // write ki = 7
        send(11'h100, 3, 8'h81, 8'hFF, 8'h38);  state("iq");            // write iq target = -200
        send(11'h100, 3, 8'h82, 8'h00, 8'h64);  state("id");            // write id target = 100
        send(11'h100, 3, 8'h80, 8'h00, 8'h03);  state("run");           // run, and clear faults once
        send(11'h100, 3, 8'h85, 8'h00, 8'h00);  state("beat");          // heartbeat
        send(11'h100, 3, 8'h85, 8'h00, 8'h00);  state("beat2");
        send(11'h200, 3, 8'h83, 8'hFF, 8'hFF);  state("other_id");      // another identifier: ignored
        send(11'h101, 3, 8'h83, 8'hEE, 8'hEE);  state("reply_id");      // the reply's own identifier: ignored
        send(11'h100, 2, 8'h83, 8'hDD, 8'hDD);  state("short");         // two bytes, not three: ignored
        send(11'h100, 4, 8'h83, 8'hCC, 8'hCC);  state("long");          // four bytes: ignored
        send(11'h100, 3, 8'h03, 8'h00, 8'h00);                          // read kp
        send(11'h100, 3, 8'h01, 8'h00, 8'h00);                          // read iq target
        send(11'h100, 3, 8'h08, 8'h00, 8'h00);                          // read status
        send(11'h100, 3, 8'h09, 8'h00, 8'h00);                          // read id
        send(11'h100, 3, 8'h0A, 8'h00, 8'h00);                          // read iq
        send(11'h100, 3, 8'h0B, 8'h00, 8'h00);                          // read angle
        send(11'h100, 3, 8'h80, 8'h00, 8'h00);  state("stop");          // stop
        $fdisplay(f, "END replies=%0d errors=%0d", replies, errors);
        $fclose(f);
        $finish;
    end
    initial begin #200000000; $display("TIMEOUT"); $finish; end
endmodule
