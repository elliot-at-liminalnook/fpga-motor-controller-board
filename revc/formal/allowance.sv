// Two branches on a fixed current budget. No fairness assumption on delays.
// Only one lane can spend free capacity at a time. Expiry is the revoke input.
// Legitimate frames are either the pending offer or a copy of an old/stale
// transaction. Stale payload is arbitrary. Receipt for a new cap requires
// independent current readback from the lane that actually installed it.
module handoff #(
    parameter W=4, TAG=3,
    parameter [W-1:0] TOTAL=10
)(
    input wire clk,request,lane,
    input wire [W-1:0] requested,junk,
    input wire [TAG-1:0] old,
    input wire [1:0] deliver,confirm,settle,drop,stale,wrong_session,revoke,old_ack
);
    logic start=1;
    always @(posedge clk) start<=0;
    wire [W-1:0] spent [0:1];
    wire [W-1:0] active [0:1];
    wire [W-1:0] offer [0:1];
    wire [TAG-1:0] sent [0:1];
    wire [TAG-1:0] seen [0:1];
    wire [1:0] wait_ack,accept,latched;
    // Remember the previous upper bound on actual branch draw until it has
    // fallen to the new limit. No assumption that it falls in finite time.
    logic [W-1:0] previous [0:1];
    wire [W-1:0] actual [0:1];

    genvar k;
    generate for (k=0;k<2;k=k+1) begin: lane_model
        wire [TAG-1:0] old_id=old<seen[k]?old:seen[k];
        wire [TAG-1:0] seq=stale[k]?old_id:sent[k];
        wire [W-1:0] value=(stale[k] || wrong_session[k])?junk:offer[k];
        wire [TAG-1:0] ack_id=old_ack[k]?old_id:seen[k];
        wire feedback=confirm[k] && !drop[k];
        wire sensed=actual[k]<=active[k];
        assign actual[k]=active[k]>previous[k]?active[k]:previous[k];
        always @(posedge clk) begin
            if (start) previous[k]<=0;
            else if (settle[k]) previous[k]<=active[k];
            else previous[k]<=actual[k];
        end
        reservation #(.W(W),.TAG(TAG)) issuer(
            clk,start,request && lane==k,requested,TOTAL-spent[1-k],
            feedback,ack_id,sensed,wait_ack[k],sent[k],offer[k],spent[k],accept[k]);
        branch_limit #(.W(W),.TAG(TAG)) receiver(
            clk,start,revoke[k],deliver[k],!wrong_session[k],seq,value,
            seen[k],active[k],latched[k]);
        always @(posedge clk) if (!start) begin
            assert(actual[k]<=spent[k]);
            assert(seen[k]<=sent[k]);
            assert(offer[k]<=spent[k]);
            if (latched[k] || revoke[k]) assert(!active[k]);
            if (!$past(start)) begin
                assert(seen[k]>=$past(seen[k]));
                assert(sent[k]>=$past(sent[k]));
                if ($past(latched[k])) assert(latched[k]);
                if ($past(wrong_session[k])) assert(seen[k]==$past(seen[k]));
            end
        end
    end endgenerate
    wire [W:0] booked={1'b0,spent[0]}+{1'b0,spent[1]};
    wire [W:0] utilized={1'b0,actual[0]}+{1'b0,actual[1]};
    logic first=0;
    always @(posedge clk) if (!start) begin
        assert(booked<=TOTAL);
        assert(utilized<=TOTAL);
        if (active[0]==TOTAL) first<=1;
        cover(first && active[1]==TOTAL && active[0]==0);
        cover(first && !active[0] && previous[0]==TOTAL && wait_ack[0] && !latched[0]);
        cover(active[0]!=0 && active[1]!=0 && utilized==TOTAL);
        cover(first && latched[0] && spent[0]==TOTAL && !active[0]);
    end
endmodule
