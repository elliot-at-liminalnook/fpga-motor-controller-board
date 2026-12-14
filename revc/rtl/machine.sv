`default_nettype none
// Software harness only. Bits correspond to sorted electrical ball names.
// e631886711e3396d03088405a5d8bb518c564e266311212975fcb70307b5f1b6
module machine #(parameter integer COMPENSATE=0)(
    input wire clk, reset,
    input wire [63:0] pin_in, output wire [63:0] pin_out,
    input wire [31:0] command,
    input wire [1:0] command_write, selected,
    output wire [191:0] observation,
    output wire [39:0] diag,
    output wire [31:0] pos,
    output wire [1:0] live, feedback_ok, lease,
    output wire [5:0] rail, excess,
    output wire [1:0] frame_error, disagree, illegal, index_error,
    output wire sample, scan_ready, pair_fault,
    output wire [3:0] stage, output wire [10:0] epoch
);
    // A1 J2501.11 ARM_REQ
    wire ARM_REQ;
    assign pin_out[0]=ARM_REQ;
    // A10 J2502.58 CAN_TX
    assign pin_out[1]=1'b1;
    // A11 J2502.56 SCAN_LOAD_SRC
    wire SCAN_LOAD_SRC;
    assign pin_out[2]=SCAN_LOAD_SRC;
    // B10 J2502.57 MDIO
    assign pin_out[3]=1'b0;
    // B11 J2502.55 B_MON_IN
    assign pin_out[4]=1'b0;
    // B3 J2502.19 A_REL_CMD
    assign pin_out[5]=1'b0;
    // C10 J2502.53 SCAN_IN
    wire SCAN_IN=pin_in[6];
    assign pin_out[6]=1'b0;
    // C11 J2502.51 CLK50
    assign pin_out[7]=1'b0;
    // C3 J2502.21 B_REL_CMD
    assign pin_out[8]=1'b0;
    // D10 J2502.49 TX_EN_SRC
    assign pin_out[9]=1'b0;
    // D11 J2502.47 TX_D1_SRC
    assign pin_out[10]=1'b0;
    // E10 J2502.54 POR_OK
    wire POR_OK=pin_in[11];
    assign pin_out[11]=1'b0;
    // E11 J2502.52 B_PUSH
    wire B_PUSH=pin_in[12];
    assign pin_out[12]=1'b0;
    // E3 J2502.23 SCAN_CLK_SRC
    wire SCAN_CLK_SRC;
    assign pin_out[13]=SCAN_CLK_SRC;
    // F1 J2501.9 B_LIVE
    wire B_LIVE;
    assign pin_out[14]=B_LIVE;
    // F2 J2501.7 A_LIVE
    wire A_LIVE;
    assign pin_out[15]=A_LIVE;
    // F5 J2502.20 MON_CLK_SRC
    assign pin_out[16]=1'b0;
    // F6 J2502.13 B_ENC_B
    wire B_ENC_B=pin_in[17];
    assign pin_out[17]=1'b0;
    // F7 J2502.11 BU_SD
    wire BU_SD=pin_in[18];
    assign pin_out[18]=1'b0;
    // G1 J2501.20 AW_PWML
    wire AW_PWML;
    assign pin_out[19]=AW_PWML;
    // G10 J2502.43 TX_D0_SRC
    assign pin_out[20]=1'b0;
    // G11 J2502.41 RX_ER
    assign pin_out[21]=1'b0;
    // G2 J2501.18 AW_PWMH
    wire AW_PWMH;
    assign pin_out[22]=AW_PWMH;
    // G4 J2501.30 A_ENC_D
    wire A_ENC_D=pin_in[23];
    assign pin_out[23]=1'b0;
    // G5 J2502.22 MON_DATA_SRC
    assign pin_out[24]=1'b0;
    // G7 J2502.16 B_ENC_D
    wire B_ENC_D=pin_in[25];
    assign pin_out[25]=1'b0;
    // G8 J2502.18 B_SSI
    wire B_SSI;
    assign pin_out[26]=B_SSI;
    // H1 J2501.34 SAMPLE_CLK
    wire SAMPLE_CLK;
    assign pin_out[27]=SAMPLE_CLK;
    // H10 J2502.39 CRS_DV
    assign pin_out[28]=1'b0;
    // H11 J2502.37 RX_D0
    assign pin_out[29]=1'b0;
    // H2 J2501.36 A_MON_IN
    assign pin_out[30]=1'b0;
    // H4 J2501.32 A_SSI
    wire A_SSI;
    assign pin_out[31]=A_SSI;
    // H5 J2502.4 BW_PWML
    wire BW_PWML;
    assign pin_out[32]=BW_PWML;
    // H7 J2502.14 B_ENC_Z
    wire B_ENC_Z=pin_in[33];
    assign pin_out[33]=1'b0;
    // H8 J2502.12 B_ENC_A
    wire B_ENC_A=pin_in[34];
    assign pin_out[34]=1'b0;
    // J1 J2501.26 A_ENC_B
    wire A_ENC_B=pin_in[35];
    assign pin_out[35]=1'b0;
    // J10 J2502.35 RX_D1
    assign pin_out[36]=1'b0;
    // J11 J2502.33 MDC_SRC
    assign pin_out[37]=1'b0;
    // J2 J2501.28 A_ENC_Z
    wire A_ENC_Z=pin_in[38];
    assign pin_out[38]=1'b0;
    // J4 J2501.14 AV_PWML
    wire AV_PWML;
    assign pin_out[39]=AV_PWML;
    // J5 J2502.6 BV_PWMH
    wire BV_PWMH;
    assign pin_out[40]=BV_PWMH;
    // J7 J2502.36 CAN_RX
    assign pin_out[41]=1'b0;
    // J8 J2502.7 BV_PWML
    wire BV_PWML;
    assign pin_out[42]=BV_PWML;
    // K1 J2501.10 AU_SD
    wire AU_SD=pin_in[43];
    assign pin_out[43]=1'b0;
    // K10 J2502.44 GRANTED
    wire GRANTED=pin_in[44];
    assign pin_out[44]=1'b0;
    // K11 J2502.46 BOTH_OK
    wire BOTH_OK=pin_in[45];
    assign pin_out[45]=1'b0;
    // K2 J2501.12 AV_PWMH
    wire AV_PWMH;
    assign pin_out[46]=AV_PWMH;
    // K4 J2501.16 AV_SD
    wire AV_SD=pin_in[47];
    assign pin_out[47]=1'b0;
    // K5 J2502.10 BU_PWML
    wire BU_PWML;
    assign pin_out[48]=BU_PWML;
    // K6 J2502.32 B_ADC_N
    assign pin_out[49]=1'b1;
    // K7 J2502.34 CAL_N
    assign pin_out[50]=1'b1;
    // K8 J2502.9 BU_PWMH
    wire BU_PWMH;
    assign pin_out[51]=BU_PWMH;
    // K9 J2502.5 BW_SD
    wire BW_SD=pin_in[52];
    assign pin_out[52]=1'b0;
    // L1 J2501.8 AU_PWML
    wire AU_PWML;
    assign pin_out[53]=AU_PWML;
    // L10 J2502.42 WAITING
    wire WAITING=pin_in[54];
    assign pin_out[54]=1'b0;
    // L11 J2502.48 A_PUSH
    wire A_PUSH=pin_in[55];
    assign pin_out[55]=1'b0;
    // L2 J2501.6 AU_PWMH
    wire AU_PWMH;
    assign pin_out[56]=AU_PWMH;
    // L3 J2501.24 A_ENC_A
    wire A_ENC_A=pin_in[57];
    assign pin_out[57]=1'b0;
    // L4 J2501.22 AW_SD
    wire AW_SD=pin_in[58];
    assign pin_out[58]=1'b0;
    // L5 J2502.8 BV_SD
    wire BV_SD=pin_in[59];
    assign pin_out[59]=1'b0;
    // L6 J2502.30 A_ADC_N
    assign pin_out[60]=1'b1;
    // L7 J2502.38 A_CLOSED
    wire A_CLOSED=pin_in[61];
    assign pin_out[61]=1'b0;
    // L8 J2502.40 B_CLOSED
    wire B_CLOSED=pin_in[62];
    assign pin_out[62]=1'b0;
    // L9 J2502.3 BW_PWMH
    wire BW_PWMH;
    assign pin_out[63]=BW_PWMH;
    motor_node #(.COMPENSATE(COMPENSATE)) node(
        .clk(clk),.reset(reset),.command(command),.command_write(command_write),
        .selected(selected),.observation(observation),.diag(diag),.pos(pos),
        .live(live),.feedback_ok(feedback_ok),.rail(rail),.excess(excess),
        .frame_error(frame_error),.disagree(disagree),.illegal(illegal),
        .index_error(index_error),.lease(lease),.sample(sample),
        .scan_ready(scan_ready),.pair_fault(pair_fault),.stage(stage),.epoch(epoch),
        .por({POR_OK}),
        .both_ok({BOTH_OK}),
        .waiting({WAITING}),
        .granted({GRANTED}),
        .closed({B_CLOSED,A_CLOSED}),
        .push({B_PUSH,A_PUSH}),
        .enc_a({B_ENC_A,A_ENC_A}),
        .enc_b({B_ENC_B,A_ENC_B}),
        .enc_z({B_ENC_Z,A_ENC_Z}),
        .enc_d({B_ENC_D,A_ENC_D}),
        .sd({BW_SD,BV_SD,BU_SD,AW_SD,AV_SD,AU_SD}),
        .scan_in({SCAN_IN}),
        .scan_load({SCAN_LOAD_SRC}),
        .scan_clk({SCAN_CLK_SRC}),
        .sample_clk({SAMPLE_CLK}),
        .ssi({B_SSI,A_SSI}),
        .heartbeat({B_LIVE,A_LIVE}),
        .request({ARM_REQ}),
        .gates({BW_PWMH,BV_PWMH,BU_PWMH,BW_PWML,BV_PWML,BU_PWML,AW_PWMH,AV_PWMH,AU_PWMH,AW_PWML,AV_PWML,AU_PWML}));
endmodule
`default_nettype wire
