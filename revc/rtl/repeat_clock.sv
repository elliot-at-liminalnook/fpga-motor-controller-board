// The monitor samples a 10.5 MHz copy of the 168 MHz system clock.
// A plausible clock does not establish that the pulse timer is running.
`default_nettype none
module repeat_clock(
    input wire clk,reset,forwarded,
    output wire qualified
);
    (* async_reg="true" *) reg [1:0] synch;
    reg previous,seen;
    reg [2:0] age;
    reg [4:0] good;
    wire changed=previous!=synch[1];
    // The first edge after an overlong gap starts a fresh interval.
    // It cannot count as the first completed interval after recovery.
    wire error=(changed && (age<2 || age>=6)) || (!changed && age>=5);
    assign qualified=good[4] && !error;
    always @(posedge clk) begin
        synch<={synch[0],forwarded};
        previous<=synch[1];
        if(reset)begin
            age<=0;
            seen<=0;
            good<=0;
        end else begin
            if(changed)begin
                seen<=1;
                age<=0;
            end else if(age<6)age<=age+1;
            if(error || !seen)good<=0;
            else if(changed && !good[4])good<=good+1;
        end
    end
endmodule
`default_nettype wire
