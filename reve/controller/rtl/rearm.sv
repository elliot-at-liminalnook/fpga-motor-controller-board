// Only a withdrawal monitor. hard_ok also cuts the physical enable directly.
// ack, proof, command_ok and observation are synchronous to clk. Neither the
// operator's input conditioning nor the external electrical veto lives here.
`default_nettype none
module e_rearm #(
    parameter [5:0] FILL=6'd49
) (
    input wire clk,reset,
    input wire hard_ok,command_ok,proof,ack,grant,test_start,
    input wire finish,observation,
    input wire [11:0] alarm,
    input wire broken,
    output wire permit,eligible,
    output reg [15:0] reason
);
    // Even when the clock is paused, loss of the external chain clears
    // the vote. Reappearance can only let the qualification start anew.
    reg [1:0] safe;
    wire chain=hard_ok && !reset;
    always @(posedge clk or negedge chain) begin
        if(!chain) safe<=0;
        else safe<={safe[0],1'b1};
    end
    reg [5:0] good;
    reg saw_test_low, saw_open, pending,running,ratified,start_low;
    wire clean=safe[1] && command_ok;
    wire invalid=broken || (observation && |alarm);
    wire history_ok=good==FILL;
    // Never open the chain combinatorially when synchronous prerequisites
    // rise. They must be held and accepted on a boundary.
    assign eligible=clean && proof && !test_start && saw_test_low &&
                    history_ok && ratified && !invalid && !running;
    assign permit=chain && safe[1] && running;
    wire interrupted=running || pending;
    wire [15:0] now={broken,interrupted && (!proof || test_start),interrupted && !command_ok,
                     interrupted && !safe[1],observation ? alarm : 12'b0};
    always @(posedge clk) begin
        if(reset)begin
            good<=0;saw_test_low<=0;saw_open<=0;
            pending<=0;running<=0;reason<=0;ratified<=0;start_low<=0;
        end else begin
            if(reason==0 && |now)reason<=now;
            if(!clean || invalid || (interrupted && (!proof || test_start)))begin
                good<=0;saw_test_low<=0;saw_open<=0;
                pending<=0;running<=0;ratified<=0;start_low<=0;
            end else begin
                if(observation && !history_ok)good<=good+1'b1;
                start_low<=!test_start;
                if(test_start)begin
                    saw_test_low<=!proof && start_low && good!=0;
                    ratified<=0;
                end else if(!proof)begin
                    if(ratified)saw_test_low<=0;
                    ratified<=0;
                end else if(grant && saw_test_low)ratified<=1;
                if(!eligible)saw_open<=0;
                else if(!ack)saw_open<=1;
                else if(saw_open)begin
                    pending<=1;
                    saw_open<=0;
                end
                if(finish && pending)begin
                    pending<=0;running<=1;
                    reason<=0;
                end
            end
        end
    end
endmodule

// A renewal represents one accepted host message from a distinct checker.
// It must be a pulse. Held-high lines cannot maintain permission. Start with
// an observed low. Expire after at most LIMIT periods, charging a partial one.
module e_age #(
    parameter [6:0] LIMIT=7'd120
) (
    input wire clk,reset,consent,finish,renew,
    output wire fresh,update
);
    reg [6:0] remaining;
    reg low;
    assign update=renew && low && consent;
    assign fresh=consent && |remaining && !(finish && remaining==1 && !update);
    always @(posedge clk) begin
        if(reset || !consent)begin
            remaining<=0;low<=0;
        end else begin
            low<=!renew;
            if(update)remaining<=LIMIT;
            else if(finish && |remaining)remaining<=remaining-1'b1;
        end
    end
endmodule
`default_nettype wire
