`default_nettype none
// Simulation integration only. Low-level control uses the held pair unmodified.
// Command inputs are synchronous outputs of an assumed host decoder. Arm
// permission and sensor data must traverse the simulated board contacts.
module motor_node #(parameter integer COMPENSATE=0)(
    input wire clk, reset, por, both_ok, waiting, granted,
    input wire [1:0] closed, push, enc_a, enc_b, enc_z, enc_d,
    input wire [5:0] sd,
    input wire scan_in,
    output wire scan_load, scan_clk, sample_clk,
    output wire [1:0] ssi, heartbeat,
    output wire request,
    output wire [11:0] gates,
    input wire [31:0] command,
    input wire [1:0] command_write, selected,
    output wire [191:0] observation,
    output wire [39:0] diag,
    output wire [31:0] pos,
    output wire [1:0] live, feedback_ok,
    output wire [5:0] rail, excess,
    output wire [1:0] frame_error, disagree, illegal, index_error,
    output wire [1:0] lease,
    output wire sample, scan_ready, pair_fault,
    output wire [3:0] stage, output wire [10:0] epoch
);
    reg sample_clock;
    reg [10:0] phase;
    assign sample_clk=sample_clock;
    assign epoch=phase;
    always @(posedge clk) begin
        if (reset) begin phase<=0; sample_clock<=0; end
        else begin
            sample_clock<=!sample_clock;
            phase<=phase==1799 ? 0 : phase+1'b1;
        end
    end
    // The board has a separate, unsynchronized hard stop. The copies of
    // static flags here serve only the synchronous sequence controller.
    reg [7:0] safety1, safety2;
    always @(posedge clk) begin
        if (reset) begin safety1<=0; safety2<=0; end
        else begin
            safety1<={por,both_ok,waiting,granted,push,closed};
            safety2<=safety1;
        end
    end
    wire power_good=safety2[7];
    wire qualified=safety2[6];
    wire key_seen=safety2[5];
    wire permit=safety2[4];
    wire [1:0] keys=safety2[3:2];
    wire [1:0] stops=~safety2[1:0];
    wire [15:0] amps[0:5];
    wire [15:0] theta[0:1];
    wire [5:0] reading;
    reg [15:0] accepted[0:1];
    reg [1:0] prev_write;
    wire [1:0] want;
    reg [1:0] in_use;
    wire [1:0] valid_cmd = command_write & ~prev_write;
    genvar i;
    generate for (i=0;i<6;i=i+1) begin:phase_current
        current_stream receive(.clk(clk),.reset(reset || !power_good),
            .capture(!sample_clock),.stream(sd[i]),.current(amps[i]),
            .filtered(),.ready(reading[i]),.rail(rail[i]),.excess(excess[i]));
    end endgenerate
    generate for (i=0;i<2;i=i+1) begin:position
        wire [11:0] rotor;
        wire aligned, q_ok, out_ok;
        rotor_count count(.clk(clk),.reset(reset || !power_good),.a(enc_a[i]),.b(enc_b[i]),
            .z(enc_z[i]),.count(rotor),.angle(theta[i]),.aligned(aligned),
            .illegal(illegal[i]),.index_error(index_error[i]),.ready(q_ok));
        joint_channel joint(.clk(clk),.reset(reset || !power_good),.sample(sample),
            .serial_data(enc_d[i]),.rotor(rotor),.rotor_aligned(aligned),
            .serial_clock(ssi[i]),.valid(out_ok),.frame_error(frame_error[i]),
            .disagree(disagree[i]),.update(),.angle(pos[16*i+:16]));
        assign feedback_ok[i]=q_ok && out_ok && (&reading[i*3+:3]);
        reg [17:0] timer;
        assign lease[i]=timer!=0;
        // Require a fresh rising strobe after permission for each axis.
        always @(posedge clk) begin
            if (reset || !permit || !power_good || !request) begin
                accepted[i]<=0; timer<=0; in_use[i]<=0;
            end else if (valid_cmd[i]) begin
                accepted[i]<=command[16*i+:16]; timer<=18'd180000; in_use[i]<=selected[i];
            end else if (timer!=0) timer<=timer-1'b1;
        end
    end endgenerate
    always @(posedge clk) prev_write<=reset ? 2'b11 : command_write;
    scan_chain diagnostic(.clk(clk),.reset(reset || !power_good),.sample(sample),
        .serial_data(scan_in),.load_n(scan_load),.serial_clock(scan_clk),
        .status(diag),.update(scan_ready));

    // One 1 us heartbeat per completed carrier period. Hardware detects a
    // stopped clock even while the outputs are frozen. The two pulses here
    // share a clock and a counter and provide no sensor independence.
    reg [5:0] pulse;
    always @(posedge clk) begin
        if (reset || !power_good) pulse<=0;
        else if (sample) pulse<=36;
        else if (pulse!=0) pulse<=pulse-1'b1;
    end
    assign heartbeat={2{pulse!=0}};

    localparam [3:0] IDLE=0, GRANT=1, QUALIFY=2, CLEAR=3, GAP=4, ARM=5, DRIVE=6;
    reg [3:0] state;
    reg [17:0] dwell;
    reg stopped;
    assign stage=state;
    assign request=state!=IDLE;
    wire healthy=&feedback_ok;
    wire can_request=stopped && qualified && key_seen && (keys==0) &&
                     (stops==0) && healthy && !permit;
    assign want=lease & (state==DRIVE ? in_use : 2'b11);
    always @(posedge clk) begin
        if (reset || !power_good) begin
            state<=IDLE; dwell<=0; stopped<=0;
        end else begin
            if (!healthy || state!=IDLE) stopped<=0;
            else if (&stops) stopped<=1;
            if (state==IDLE) dwell<=0;
            else if (dwell!=18'h3ffff) dwell<=dwell+1'b1;
            if (state==IDLE) begin
                if (can_request) state<=GRANT;
            end else if (!qualified || (|stops) ||
                   (state!=DRIVE && (!healthy || dwell>=180000))) state<=IDLE;
            else if (state==GRANT) begin
                if (permit) begin state<=QUALIFY; dwell<=0; end
            end else if (pair_fault || !permit) state<=IDLE;
            else case(state)
                QUALIFY: if (sample && (&lease) && (|in_use) && dwell>=100) state<=CLEAR;
                CLEAR: state<=GAP;
                GAP: state<=ARM;
                ARM: state<=DRIVE;
                DRIVE: if (!(|(live & want & feedback_ok))) state<=IDLE;
                default: state<=IDLE;
            endcase
        end
    end
    // Load one coherent group 24 ticks before the sample. Busy computation
    // finished near tick 966 of the preceding 1800-tick period.
    reg [15:0] captured[0:9];
    integer m;
    always @(posedge clk) begin
        if (phase==876)
            for(m=0;m<2;m=m+1) begin
                captured[5*m]<=amps[3*m];
                captured[5*m+1]<=amps[3*m+1];
                captured[5*m+2]<=amps[3*m+2];
                captured[5*m+3]<=theta[m];
                captured[5*m+4]<=accepted[m];
            end
    end
    wire writing=state==DRIVE && phase>=877 && phase<=886;
    wire commit=state==DRIVE && phase==887;
    wire [3:0] address=writing ? phase[3:0]-4'd13 : 0;
    pair #(.HEAVY(1),.COMPENSATE(COMPENSATE)) controller(
        .clk(clk),.rst(reset),.permit(permit),.clear(state==CLEAR),.arm(state==ARM),
        .safety_ok(power_good),.stop_contact(stops),
        .lease_ok(want),.feedback_ok(feedback_ok),
        .data(captured[address]),.address(address),.write(writing),.commit(commit),
        .read_trace(1'b0),.trace_word(),.observation(observation),
        .gates(gates),.sample(sample),.live(live),.fault(pair_fault));
endmodule
`default_nettype wire
