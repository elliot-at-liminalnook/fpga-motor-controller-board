// Test all 1024 converter codes as well as the actual clamp and
// accumulation path. Include unreachable 3-bit carry states after upset.
module digits_proof(input wire [10:0] request,input wire [2:0] carry,
                    input wire direct,input wire [9:0] unbounded);
    localparam integer MULT=3, DISTRIBUTE=1, FLOOR=72;
    // Insert the actual carrier constants here.
    wire [10:0] demand[0:0], command[0:0];
    localparam integer j=0;
    wire [2:0] residual=carry;
    assign demand[0]=request;
    // Insert the actual clamp and carry here.
    wire [9:0] selected=direct ? unbounded : total[9:0];
    wire [2:0] residue;
    // Insert the actual divider here.
    wire [10:0] quotient=command[j];
    wire [10:0] low=MULT==3 ? 11'd72 : 11'd75;
    wire [10:0] high=11'd900-low;
    wire [10:0] expected=request<low ? low : request>high ? high : request;
    always @* begin
        assert(total==({1'b0,expected}+carry));
        assert(total<1024);
        assert(quotient*MULT+residue==selected);
        assert(quotient==selected/MULT);
        assert(residue==selected%MULT);
        assert(residue<MULT);
        if(!direct) assert(quotient<=(high+7)/MULT && quotient>=low/MULT);
    end
endmodule
