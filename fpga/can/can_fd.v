`default_nettype none
// A CAN FD controller: sends and receives CAN FD frames with 11-bit identifiers and up to 64 data bytes.
// TRIAL, written to see whether CAN FD fits the FPGA beside the motor logic (board/channel/fpga-plan.md).
//
// Terms. The bus has two levels: "dominant" (0) and "recessive" (1). If any node sends dominant the bus is
// dominant, which is how two nodes starting together are told apart (the lower identifier wins: "arbitration")
// and how a receiver acknowledges a frame (it pulls one bit, the ACK slot, dominant).
// "Stuffing": after five equal bits in a row the sender adds one opposite bit, so the receivers always have edges
// to keep in step with. A CAN FD frame can switch to a faster bit rate for its data and its checksum (the CRC).
//
// One frame, in the order sent ([s] = stuffing applies):
//   start bit [s], 11 identifier bits [s], RRS = 0 [s], IDE = 0 [s], FDF = 1 [s], reserved = 0 [s], BRS [s]
//   (1 = switch to the fast rate), ESI [s] (1 = the sender is in "error passive"), 4 length-code bits [s],
//   the data [s], then the CRC field: a fixed stuff bit before every 4 bits, a 3-bit count of the stuff bits
//   (Gray coded) with a parity bit, and 17 CRC bits (up to 16 data bytes) or 21; then CRC delimiter = 1 (back to
//   the slow rate), ACK slot, ACK delimiter = 1, seven 1s (end of frame), three 1s (gap).
//
// Sources. The field order, the length table and which CRC goes with which length: Wikipedia "CAN FD", read
// 2026-11-28. The rest (the two CRC polynomials and their starting values, what the CRC covers, the stuff count's
// coding and parity, the fixed stuff bits, the instants of the rate switch) was first written from the author's
// memory and then CHECKED AGAINST 270 FRAMES RECORDED FROM A COMMERCIAL CAN INTERFACE (reference_check.py): they
// match. The standard itself (ISO 11898-1:2015, not free) was not read. See README.md.
//
// LEFT OUT of this trial (each is logic still to add): frames with 29-bit identifiers and classic CAN frames (a
// node here waits for the bus to go quiet when it sees one); transmitter delay compensation (needed above about
// 2 Mbit/s); full overload handling; several special cases of the error counters; filters.
//
// Bit timing: one bit is NBT clocks at the slow rate, sampled after NSP of them; DBT and DSP at the fast rate.
module can_fd #(
    parameter NBT = 36, parameter NSP = 29, parameter SJW = 4,      // 36 MHz: 1 Mbit/s, sampled at 81 %
    parameter DBT = 18, parameter DSP = 13, parameter DSJW = 3      // 2 Mbit/s, sampled at 72 %
) (
    input  wire        clk, rst,
    input  wire        can_rx,
    output reg         can_tx,
    // sending: write the data bytes, then pulse tx_req with the identifier, length code and BRS
    input  wire        tx_req,
    input  wire [10:0] tx_id,
    input  wire [3:0]  tx_dlc,
    input  wire        tx_brs,
    input  wire        tx_we,
    input  wire [5:0]  tx_waddr,
    input  wire [7:0]  tx_wdata,
    output reg         tx_done,             // one clock: the frame went out and was acknowledged
    // receiving
    output reg         rx_valid,            // one clock: a good frame is in; read its bytes with rx_raddr
    output reg  [10:0] rx_id,
    output reg  [3:0]  rx_dlc,
    input  wire [5:0]  rx_raddr,
    output reg  [7:0]  rx_rdata,
    // state
    output reg  [8:0]  tec,                 // transmit error counter
    output reg  [7:0]  rec,                 // receive error counter
    output reg         passive, busoff,     // "error passive": too many errors, may no longer force error frames; bus-off: silent
    output reg         error                // one clock: an error was found (an error frame follows)
);
    localparam IDLE = 4'd0, SOF = 4'd1, HDR = 4'd2, DATA = 4'd3, CRCF = 4'd4, CDEL = 4'd5, ACK = 4'd6, ADEL = 4'd7,
               EOF = 4'd8, IFS = 4'd9, EFLAG = 4'd10, EWAIT = 4'd11, EDELIM = 4'd12, SKIP = 4'd13;
    localparam [16:0] POLY17 = 17'h1685B;   // x^17 + x^16 + x^14 + x^13 + x^11 + x^6 + x^4 + x^3 + x + 1, top term implied
    localparam [20:0] POLY21 = 21'h102899;  // x^21 + x^20 + x^13 + x^11 + x^7 + x^4 + x^3 + 1
    localparam SYNC = 2;                    // clocks an edge takes to come through the two input flip-flops


    function [6:0] dlc2len(input [3:0] d);
        case (d)
            4'd9: dlc2len = 7'd12;  4'd10: dlc2len = 7'd16; 4'd11: dlc2len = 7'd20; 4'd12: dlc2len = 7'd24;
            4'd13: dlc2len = 7'd32; 4'd14: dlc2len = 7'd48; 4'd15: dlc2len = 7'd64;
            default: dlc2len = {3'b0, d};
        endcase
    endfunction

    // ---- the two byte stores
    reg [7:0] txmem [0:63];
    reg [7:0] rxmem [0:63];
    reg [7:0] tx_rd;
    reg       rx_we;
    reg [5:0] rx_waddr;
    reg [7:0] rx_wdata;
    reg [6:0] byte_i;
    always @(posedge clk) begin
        if (tx_we) txmem[tx_waddr] <= tx_wdata;
        tx_rd <= txmem[byte_i[5:0]];
        if (rx_we) rxmem[rx_waddr] <= rx_wdata;
        rx_rdata <= rxmem[rx_raddr];
    end

    // ---- bit timing
    reg [1:0] rs;                           // can_rx through two flip-flops
    reg       rs_was, fast, bit_was;        // bit_was: the last sampled bit
    reg [7:0] tq;                           // clocks into the current bit (a bit may be up to 255 clocks)
    // The numbers the bit clock is compared with are kept in flip-flops and tested for "equal", which is quicker
    // than "greater than". They follow "fast" one clock late; the code below never needs them sooner.
    reg [7:0] bt_last, sp_last, sjw, late_lim, early_lim;
    reg       after_smp, bd_r;              // after_smp: this bit has been sampled. bd_r: a new bit began last clock
    wire smp  = (tq == sp_last);            // take the bit now
    wire bd   = (tq == bt_last);            // the last clock of this bit
    reg  smp_r, b;                          // ... and work on it one clock later (b is the bit taken), to keep paths short
    wire edge_ = rs_was && !rs[1];          // the bus just went recessive -> dominant

    // ---- the frame
    reg [3:0]  st;
    reg [5:0]  n;
    reg [2:0]  bit_i, same, stuff_cnt, q;
    reg [4:0]  k;
    reg [6:0]  len;
    reg        last, stuff_now, use21, crc_err, ack_ext, txing, pending, p_brs;
    reg [10:0] p_id;
    reg [3:0]  p_dlc;
    reg [20:0] rh, crcsh, crc21;
    reg [16:0] crc17;
    reg [7:0]  rbyte;

    wire [20:0] hdr_tx = {p_id, 1'b0, 1'b0, 1'b1, 1'b0, p_brs, passive, p_dlc};
    wire [2:0]  gray = stuff_cnt ^ (stuff_cnt >> 1);
    wire [3:0]  sc = {gray, ^gray};                              // stuff count and its parity bit
    wire [16:0] next17 = {crc17[15:0], 1'b0} ^ ((crc17[16] ^ b) ? POLY17 : 17'd0);
    wire [20:0] next21 = {crc21[19:0], 1'b0} ^ ((crc21[20] ^ b) ? POLY21 : 21'd0);
    wire [2:0]  new_same = (b == last) ? same + 1'b1 : 3'd1;
    wire [3:0]  dlc_now = {rh[2:0], b};
    wire [6:0]  len_now = dlc2len(dlc_now);
    wire        mine_differs = txing && (can_tx != b);

    // the bit this node wants on the bus next, if it is the sender
    reg wb, wb_r;                           // wb_r: the same a clock later; the frame only moves once per bit, so it is in time
    always @* begin
        if (stuff_now) wb = ~last;
        else case (st)
            HDR:     wb = hdr_tx[5'd20 - n[4:0]];
            DATA:    wb = tx_rd[3'd7 - bit_i];
            CRCF:    wb = (q == 0) ? ~last : (k < 4) ? sc[2'd3 - k[1:0]] : crcsh[20];
            default: wb = 1'b1;
        endcase
    end

    reg e, e_ack;                           // an error found in this clock; e_ack: it is a missing acknowledge
    reg start;                              // begin a frame in this clock (as sender or receiver)
    reg sof;                                // a start bit was sampled in this clock
    reg pflag;                              // the flag being sent is a passive one (six recessive bits)
    reg [3:0] susp;                         // bit times an error-passive sender must still wait before sending again
    reg       sent;                         // this node was the sender of the frame (or the broken frame) just ended
    reg [3:0] quiet;                        // bus-off: recessive bits in a row so far
    reg [6:0] quiet11;                      // bus-off: runs of 11 recessive bits so far
    reg ecount;                             // the flag being sent is an error flag (an overload flag counts nothing at its first bit)
    reg e_r, e_tx, e_ack_r;                 // the error, kept for one clock: acted on in the next, to keep paths short
    always @(posedge clk) begin
        rs <= {rs[0], can_rx};
        rs_was <= rs[1];
        tx_done <= 1'b0; rx_valid <= 1'b0; error <= 1'b0; rx_we <= 1'b0;
        e = 1'b0; e_ack = 1'b0; start = 1'b0; sof = 1'b0;
        if (tx_req) begin pending <= 1'b1; p_id <= tx_id; p_dlc <= tx_dlc; p_brs <= tx_brs; end

        smp_r <= smp; wb_r <= wb; e_r <= 1'b0;
        passive <= (tec >= 9'd128) || (rec >= 8'd128); busoff <= tec[8];
        if (smp) begin b <= rs[1]; bit_was <= rs[1]; end

        // ---- the bit clock: count, and stay in step with the bus's edges
        if (smp_r && st == HDR && n == 6'd15 && !stuff_now && b) tq <= DSP + 1; // BRS is 1: the rest of this bit is fast
        else if (smp_r && st == CDEL && fast) tq <= NSP + 1;                    // CRC delimiter: slow again
        else if (bd) tq <= 0;
        else tq <= tq + 1'b1;
        bt_last <= fast ? DBT - 1 : NBT - 1; sp_last <= fast ? DSP - 1 : NSP - 1; sjw <= fast ? DSJW : SJW;
        late_lim <= SYNC + (fast ? DSJW : SJW); early_lim <= (fast ? DBT - 1 - DSJW : NBT - 1 - SJW);
        bd_r <= bd;
        if (smp) after_smp <= 1'b1; else if (bd) after_smp <= 1'b0;
        if (edge_ && st != IDLE && bit_was) begin
            if (!after_smp && !smp) begin
                // the edge came late (a sender ignores the late edges it makes itself): stretch this bit
                if (can_tx && tq > SYNC) tq <= (tq < late_lim) ? SYNC + 1 : tq + 1'b1 - sjw;
            end else if (after_smp || smp) begin
                // The edge came early: the next bit has begun before this one was counted out. If it is early by no
                // more than the allowed jump, start the next bit here, lined up on the edge exactly as at a start
                // bit. (Counting on to the end of the bit first left the clock four counts behind the bus, which a
                // real bus's uneven edges at the fast rate do not forgive: found with recorded frames, 2026-11-28.)
                if (bd || tq >= early_lim) begin tq <= SYNC + 1; bd_r <= 1'b1; after_smp <= 1'b0; end
                else tq <= tq + sjw;
            end
        end

        // ---- one clock into each bit: drive the bus
        if (bd_r) begin
            case (st)
                HDR, DATA, CRCF: can_tx <= txing ? wb_r : 1'b1;
                ACK:             can_tx <= (txing || crc_err) ? 1'b1 : 1'b0;
                EFLAG:           can_tx <= pflag;
                IDLE: if (pending && !busoff && susp == 0) begin can_tx <= 1'b0; start = 1'b1; txing <= 1'b1; end
                      else can_tx <= 1'b1;
                default:         can_tx <= 1'b1;
            endcase
        end
        // an idle bus goes dominant: somebody's start bit. Line the bit clock up on that edge.
        if (edge_ && st == IDLE && !start) begin
            start = 1'b1; tq <= SYNC + 1; txing <= pending && !busoff && susp == 0;
            smp_r <= 1'b0; after_smp <= 1'b0;       // a sample point of the idle bit clock in this same clock is not the start bit's
        end
        if (start) begin st <= SOF; fast <= 1'b0; end

        // ---- one clock after each sample point: move through the frame with the bit taken
        if (smp_r) begin
            case (st)
                SOF: begin
                    if (!b) sof = 1'b1;
                    else if (txing) e = 1'b1;
                    else st <= IDLE;
                end
                HDR, DATA: begin
                    crc17 <= next17; crc21 <= next21; last <= b;
                    if (stuff_now) begin                                        // this bit is a stuff bit
                        if (b == last) e = 1'b1;
                        if (mine_differs) e = 1'b1;
                        stuff_cnt <= stuff_cnt + 1'b1; same <= 3'd1; stuff_now <= 1'b0;
                    end else begin
                        same <= new_same; stuff_now <= (new_same == 3'd5);
                        if (st == HDR) begin
                            rh <= {rh[19:0], b};
                            if (mine_differs) begin
                                if (n <= 6'd11 && can_tx) txing <= 1'b0;        // lost arbitration: carry on as a receiver
                                else e = 1'b1;
                            end
                            n <= n + 1'b1;
                            if ((n == 6'd12 && b) || (n == 6'd13 && !b) || (n == 6'd14 && b)) begin
                                st <= SKIP; n <= 0; txing <= 1'b0;              // a kind of frame this trial does not read
                            end
                            if (n == 6'd15 && b) fast <= 1'b1;
                            if (n == 6'd20) begin
                                rx_id <= rh[19:9]; rx_dlc <= dlc_now; len <= len_now; use21 <= (len_now > 7'd16);
                                if (len_now == 0) begin st <= CRCF; stuff_now <= 1'b0; end else st <= DATA;
                            end
                        end else begin
                            rbyte <= {rbyte[6:0], b};
                            if (mine_differs) e = 1'b1;
                            bit_i <= bit_i + 1'b1;
                            if (bit_i == 3'd7) begin
                                rx_we <= 1'b1; rx_waddr <= byte_i[5:0]; rx_wdata <= {rbyte[6:0], b};
                                byte_i <= byte_i + 1'b1;
                                if (byte_i + 1'b1 == len) begin st <= CRCF; stuff_now <= 1'b0; end
                            end
                        end
                    end
                end
                CRCF: begin
                    last <= b; q <= (q == 3'd4) ? 3'd0 : q + 1'b1;
                    if (mine_differs) e = 1'b1;
                    if (q == 0) begin
                        if (b == last) e = 1'b1;                                // a fixed stuff bit must differ from the bit before
                    end else begin
                        k <= k + 1'b1;
                        if (k < 4) begin
                            crc17 <= next17; crc21 <= next21;
                            if (b != sc[2'd3 - k[1:0]]) crc_err <= 1'b1;
                            if (k == 3) crcsh <= use21 ? next21 : {next17, 4'b0};
                        end else begin
                            if (b != crcsh[20]) crc_err <= 1'b1;
                            crcsh <= {crcsh[19:0], 1'b0};
                            if (k == (use21 ? 5'd24 : 5'd20)) st <= CDEL;
                        end
                    end
                end
                CDEL: begin fast <= 1'b0; if (!b) e = 1'b1; else st <= ACK; end
                ACK:  begin
                    if (txing && b) begin e = 1'b1; e_ack = 1'b1; end
                    else if (!txing && !crc_err && b) e = 1'b1;                 // this node's own ACK read back recessive: a bit error
                    else st <= ADEL;
                end
                ADEL: begin
                    if (!b) begin if (ack_ext) e = 1'b1; else ack_ext <= 1'b1; end   // an ACK may last two bits
                    else if (!txing && crc_err) e = 1'b1;
                    else begin st <= EOF; n <= 0; end
                end
                EOF: begin
                    if (!b && (txing || n != 6'd6)) e = 1'b1;
                    else if (n == 6'd6) begin
                        // a receiver's frame is good once the sixth bit is: a dominant seventh is an "overload
                        // condition", answered with six dominant bits that count as nothing
                        if (b) st <= IFS; else begin st <= EFLAG; pflag <= 1'b0; ecount <= 1'b0; end
                        n <= 0;
                        if (txing) begin tx_done <= 1'b1; pending <= 1'b0; txing <= 1'b0; sent <= 1'b1; if (tec != 0) tec <= tec - 1'b1; end
                        else begin rx_valid <= 1'b1; if (rec > 8'd127) rec <= 8'd127; else if (rec != 0) rec <= rec - 1'b1; end
                    end else n <= n + 1'b1;
                end
                IFS: begin                                                  // a dominant bit in the gap is the next frame's start bit
                    if (!b && n != 6'd2) begin st <= EFLAG; n <= 0; pflag <= 1'b0; ecount <= 1'b0; end      // overload condition
                    else if (!b) begin sof = 1'b1; txing <= pending && !busoff; end
                    else if (n == 6'd2) begin st <= IDLE; susp <= (sent && passive) ? 4'd8 : 4'd0; sent <= 1'b0; end
                    else n <= n + 1'b1;
                end
                EFLAG:  begin if (n == 6'd5) begin st <= EWAIT; n <= 0; end else n <= n + 1'b1; end
                EWAIT:  if (b) begin st <= EDELIM; n <= 6'd1; end
                        else begin
                            // still dominant after this node's flag. In the first bit: a receiver that sent an active
                            // flag saw the error first, + 8. After every 8 such bits: + 8 for sender and receiver.
                            n <= n + 1'b1;
                            if (!busoff && ((n == 0 && ecount && !e_tx && !pflag) || n[2:0] == 3'd7)) begin
                                if (e_tx && ecount) tec <= tec + 9'd8;
                                else rec <= (rec > 8'd247) ? 8'hff : rec + 8'd8;
                            end
                        end
                EDELIM: begin if (!b) st <= EWAIT; else if (n == 6'd7) begin st <= IFS; n <= 0; end else n <= n + 1'b1; end
                SKIP:   begin if (!b) n <= 0; else if (n == 6'd10) st <= IDLE; else n <= n + 1'b1; end
                IDLE:   if (susp != 0) susp <= susp - 1'b1;
                default: ;
            endcase
            if (sof) begin                                                  // the start bit is in: set up for a new frame
                st <= HDR; n <= 0; byte_i <= 0; bit_i <= 0; last <= 1'b0; same <= 3'd1; stuff_now <= 1'b0;
                stuff_cnt <= 0; crc_err <= 1'b0; ack_ext <= 1'b0; q <= 0; k <= 0; fast <= 1'b0;
                // both CRC registers start as a 1 followed by zeros; the start bit (0) through them leaves the polynomial
                crc17 <= POLY17; crc21 <= POLY21;
            end
            // Save the faulty frame's role throughout its error delimiter.
            // txing itself clears before the first bit of the flag.
            e_r <= e; if (e) e_tx <= txing; e_ack_r <= e_ack;
        end
        // ---- waiting for 11 quiet bits (after reset, or after a frame this trial does not read): every edge is traffic.
        //      Start the count again and line the bit clock up on the edge. Without this the fast part of a frame, read
        //      at the slow rate (one sample every two fast bits), can look like 11 recessive bits in a row.
        if (edge_ && st == SKIP) begin
            st <= SKIP; n <= 0; tq <= SYNC + 1; smp_r <= 1'b0; after_smp <= 1'b0;
        end
        // ---- an error found in the last clock: stop, and send an error frame (six dominant bits, or six recessive
        //      ones if this node is "error passive"). A sender adds 8 to its counter, a receiver 1.
        if (e_r) begin
            st <= EFLAG; n <= 0; fast <= 1'b0; stuff_now <= 1'b0; txing <= 1'b0; error <= 1'b1; ecount <= 1'b1;
            pflag <= passive;                       // as the node was BEFORE this error: the error that makes it passive gets an active flag
            tq <= NSP + 2;                          // carry on as a slow bit two clocks past its sample point (as at the CRC delimiter):
                                                    // a fast bit would otherwise reach the slow sample point again and count as flag bit 1
            if (e_tx) sent <= 1'b1;
            if (e_tx) begin if (!(passive && e_ack_r) && !busoff) tec <= tec + 9'd8; end
            else if (rec != 8'hff) rec <= rec + 1'b1;
        end
        if (busoff) begin
            st <= IDLE; txing <= 1'b0; can_tx <= 1'b1;
            // back after 128 runs of 11 recessive bits, with both counters at 0
            if (smp_r) begin
                if (!b) quiet <= 0;
                else if (quiet == 4'd10) begin
                    quiet <= 0; quiet11 <= quiet11 + 1'b1;
                    if (quiet11 == 7'd127) begin tec <= 0; rec <= 0; end
                end else quiet <= quiet + 1'b1;
            end
            if (edge_) quiet <= 0;                  // any edge is traffic: the fast part of a frame, read at the slow rate, can look recessive throughout
        end else begin quiet <= 0; quiet11 <= 0; end
        if (rst) begin
            rs <= 2'b11; rs_was <= 1'b1; fast <= 1'b0; bit_was <= 1'b1; tq <= 0; st <= SKIP; n <= 0; can_tx <= 1'b1; smp_r <= 1'b0; b <= 1'b1; bd_r <= 1'b0; e_r <= 1'b0; passive <= 1'b0; busoff <= 1'b0; after_smp <= 1'b0;
            e_tx <= 0; pflag <= 0; ecount <= 0; quiet <= 0; quiet11 <= 0;
            bt_last <= NBT - 1; sp_last <= NSP - 1; sjw <= SJW; late_lim <= SYNC + SJW; early_lim <= NBT - 1 - SJW;
            txing <= 1'b0; pending <= 1'b0; tec <= 0; rec <= 0; susp <= 0; sent <= 1'b0; stuff_now <= 1'b0; crc_err <= 1'b0; ack_ext <= 1'b0;
        end
    end
endmodule
