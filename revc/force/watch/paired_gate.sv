// Two command reports per frame, one independent local decision per ten.
// One abstract clock here represents the decision boundary of each 50 us
// motor update. All inputs arrive through simulated, already decoded paths.
// Asynchronous stop and clock loss must also inhibit outside this logic.
module paired_gate (
    input wire clk,reset,
    input wire stop_ok,rails_ok,support_ok,power_ok,time_ok,acquisition_ok,epoch_ok,
    input wire test_pass,manual,
    input wire [31:0] boot,
    input wire [13:0] profile_limit,
    input wire cmd_valid,judge_valid,
    input wire [31:0] cmd_boot,judge_boot,
    input wire [15:0] sequence_id,through,
    input wire signed [15:0] h,e,allow_h,allow_e,
    output wire admit,energise,
    output reg signed [15:0] selected_h,selected_e,
    output reg running,tested,
    output reg [15:0] frame,
    output reg [3:0] slot
);
    reg old_manual,old_test,loaded;
    reg [31:0] session,checked_boot;
    reg [13:0] bound,checked_cap;
    reg signed [15:0] held_h,held_e;
    wire first=slot==0;
    wire signed [15:0] target_h=first ? allow_h : held_h;
    wire signed [15:0] target_e=first ? allow_e : held_e;
    wire signed [16:0] delta_h=$signed({h[15],h})-$signed({target_h[15],target_h});
    wire signed [16:0] delta_e=$signed({e[15],e})-$signed({target_e[15],target_e});
    wire close_h=delta_h>=-17'sd1 && delta_h<=17'sd1;
    wire close_e=delta_e>=-17'sd1 && delta_e<=17'sd1;
    wire live=stop_ok && rails_ok && support_ok && power_ok &&
              time_ok && acquisition_ok && epoch_ok && !reset;
    wire signed [15:0] top_h=$signed({2'b00,bound});
    wire within_h=h>=-top_h && h<=top_h && target_h>=-top_h && target_h<=top_h;
    wire within_e=e>=-16'sd9830 && e<=16'sd9830 && target_e>=-16'sd9830 && target_e<=16'sd9830;
    wire intact=bound==profile_limit && boot==session;
    wire arrival=cmd_valid && cmd_boot==session && sequence_id==frame &&
        frame<16'd8000 && judge_valid==first &&
        (!first || (judge_boot==session && through==frame+16'd10));
    wire eligible=profile_limit>0 && profile_limit<=14'd9830 && boot>session;
    wire idle=!cmd_valid && !judge_valid;
    wire confirmed=checked_boot==boot && checked_cap==profile_limit;
    wire restart=tested && confirmed && !old_manual && manual && !test_pass && eligible && idle;
    assign admit=live && running && intact && arrival && within_h && within_e && close_h && close_e;
    assign energise=live && running && loaded && intact;

    always @(posedge clk) begin
        old_manual<=manual;
        old_test<=test_pass;
        if(reset)begin
            session<=0;
            old_manual<=1;
            old_test<=1;
        end
        if(!live || (running && !admit))begin
            tested<=0;
            running<=0;
            loaded<=0;
            bound<=0;
            checked_boot<=0;
            checked_cap<=0;
            slot<=0;
            frame<=0;
            selected_h<=0;
            selected_e<=0;
            held_h<=0;
            held_e<=0;
        end else if(!running)begin
            if(!idle || !eligible || manual) tested<=0;
            else if(test_pass && !old_test)begin
                tested<=1;
                checked_boot<=boot;
                checked_cap<=profile_limit;
            end else if(!confirmed)tested<=0;
            if(restart)begin
                session<=boot;
                bound<=profile_limit;
                running<=1;
            end
        end else begin
            loaded<=1;
            frame<=frame+1'b1;
            slot<=slot==9 ? 4'd0 : slot+1'b1;
            selected_h<=h;
            selected_e<=e;
            if(first)begin
                held_h<=allow_h;
                held_e<=allow_e;
            end
        end
    end
endmodule
