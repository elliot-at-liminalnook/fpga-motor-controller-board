`default_nettype none
// Commands over CAN FD for the TWO-CHANNEL board: ../../board/can_regs.v with six more registers (2026-12-09).
//   6 settings: bit 0 current filter slow, bit 1 phase filter in, bits 3:2 mode (0 torque, 1 speed, 2 position)
//   7 target (speed or position)    12 gain 1    13 gain 2      14 speed (read)    15 position, low 16 bits (read)
// In modes 1 and 2 register 1, the current target, is the current LIMIT. The rest of this text is the original's.
// Commands over CAN FD, for the channel board. It offers the same registers as ../trial/rtl/regs.v (the serial-port
// version), so the rest of the design does not know which of the two it has.
//
// PLACEHOLDER PROTOCOL. One frame to the channel, identifier ID, three data bytes:
//     address (top bit set = write), high byte, low byte.
// A read is answered with one frame, identifier ID + 1, three bytes: the address, high byte, low byte.
// Frames with any other identifier or length are ignored. The registers:
//   0 control: bit 0 run, bit 1 clear faults (acts once)     8  status: state, run, faults
//   1 iq target    2 id target    3 kp    4 ki               9  id   10 iq   11 angle
//   5 heartbeat (write anything)
// NOT YET: a second copy of each command, a sequence number, or any check beyond CAN's own checksum; the node's
// identifier set from outside (it is a parameter, so two channels built alike would answer together).
module can_regs2 #(parameter [10:0] ID = 11'h100) (
    input  wire               clk, rst, can_rx,
    output wire               can_tx,
    output reg                run_req, clear_fault, heartbeat,
    output reg  signed [15:0] iq_cmd, id_cmd, kp, ki, target, g1, g2,
    output reg         [15:0] aux,
    input  wire signed [15:0] speed, position,
    input  wire        [15:0] status,
    input  wire signed [15:0] id, iq,
    input  wire        [15:0] angle
);
    wire        rx_valid, tx_done, passive, busoff, error;
    wire [10:0] rx_id;
    wire [3:0]  rx_dlc;
    wire [7:0]  rx_rdata, rec;
    wire [8:0]  tec;
    reg         tx_req, tx_we;
    reg  [5:0]  tx_waddr, rx_raddr;
    reg  [7:0]  tx_wdata;
    can_fd can (.clk(clk), .rst(rst), .can_rx(can_rx), .can_tx(can_tx), .tx_req(tx_req), .tx_id(ID + 11'd1), .tx_dlc(4'd3),
        .tx_brs(1'b0), .tx_we(tx_we), .tx_waddr(tx_waddr), .tx_wdata(tx_wdata), .tx_done(tx_done), .rx_valid(rx_valid),
        .rx_id(rx_id), .rx_dlc(rx_dlc), .rx_raddr(rx_raddr), .rx_rdata(rx_rdata), .tec(tec), .rec(rec),
        .passive(passive), .busoff(busoff), .error(error));

    reg [3:0]  step;                // 0 = waiting for a frame
    reg [7:0]  addr, hi;
    reg [15:0] rd, held;
    wire [15:0] value = {hi, rx_rdata};
    always @* case (addr[3:0])
        4'd1: rd = iq_cmd;  4'd2: rd = id_cmd; 4'd3: rd = kp; 4'd4: rd = ki;
        4'd8: rd = status;  4'd9: rd = id;     4'd10: rd = iq; 4'd11: rd = angle;
        4'd6: rd = aux;     4'd7: rd = target; 4'd12: rd = g1; 4'd13: rd = g2; 4'd14: rd = speed; 4'd15: rd = position;
        default: rd = 16'd0;
    endcase
    always @(posedge clk) begin
        clear_fault <= 1'b0; heartbeat <= 1'b0; tx_req <= 1'b0; tx_we <= 1'b0;
        if (rst) begin
            step <= 0; run_req <= 1'b0; iq_cmd <= 0; id_cmd <= 0; kp <= 0; ki <= 0; target <= 0; g1 <= 0; g2 <= 0; aux <= 0; addr <= 0; hi <= 0; rx_raddr <= 0;
        end else case (step)
            // The controller's store answers one clock after the address is given: each byte gets two clocks.
            4'd0: if (rx_valid && rx_id == ID && rx_dlc == 4'd3) begin rx_raddr <= 6'd0; step <= 4'd1; end
            4'd1: step <= 4'd2;
            4'd2: begin addr <= rx_rdata; rx_raddr <= 6'd1; step <= 4'd3; end
            4'd3: step <= 4'd4;
            4'd4: begin hi <= rx_rdata; rx_raddr <= 6'd2; step <= 4'd5; end
            4'd5: step <= 4'd6;
            4'd6: if (addr[7]) begin
                    step <= 4'd0;
                    case (addr[3:0])
                        4'd0: begin run_req <= value[0]; clear_fault <= value[1]; end
                        4'd1: iq_cmd <= value;
                        4'd2: id_cmd <= value;
                        4'd3: kp <= value;
                        4'd4: ki <= value;
                        4'd5: heartbeat <= 1'b1;
                        4'd6: aux <= value;
                        4'd7: target <= value;
                        4'd12: g1 <= value;
                        4'd13: g2 <= value;
                        default: ;
                    endcase
                  end else begin
                    held <= rd; tx_we <= 1'b1; tx_waddr <= 6'd0; tx_wdata <= addr; step <= 4'd7;
                  end
            4'd7: begin tx_we <= 1'b1; tx_waddr <= 6'd1; tx_wdata <= held[15:8]; step <= 4'd8; end
            4'd8: begin tx_we <= 1'b1; tx_waddr <= 6'd2; tx_wdata <= held[7:0];  step <= 4'd9; end
            4'd9: begin tx_req <= 1'b1; step <= 4'd0; end
            default: step <= 4'd0;
        endcase
    end
endmodule
