// Test boundary for comparing mapped logic. No assigned physical pins.
// The register input is synchronous and artificial. It represents the
// outputs of a command decoder, local calibration and a separate ADC.
`default_nettype none
module compute(
    input wire clk,reset,por,both_ok,waiting,granted,
    input wire [1:0] closed,push,enc_a,enc_b,enc_z,enc_d,
    input wire [5:0] sd,
    input wire scan_in,
    input wire strobe,
    input wire [3:0] index,
    input wire [15:0] din,
    output wire scan_load,scan_clk,sample_clk,request,
    output wire [1:0] ssi,heartbeat,
    output wire [11:0] gates,
    output reg [3:0] digest
);
    reg [15:0] slot[0:15];
    reg [1:0] fire;
    always @(posedge clk) begin
        fire<=0;
        if(!reset && strobe) begin
            slot[index]<=din;
            if(index==2) fire<=din[1:0];
        end
    end
    wire [191:0] observed;
    wire [39:0] diag;
    wire [31:0] pos;
    wire [1:0] live;
    wire [15:0] trace_data;
    wire [7:0] bad;
    wire [1:0] denied;
    motor_node logic_test(
        .clk(clk),.reset(reset),.por(por),.both_ok(both_ok),.waiting(waiting),
        .granted(granted),.closed(closed),.push(push),.enc_a(enc_a),.enc_b(enc_b),
        .enc_z(enc_z),.enc_d(enc_d),.sd(sd),.scan_in(scan_in),
        .scan_load(scan_load),.scan_clk(scan_clk),.sample_clk(sample_clk),
        .request(request),.ssi(ssi),.heartbeat(heartbeat),.gates(gates),
        .command({slot[1],slot[0]}),.command_write(fire),.selected(slot[2][3:2]),
        .trial_kp(slot[3]),.trial_ki(slot[4]),.trial_limit(slot[5]),.trial_gear_ten(slot[2][4]),
        .observation(observed),.diag(diag),.pos(pos),.live(live),
        .trace_lookup(slot[15][8:0]),.trace_data(trace_data)
`ifdef PULSES
        ,.max_span(15'd6800),.voltage_ticks({slot[14][7:0],slot[13]}),.method(5'd19),
        .pulse_bad(denied)
`endif
`ifdef BACKUP
        ,.witness_word({slot[11],slot[10],slot[9],slot[8],slot[7],slot[6]}),
        .witness_mask(3'b011),.witness_sum(1'b1),.witness_valid(slot[2][6:5]),
        .witness_id(slot[12]),.witness_failure(bad)
`endif
    );
`ifndef BACKUP
    assign bad=0;
`endif
`ifndef PULSES
    assign denied=0;
`endif
    // Fold the event state to four test pins so the tools must keep it.
    // Accounting for a deployable recorder is a separate experiment.
    reg [23:0] groups;
    reg [7:0] status;
    always @(posedge clk) begin
        status<={^pos[31:16],^pos[15:0],^diag[39:20],^diag[19:0],^trace_data,
                 ^bad,^denied,^live};
        digest<={^status,^groups[23:16],^groups[15:8],^groups[7:0]};
    end
    for(genvar j=0;j<24;j=j+1) begin:keep_data
        always @(posedge clk) groups[j]<=^observed[8*j+:8];
    end
endmodule
`default_nettype wire
