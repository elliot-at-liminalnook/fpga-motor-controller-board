// One branch for one direction of power. New session only after all lanes
// are isolated, the old epoch is retired and the stop / restart test ran.
// The amount is unsigned in current quanta. A separate bank owns regeneration.
module reservation #(parameter W=12, TAG=32)(
    input wire clk, isolated_session_reset,
    input wire request,
    input wire [W-1:0] amount, room,
    input wire readback,
    input wire [TAG-1:0] receipt,
    input wire current_verified,
    output logic pending,
    output logic [TAG-1:0] ticket,
    output logic [W-1:0] offer, reserved,
    output wire accepted
);
    // At most one transaction in flight per lane. No counter wrap.
    assign accepted=request && !isolated_session_reset && !pending && !(&ticket)
                        && amount<=room && amount!=reserved;
    always @(posedge clk) begin
        if (isolated_session_reset) begin
            reserved<=0;
            offer<=0;
            ticket<=0;
            pending<=0;
        end else if (accepted) begin
            pending<=1;
            ticket<=ticket+1'b1;
            offer<=amount;
            // A reduction cannot fund another branch until acknowledged.
            reserved<=amount>reserved ? amount : reserved;
        end else if (pending && readback && receipt==ticket && current_verified) begin
            reserved<=offer;
            pending<=0;
        end
    end
endmodule

module branch_limit #(parameter W=12, TAG=32)(
    input wire clk, isolated_session_reset, revoke,
    input wire delivery, same_session,
    input wire [TAG-1:0] serial,
    input wire [W-1:0] amount,
    output logic [TAG-1:0] applied,
    output wire [W-1:0] authorized,
    output logic blocked
);
    logic [W-1:0] cap;
    // Revocation never advertises freed capacity to the supervisor by itself.
    assign authorized=(blocked || revoke || isolated_session_reset) ? 0 : cap;
    always @(posedge clk) begin
        if (isolated_session_reset) begin
            applied<=0;
            cap<=0;
            blocked<=revoke;
        end else if (revoke || blocked) begin
            blocked<=1;
            cap<=0;
        end else if (delivery && same_session && !(&applied) && serial==applied+1'b1) begin
            cap<=amount;
            applied<=serial;
        end
    end
endmodule
