// Use signed inequalities as an independent specification. The device
// instead compares unsigned magnitudes and uses shifts and subtraction.
module effort_proof(
    input wire clk,reset,inspect,allowed,fresh,
    input wire [1:0] profile,
    input wire [15:0] limit_word,target,command,
    input wire [7:0] target_id,command_id);
    wire accept,invalid,latched;
    effort_check dut(clk,reset,inspect,allowed,fresh,profile,limit_word,
                     target,command,target_id,command_id,accept,invalid,latched);
    wire signed [20:0] base={{5{target[15]}},target};
    wire signed [20:0] proposed={{5{command[15]}},command};
    wire signed [20:0] cap={5'd0,limit_word};
    wire signed [20:0] measured=profile==0 ? proposed*21'sd7 :
                                profile==1 ? proposed*21'sd8 : proposed*21'sd9;
    wire signed [20:0] wanted=base*21'sd10;
    wire supported=profile!=3 && cap>0 && cap<=32767 && base>=-cap &&
                   base<=cap && proposed>=-cap && proposed<=cap;
    wire within_bounds=(base>=0 && measured>=0 && measured<=wanted) ||
                       (base<0 && measured<=0 && measured>=wanted);
    wire legal=allowed && fresh && command_id==target_id &&
               supported && within_bounds;
    reg started=0;
    reg stopped;
    always @(posedge clk) begin
        if(!started)assume(reset);
        started<=1;
        if(reset)stopped<=0;
        else if(inspect && !legal)stopped<=1;
        assert(invalid==!legal);
        assert(!accept || (inspect && !reset && legal && !latched));
        if(started)begin
            assert(stopped==latched);
            assert(accept==(inspect && !reset && !stopped && legal));
        end
        cover(started && accept && base>0 && proposed>base);
        cover(started && accept && base<0 && proposed<base);
        cover(started && accept && base==0 && proposed==0);
        cover(started && stopped && legal && inspect && !reset && !accept);
    end
endmodule
