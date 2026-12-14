// Inductive step for one serialized lane at implementation width.
// All other branches collectively reserve "others". It changes between
// steps only within the space previously reserved for other branches.
module lane_check(
    input wire clk,request,
    input wire [11:0] amount,unused_payload,others,
    input wire [31:0] old,
    input wire confirm,settle,deliver,stale,wrong_epoch,revoke,lagging_receipt
);
    localparam W=12, TAG=32;
    (* anyconst *) reg [11:0] total;
    logic start=1;
    always @(posedge clk) start<=0;
    wire pending,accept,blocked;
    wire [31:0] sent,seen;
    wire [11:0] offered,reserved,active;
    logic [11:0] prior;
    wire [11:0] draw=active>prior?active:prior;
    wire [31:0] earlier=old<seen ? old : seen;
    wire [31:0] ack=lagging_receipt?earlier:seen;
    wire [31:0] packet=stale?earlier:sent;
    wire [11:0] message=(stale || wrong_epoch)?unused_payload:offered;
    wire measured=draw<=active;
    wire [12:0] before_sum={1'b0,reserved}+{1'b0,others};
    wire [11:0] room=total-others;
    reservation #(.W(W),.TAG(TAG)) supervisor(
        clk,start,request,amount,room,confirm,ack,measured,pending,sent,offered,reserved,accept);
    branch_limit #(.W(W),.TAG(TAG)) branch(
        clk,start,revoke,deliver,!wrong_epoch,packet,message,seen,active,blocked);
    always @(posedge clk) begin
        if (start) prior<=0;
        else if (settle) prior<=active;
        else prior<=draw;
        if (!start) begin
            // The arbiter checks the pre-existing sum. Inductively show it stays valid
            // with all other reservations unchanged through this one transaction.
            assume(before_sum<={1'b0,total});
            assert(offered<=reserved);
            assert(active<=reserved);
            assert(draw<=reserved);
            assert(seen<=sent);
            if (!pending) assert(seen==sent && reserved==offered);
            if (seen==sent) assert(active<=offered);
            if (seen<sent) assert(pending && (sent==seen+1'b1));
            if (revoke || blocked) assert(active==0);
            if ($past(revoke)) assert(blocked);
            if (!$past(start)) begin
                assert({1'b0,reserved}+{1'b0,$past(others)}<={1'b0,total});
                assert(seen>=$past(seen));
                assert(sent>=$past(sent));
                if ($past(blocked)) assert(blocked);
                if ($past(wrong_epoch)) assert(seen==$past(seen));
                if (reserved<$past(reserved))
                    assert($past(pending && confirm && measured && ack==sent));
            end
        end
    end
endmodule
