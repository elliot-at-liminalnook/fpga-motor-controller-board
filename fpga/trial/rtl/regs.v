`default_nettype none
// Commands over the serial port. PLACEHOLDER PROTOCOL, with no error check yet (a real one needs a checksum).
// Every message to the FPGA is four bytes:   0xA5, address (top bit set = write), high byte, low byte.
// A read is answered with two bytes, high first.
//   0 control: bit 0 run, bit 1 clear faults (acts once)     8  status: state, run, faults (over-current, link, driver, sensors)
//   1 iq target    2 id target    3 kp    4 ki               9  id   10 iq   11 angle
//   5 heartbeat (write anything)
module regs #(parameter BIT = 36) (
    input  wire               clk, rst, rx,
    output wire               tx,
    output reg                run_req, clear_fault, heartbeat,
    output reg  signed [15:0] iq_cmd, id_cmd, kp, ki,
    input  wire        [15:0] status,
    input  wire signed [15:0] id, iq,
    input  wire        [15:0] angle
);
    wire [7:0] rxd;
    wire       rxv, txbusy;
    reg  [7:0] txd, addr, hi, lo2;
    reg        txsend;
    reg  [1:0] n, reply;
    uart_rx #(.BIT(BIT)) urx (.clk(clk), .rst(rst), .rx(rx), .data(rxd), .valid(rxv));
    uart_tx #(.BIT(BIT)) utx (.clk(clk), .rst(rst), .send(txsend), .data(txd), .tx(tx), .busy(txbusy));
    wire [15:0] value = {hi, rxd};
    reg  [15:0] rd;
    always @* case (addr[3:0])
        4'd1: rd = iq_cmd;  4'd2: rd = id_cmd; 4'd3: rd = kp; 4'd4: rd = ki;
        4'd8: rd = status;  4'd9: rd = id;     4'd10: rd = iq; 4'd11: rd = angle;
        default: rd = 16'd0;
    endcase
    always @(posedge clk) begin
        clear_fault <= 1'b0; heartbeat <= 1'b0; txsend <= 1'b0;
        if (rst) begin
            n <= 0; reply <= 0; run_req <= 1'b0; iq_cmd <= 0; id_cmd <= 0; kp <= 0; ki <= 0; addr <= 0; hi <= 0;
        end else begin
            if (rxv) case (n)
                2'd0: if (rxd == 8'hA5) n <= 2'd1;
                2'd1: begin addr <= rxd; n <= 2'd2; end
                2'd2: begin hi <= rxd; n <= 2'd3; end
                default: begin
                    n <= 2'd0;
                    if (addr[7]) case (addr[3:0])
                        4'd0: begin run_req <= value[0]; clear_fault <= value[1]; end
                        4'd1: iq_cmd <= value;
                        4'd2: id_cmd <= value;
                        4'd3: kp <= value;
                        4'd4: ki <= value;
                        4'd5: heartbeat <= 1'b1;
                        default: ;
                    endcase else begin txd <= rd[15:8]; lo2 <= rd[7:0]; txsend <= 1'b1; reply <= 2'd1; end
                end
            endcase
            if (reply == 2'd1 && !txbusy && !txsend) begin txd <= lo2; txsend <= 1'b1; reply <= 2'd0; end
        end
    end
endmodule
