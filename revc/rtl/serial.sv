`default_nettype none
// Trial 1 MHz, MSB-first return: angle[15:0], sequence[7:0], CRC-8/0x07.
// This defines the test contract. No particular encoder has been selected.
// Each transfer starts on a falling clock. The sender updates D then.
// Sample with two register stages on the following rising edge.
module joint_channel(
    input wire clk, reset, sample, serial_data,
    input wire [11:0] rotor,
    input wire rotor_aligned,
    output reg serial_clock, valid, frame_error, disagree, update,
    output reg [15:0] angle
);
    reg [1:0] data_pipe;
    reg [5:0] remaining;
    reg [4:0] half_count;
    reg [31:0] shift;
    reg [7:0] crc, last_tag;
    reg seen;
    reg [11:0] age;
    wire [31:0] word_next = {shift[30:0],data_pipe[1]};
    wire [7:0] crc_next = {crc[6:0],1'b0} ^ ((crc[7]^data_pipe[1]) ? 8'h07 : 8'h00);
    wire stale = seen && (word_next[15:8] != last_tag + 8'd1);
    // The experiment uses an 8:1 rigid gear. Reject more than ~2 rotor
    // degrees of disagreement, allowing for frame time and quantization.
    wire signed [15:0] deviation = $signed({rotor,4'b0}-{word_next[28:16],3'b0});
    wire apart = rotor_aligned && (deviation < -16'sd364 || deviation > 16'sd364);
    wire bad = stale || crc_next != 0;
    always @(posedge clk) begin
        if (reset) begin
            serial_clock<=1;
            data_pipe<=0; remaining<=0; half_count<=0;
            shift<=0; crc<=0; last_tag<=0; seen<=0;
            valid<=0; angle<=0; update<=0; age<=0;
            frame_error<=0; disagree<=0;
        end else begin
            data_pipe<={data_pipe[0],serial_data};
            update<=0;
            if (age < 12'd3600) age<=age+1'b1;
            else begin frame_error<=1; valid<=0; end
            if (sample) begin
                if (remaining != 0) begin frame_error<=1; valid<=0; end
                serial_clock<=0;
                remaining<=32;
                half_count<=17;
                crc<=0;
            end else if (remaining!=0) begin
                if (half_count>0) half_count<=half_count-1'b1;
                else begin
                    half_count<=17;
                    serial_clock<=!serial_clock;
                    if (!serial_clock) begin
                        shift<=word_next;
                        crc<=crc_next;
                        remaining<=remaining-1'b1;
                        if (remaining==1) begin
                            age<=0; seen<=1; update<=1;
                            last_tag<=word_next[15:8];
                            if (bad) frame_error<=1;
                            if (apart) disagree<=1;
                            valid<=!bad && !apart && !frame_error && !disagree && age<3600;
                            if (!bad && !apart) angle<=word_next[31:16];
                        end
                    end
                end
            end
        end
    end
endmodule

// One 40-bit diagnostic snapshot per PWM period. Bit 0 arrives first.
// These sampled signals are for diagnosis, never the only stop path.
module scan_chain(
    input wire clk, reset, sample, serial_data,
    output reg load_n, serial_clock,
    output reg [39:0] status, output reg update
);
    reg [1:0] data_pipe;
    reg [5:0] remain;
    reg [3:0] hold;
    reg [39:0] word;
    always @(posedge clk) begin
        if (reset) begin
            serial_clock<=0; load_n<=1;
            status<=0; word<=0; data_pipe<=0;
            remain<=0; hold<=0; update<=0;
        end else begin
            data_pipe<={data_pipe[0],serial_data};
            update<=0;
            if (sample) begin
                load_n<=0; serial_clock<=0; remain<=40; hold<=8;
            end else if (remain!=0) begin
                if (hold>0) hold<=hold-1'b1;
                else begin
                    hold<=8;
                    if (!load_n) load_n<=1;
                    else if (!serial_clock) begin
                        serial_clock<=1;
                        word<={data_pipe[1],word[39:1]};
                    end else begin
                        serial_clock<=0;
                        remain<=remain-1'b1;
                        if (remain==1) begin
                            status<=word;
                            update<=1;
                        end
                    end
                end
            end
        end
    end
endmodule
`default_nettype wire
