// Independent reference uses a history of physical transitions instead
// of a saturated age counter. Each bit in the chain denotes a completed
// interval with a measured length between three and six samples.
module relock(input wire clk,pin,clear);
    reg [2:0] warm=0,samples;
    reg [5:0] recent;
    reg [15:0] chain;
    wire reset=clear || !warm[2];
    wire arrived=samples[2]!=samples[1];
    wire valid=!(|recent[1:0]) && (|recent[5:2]);
    wire live=arrived ? valid : (|recent[4:0]);
    wire result;
    repeat_clock core(clk,reset,pin,result);
    reg timed_out=0;
    always @(posedge clk)begin
        warm<={warm[1:0],1'b1};
        samples<={samples[1:0],pin};
        if(reset)begin
            recent<=0;
            chain<=0;
            timed_out<=0;
        end else begin
            recent<={recent[4:0],arrived};
            if(arrived)chain<={chain[14:0],valid};
            if(!arrived && recent==6'b100000)timed_out<=1;
        end
        if(warm[2])begin
            assert(result==((&chain) && live));
            cover(result && timed_out);
        end
    end
endmodule
