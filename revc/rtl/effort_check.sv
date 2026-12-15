// Proposed independent data check for a signed force-trim command.
// A trusted source must supply the accepted target, profile, maximum
// current, sequence and freshness. This check does not establish that
// source's independence. It can only veto a request at a control frame.
`default_nettype none
module effort_check(
    input wire clk, reset, inspect, allowed, fresh,
    input wire [1:0] profile,
    input wire [15:0] limit_word, target, command,
    input wire [7:0] target_id, command_id,
    output wire accept, invalid,
    output reg latched
);
    wire [15:0] x=target[15] ? (~target+16'd1) : target;
    wire [15:0] y=command[15] ? (~command+16'd1) : command;
    // 32768 * 10 requires 19 unsigned bits.
    wire [18:0] yy={3'd0,y};
    wire [18:0] weighted=profile==0 ? (yy<<3)-yy :
                         profile==1 ? (yy<<3) : (yy<<3)+yy;
    wire [18:0] upper={x,3'd0}+{2'd0,x,1'b0};
    wire correct_sign=command==0 || command[15]==target[15];
    wire configured=profile!=3 && !limit_word[15] && limit_word!=0;
    wire sane=configured && x<=limit_word && y<=limit_word &&
              correct_sign && weighted<=upper;
    assign invalid=!allowed || !fresh || command_id!=target_id || !sane;
    assign accept=inspect && !reset && !latched && !invalid;
    always @(posedge clk) begin
        if(reset)latched<=0;
        else if(inspect && invalid)latched<=1;
    end
endmodule
`default_nettype wire
