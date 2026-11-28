// Test bench: plays recorded bus levels (from reference_check.py: runs.txt) into one can_fd controller and logs
// every frame it accepts and whether it acknowledged. The recordings are at 500 kbit/s with the data at 2 Mbit/s,
// sampled at 80 %, so the controller is set to that: 72 clocks a bit sampled at 58, and 18 sampled at 14.
`timescale 1ns/1ps
module tb;
    reg clk = 0, rst = 1, rx = 1;
    always #13.888889 clk = ~clk;
    wire tx, done, val, pas, off, err;
    wire [10:0] rid;
    wire [3:0]  rdlc;
    wire [7:0]  rd, rec;
    wire [8:0]  tec;
    reg  [5:0]  ra = 0;
    can_fd #(.NBT(72), .NSP(58), .SJW(8), .DBT(18), .DSP(14), .DSJW(3)) c (.clk(clk), .rst(rst), .can_rx(rx & tx),
        .can_tx(tx), .tx_req(1'b0), .tx_id(11'd0), .tx_dlc(4'd0), .tx_brs(1'b0), .tx_we(1'b0), .tx_waddr(6'd0),
        .tx_wdata(8'd0), .tx_done(done), .rx_valid(val), .rx_id(rid), .rx_dlc(rdlc), .rx_raddr(ra), .rx_rdata(rd),
        .tec(tec), .rec(rec), .passive(pas), .busoff(off), .error(err));
    function [6:0] dlc2len(input [3:0] d);
        case (d) 9: dlc2len = 12; 10: dlc2len = 16; 11: dlc2len = 20; 12: dlc2len = 24; 13: dlc2len = 32;
                 14: dlc2len = 48; 15: dlc2len = 64; default: dlc2len = d; endcase
    endfunction
    integer f, g, i, n, k, level, dur, frames, acks = 0, errors = 0, status;
    reg [7:0] got [0:63];
    always @(posedge clk) if (err) begin errors = errors + 1; $fdisplay(g, "ERR %0d st=%0d n=%0d byte=%0d bit=%0d k=%0d q=%0d fast=%0d crc_err=%0d", n, c.st, c.n, c.byte_i, c.bit_i, c.k, c.q, c.fast, c.crc_err); end
    always @(negedge tx) acks = acks + 1;                  // the controller pulls the bus low only to acknowledge
    integer j;
    always @(posedge clk) if (val) begin
        for (j = 0; j < dlc2len(rdlc); j = j + 1) begin ra = j; @(negedge clk); @(negedge clk); got[j] = rd; end
        $fwrite(g, "RX %0h %0d", rid, rdlc);
        for (j = 0; j < dlc2len(rdlc); j = j + 1) $fwrite(g, " %02h", got[j]);
        $fwrite(g, "\n");
    end
    initial begin #400000000; $fdisplay(g, "END -1 -1 -1"); $fclose(g); $finish; end      // never hang
    initial begin
        f = $fopen("runs.txt", "r"); g = $fopen("ref.log", "w");
        #1000 rst = 0;
        #100000;
        status = $fscanf(f, "%d", frames);
        for (n = 0; n < frames; n = n + 1) begin
            status = $fscanf(f, "%d", k);
            $fdisplay(g, "FRAME %0d", n);
            for (i = 0; i < k; i = i + 1) begin status = $fscanf(f, "%d %d", level, dur); rx = level; #(dur); end
        end
        #100000;
        $fdisplay(g, "END %0d %0d %0d", acks, errors, rec);
        $fclose(g);
        $finish;
    end
endmodule
