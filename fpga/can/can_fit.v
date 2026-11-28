`default_nettype none
// Only for measuring size and speed: can_fd has more signals than the FPGA has pins, so here its host side hangs
// off one shift register fed by one pin, and its outputs are folded onto one pin. The extra flip-flops (about 60)
// are counted with it, so the size reported is slightly high.
module can_fit (input wire clk, input wire can_rx, input wire sin, output wire can_tx, output reg sout);
    reg [8:0] por = 0;
    wire rst = !por[8];
    always @(posedge clk) if (rst) por <= por + 1'b1;
    reg [39:0] sh;
    always @(posedge clk) sh <= {sh[38:0], sin};
    wire tx_done, rx_valid, passive, busoff, error;
    wire [10:0] rx_id;
    wire [3:0]  rx_dlc;
    wire [7:0]  rx_rdata, rec;
    wire [8:0]  tec;
    can_fd c (.clk(clk), .rst(rst), .can_rx(can_rx), .can_tx(can_tx), .tx_req(sh[0]), .tx_id(sh[11:1]), .tx_dlc(sh[15:12]),
        .tx_brs(sh[16]), .tx_we(sh[17]), .tx_waddr(sh[23:18]), .tx_wdata(sh[31:24]), .tx_done(tx_done), .rx_valid(rx_valid),
        .rx_id(rx_id), .rx_dlc(rx_dlc), .rx_raddr(sh[37:32]), .rx_rdata(rx_rdata), .tec(tec), .rec(rec),
        .passive(passive), .busoff(busoff), .error(error));
    always @(posedge clk) sout <= ^{tx_done, rx_valid, passive, busoff, error, rx_id, rx_dlc, rx_rdata, rec, tec};
endmodule
