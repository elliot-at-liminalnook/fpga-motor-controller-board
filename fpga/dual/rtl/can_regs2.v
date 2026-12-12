`default_nettype none
// Commands over CAN FD for the TWO-CHANNEL board: ../../board/can_regs.v with six more registers (2026-12-09).
//   6 settings: bits 5:4 link policy, bit 0 current filter slow, bit 1 phase filter in, bits 3:2 mode (0 torque, 1 speed, 2 position)
//   7 target (speed or position)    12 gain 1    13 gain 2      14 speed (read)    15 position, low 16 bits (read)
//   16 write 1: find out the motor (identify.v)    17 the test current for that
//   18 pole pairs   19 sensor offset   20 sensor direction      (set by 16, or written by the host)
//   21..27 read: what 16 measured (voltage and current difference, L / R, counts moved, voltage and speed
//          difference, flags)                                   28 read: the bus voltage's converter code
//      27, the flags (identify.v): 0 done, 1 no current, 2 did not turn, 3 never reached speed, 4 abandoned or
//          refused, 7:5 made slower, 8 did not settle (2026-12-10, audit finding 13)
//   29 back-EMF constant for the loop's feed-forward (set by 16, or written by the host; 0 = none)
//   30 battery current limit, drawing    31 battery current limit, charging (both as currents; 0 = none)
//   6, bits 15:8: the most current field weakening may spend, in amps (0 = none)
//   32 the most current in the windings, torque and field weakening together (2026-12-10). 60 A after reset:
//      at 76 A, with the motor turning fast, the ripple on top reached the board's 80 A trip (lesson 15, part 6).
//      The address is now six bits (it was five, and 32 would have been read as 0).
// In modes 1 and 2 register 1, the current target, is the current LIMIT. The rest of this text is the original's.
// Commands over CAN FD, for the channel board. It offers the same registers as ../trial/rtl/regs.v (the serial-port
// version), so the rest of the design does not know which of the two it has.
//
// PLACEHOLDER PROTOCOL. One frame to the channel, identifier ID, three data bytes:
//     address (top bit set = write), high byte, low byte.
// A read is answered with one frame, identifier ID + 1, three bytes: the address, high byte, low byte.
//   ONE READ MAY WAIT (2026-12-10). The reply store holds one reply. A read that arrives while a reply is still
//   waiting or on the wire ("busy", until can_fd says it was acknowledged) is remembered (q, q_addr) and answered
//   after it; its value is taken when its reply is built, not when it arrived. A THIRD read in that time replaces the
//   remembered one, so only the first and the last are answered. Until then a second read overwrote the waiting
//   reply and the first was never answered (tests/test_can_regs2.py, "two reads of one channel sent back to back").
//   "busy" stays set if a reply is never acknowledged (no other node on the bus); can_fd keeps trying to send it
//   anyway, so no read is answered then, as before.
// Frames with any other identifier or length are ignored. The registers:
//   0 control: bit 0 run, bit 1 clear faults (acts once)     8  status: state, run, faults
//      (status bit 10, 2026-12-10: a multiplier block failed its self-check, the channel will not run: mul_dsp.v)
//   1 iq target    2 id target    3 kp    4 ki               9  id   10 iq   11 angle
//   5 heartbeat (write anything)
// NOT YET: a second copy of each command, a sequence number, or any check beyond CAN's own checksum; the node's
// identifier set from outside (it is a parameter, so two channels built alike would answer together).
module can_regs2 #(parameter [10:0] ID = 11'h100, parameter SHARED=0) (
    input  wire               clk, rst, can_rx,
    output wire               can_tx,
    // Standalone benches may use a private CAN controller. The board routes
    // one controller to two independent register and reply queues.
    input wire frame, sent,
    input wire [10:0] identifier,
    input wire [3:0] length,
    input wire [7:0] received,
    output wire [1:0] index,
    output wire reply,
    output wire [23:0] answer,
    output reg                run_req, clear_fault, heartbeat,
    output reg  signed [15:0] iq_cmd, id_cmd, kp, ki, target, g1, g2,
    output reg         [15:0] aux,
    output reg         [5:0]  pairs,
    output reg         [12:0] offset,
    output reg                dir, ident_start,
    output reg  signed [15:0] i_test,
    input  wire               ident_load, ident_load_m, ident_load_f,
    input  wire signed [15:0] ident_kff,
    output reg  signed [15:0] kff,
    output reg  signed [15:0] batt_max, regen_max, i_max,
    output reg         [15:0] speed_max,
    input  wire        [15:0] speed_guard_word,
    input  wire        [15:0] pack_word, draw_limit, measured_bus, return_limit,
    input  wire        [5:0]  ident_pairs,
    input  wire        [12:0] ident_offset,
    input  wire               ident_dir,
    input  wire signed [15:0] ident_kp, ident_ki, ident_dv, ident_di, ident_dvq, ident_ds,
    input  wire        [15:0] ident_tau,
    input  wire signed [31:0] ident_moved,
    input  wire        [8:0]  ident_flags,
    input  wire        [11:0] vbus, temp_board, temp_motor,
    input  wire        [15:0] proof_word, budget, effective_limit,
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
    reg [7:0] response_addr;
    assign index = rx_raddr[1:0];
    assign reply = tx_req;
    generate if (SHARED) begin: shared
        assign can_tx = 1;
        assign rx_valid = frame;
        assign rx_id = identifier;
        assign rx_dlc = length;
        assign rx_rdata = received;
        assign tx_done = sent;
    end else begin: private_phy
    can_fd can (.clk(clk), .rst(rst), .can_rx(can_rx), .can_tx(can_tx), .tx_req(tx_req), .tx_id(ID + 11'd1), .tx_dlc(4'd3),
        .tx_brs(1'b0), .tx_we(tx_we), .tx_waddr(tx_waddr), .tx_wdata(tx_wdata), .tx_done(tx_done), .rx_valid(rx_valid),
        .rx_id(rx_id), .rx_dlc(rx_dlc), .rx_raddr(rx_raddr), .rx_rdata(rx_rdata), .tec(tec), .rec(rec),
        .passive(passive), .busoff(busoff), .error(error));

    end endgenerate
    reg [3:0]  step;                // 0 = waiting for a frame
    reg [7:0]  addr, hi;
    reg [15:0] rd, held;
    reg        busy, q;             // busy: a reply is waiting or on the wire. q: one more read waits for it to go
    reg [7:0]  q_addr;
    assign answer = {response_addr,held};
    wire [15:0] value = {hi, rx_rdata};
    always @* case (addr[5:0])
        5'd1: rd = iq_cmd;  5'd2: rd = id_cmd; 5'd3: rd = kp; 5'd4: rd = ki;
        5'd8: rd = status;  5'd9: rd = id;     5'd10: rd = iq; 5'd11: rd = angle;
        5'd6: rd = aux;     5'd7: rd = target; 5'd12: rd = g1; 5'd13: rd = g2; 5'd14: rd = speed; 5'd15: rd = position;
        5'd17: rd = i_test; 5'd18: rd = {10'd0, pairs}; 5'd19: rd = {3'd0, offset}; 5'd20: rd = {15'd0, dir};
        5'd21: rd = ident_dv; 5'd22: rd = ident_di; 5'd23: rd = ident_tau; 5'd24: rd = ident_moved[15:0];
        5'd25: rd = ident_dvq; 5'd26: rd = ident_ds; 5'd27: rd = {7'd0, ident_flags}; 5'd28: rd = {4'd0, vbus}; 5'd29: rd = kff; 5'd30: rd = batt_max; 5'd31: rd = regen_max; 6'd32: rd = i_max;
        6'd33: rd = proof_word; 6'd34: rd = {4'd0,temp_board}; 6'd35: rd = {4'd0,temp_motor};
        6'd36: rd = budget; 6'd37: rd = effective_limit;
        6'd38: rd = speed_max; 6'd39: rd = speed_guard_word;
        6'd40: rd = pack_word; 6'd41: rd = draw_limit;
        6'd42: rd = measured_bus; 6'd43: rd = return_limit;
        default: rd = 16'd0;
    endcase
    always @(posedge clk) begin
        clear_fault <= 1'b0; heartbeat <= 1'b0; tx_req <= 1'b0; tx_we <= 1'b0; ident_start <= 1'b0;
        if (tx_done) busy <= 1'b0;
        if (ident_load && !rst) begin kp <= ident_kp; ki <= ident_ki; end
        if (ident_load_f && !rst) kff <= ident_kff;
        if (ident_load_m && !rst) begin pairs <= ident_pairs; offset <= ident_offset; dir <= ident_dir; end
        if (rst) begin
            step <= 0; run_req <= 1'b0; iq_cmd <= 0; id_cmd <= 0; kp <= 0; ki <= 0; target <= 0; g1 <= 0; g2 <= 0; aux <= 0; pairs <= 6'd7; offset <= 0; dir <= 1'b0; i_test <= 0; kff <= 0; batt_max <= 0; regen_max <= 0; i_max <= 16'sd11916; speed_max <= 0; addr <= 0; hi <= 0; rx_raddr <= 0; busy <= 1'b0; q <= 1'b0;
        end else case (step)
            // The controller's store answers one clock after the address is given: each byte gets two clocks.
            4'd0: if (rx_valid && rx_id == ID && rx_dlc == 4'd3) begin rx_raddr <= 6'd0; step <= 4'd1; end
                  else if (q && !busy) begin addr <= q_addr; q <= 1'b0; step <= 4'd10; end     // the read that waited
            4'd1: step <= 4'd2;
            4'd2: begin addr <= rx_rdata; rx_raddr <= 6'd1; step <= 4'd3; end
            4'd3: step <= 4'd4;
            4'd4: begin hi <= rx_rdata; rx_raddr <= 6'd2; step <= 4'd5; end
            4'd5: step <= 4'd6;
            4'd6: if (addr[7]) begin
                    step <= 4'd0;
                    // During autonomous operation allow only STOP. This
                    // includes holding a joint with a silent host. Never
                    // update its setpoint, gains or limits on reconnect.
                    if (status[4] && status[2]) begin
                        if (addr[5:0]==0 && !value[0]) run_req <= 0;
                    end else case (addr[5:0])
                        5'd0: begin run_req <= value[0]; clear_fault <= value[1]; end
                        5'd1: iq_cmd <= value;
                        5'd2: id_cmd <= value;
                        5'd3: kp <= value;
                        5'd4: ki <= value;
                        5'd5: heartbeat <= 1'b1;
                        5'd6: aux <= value;
                        5'd7: target <= value;
                        5'd12: g1 <= value;
                        5'd13: g2 <= value;
                        5'd16: ident_start <= value[0];
                        5'd17: i_test <= value;
                        5'd18: pairs <= value[5:0];
                        5'd19: offset <= value[12:0];
                        5'd20: dir <= value[0];
                        5'd29: kff <= value;
                        5'd30: batt_max <= value;
                        5'd31: regen_max <= value;
                        6'd32: i_max <= value;
                        6'd38: if (!status[2] && !run_req) speed_max <= value;
                        default: ;
                    endcase
                  end else if (busy) begin
                    q <= 1'b1; q_addr <= addr; step <= 4'd0;                 // the store is in use: wait
                  end else begin
                    response_addr <= addr; held <= rd; tx_we <= 1'b1; tx_waddr <= 6'd0; tx_wdata <= addr; step <= 4'd7;
                  end
            4'd7: begin tx_we <= 1'b1; tx_waddr <= 6'd1; tx_wdata <= held[15:8]; step <= 4'd8; end
            4'd8: begin tx_we <= 1'b1; tx_waddr <= 6'd2; tx_wdata <= held[7:0];  step <= 4'd9; end
            4'd9: begin tx_req <= 1'b1; busy <= 1'b1; step <= 4'd0; end
            4'd10: begin response_addr <= addr; held <= rd; tx_we <= 1'b1; tx_waddr <= 6'd0; tx_wdata <= addr; step <= 4'd7; end
            default: step <= 4'd0;
        endcase
    end
endmodule

// One physical CAN pair. Only a real peer can acknowledge our reply.
// A node holds its three bytes from request to completion. A delayed
// reply remains local even while the other ID owns the transmit store.
module can_pair #(parameter [10:0] BASE=11'h100) (
    input wire clk, rst, can_rx,
    output wire can_tx,
    input wire [3:0] indexes,
    input wire [1:0] requests,
    input wire [47:0] answers,
    output wire frame,
    output wire [10:0] identifier,
    output wire [3:0] length,
    output wire [7:0] received,
    output wire [1:0] sent,
    output wire error
);
    reg [1:0] pending;
    reg owner;
    reg [2:0] phase;
    localparam IDLE=0, HEADER=1, HIGH=2, LOW=3, SEND=4, IN_FLIGHT=5;
    wire done;
    wire [23:0] data = owner ? answers[47:24] : answers[23:0];
    wire [7:0] payload = phase==HEADER ? data[23:16] : phase==HIGH ? data[15:8] : data[7:0];
    wire [1:0] index = identifier==BASE ? indexes[1:0] : indexes[3:2];
    wire [10:0] id = owner ? BASE+11'd17 : BASE+11'd1;
    assign sent = {done && owner, done && !owner};
    always @(posedge clk) begin
        if (rst) begin
            phase <= IDLE; pending <= 0; owner <= 0;
        end else begin
            pending <= pending | requests;
            case (phase)
                IDLE: if (|pending) begin
                    // If both are waiting, prefer the lower ID.
                    owner <= !pending[0];
                    pending[!pending[0]] <= 0;
                    phase <= HEADER;
                end
                IN_FLIGHT: if (done) phase <= IDLE;
                default: phase <= phase+1'b1;
            endcase
        end
    end
    can_fd bus (.clk(clk), .rst(rst), .can_rx(can_rx), .can_tx(can_tx),
        .tx_req(phase==SEND), .tx_id(id), .tx_dlc(4'd3), .tx_brs(1'b0),
        .tx_we(phase==HEADER || phase==HIGH || phase==LOW),
        .tx_waddr({4'd0,phase[1:0]-2'd1}), .tx_wdata(payload), .tx_done(done),
        .rx_valid(frame), .rx_id(identifier), .rx_dlc(length),
        .rx_raddr({4'd0,index}), .rx_rdata(received), .tec(), .rec(),
        .passive(), .busoff(), .error(error));
endmodule
