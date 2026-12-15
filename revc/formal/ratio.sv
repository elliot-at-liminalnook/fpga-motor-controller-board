module ratio_proof(
    input wire [11:0] rotor,
    input wire [15:0] position,
    input wire ten, twelve, aligned
);
    wire apart;
    ratio_check dut(.*);
    wire [3:0] scale=ten ? 10 : twelve ? 12 : 8;
    wire [19:0] expected=scale*position;
    wire [15:0] measured=16*rotor;
    wire [15:0] distance=expected[15:0]>measured ?
        expected[15:0]-measured : measured-expected[15:0];
    wire match=distance<=364 || distance>=65536-364;
    always @* begin
        assert(apart == ((ten && twelve) || (aligned && !match)));
        cover(twelve && !ten && aligned && !apart && distance==65536-364);
        // The first representable deviation beyond 364 at 12 to 1 is 368.
        if(twelve && !ten) assert(distance[1:0]==0);
        cover(twelve && !ten && aligned && apart && distance==368);
        cover(!twelve && !ten && aligned && !apart && expected[19:16]>1);
        cover(!twelve && ten && aligned && apart && distance>365);
        cover(twelve && ten && !aligned && apart);
    end
endmodule
