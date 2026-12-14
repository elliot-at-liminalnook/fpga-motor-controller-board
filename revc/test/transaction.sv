// Test harness for standalone allocator and receiver. C++ supplies a
// serialized free-space calculation and independent observed-current events.
module transaction(
    input wire clk, reset, request, ack, verified, stop, delivery, match,
    input wire [11:0] want, room, data_word,
    input wire [31:0] receipt, received,
    output wire pending, accepted, blocked,
    output wire [11:0] held, issued, level,
    output wire [31:0] sent, applied
);
    reservation bank(clk,reset,request,want,room,ack,receipt,verified,
                     pending,sent,issued,held,accepted);
    branch_limit receiver(clk,reset,stop,delivery,match,received,data_word,
                          applied,level,blocked);
endmodule
