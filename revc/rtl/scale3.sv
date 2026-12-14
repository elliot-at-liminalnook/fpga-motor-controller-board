// Exact radix-16 divider for the 60 kHz carrier. Each hexadecimal
// place value leaves remainder one after division by three. Quotient
// and remainder must be valid on the same clock as the original.
`default_nettype none
module scale3(
    input wire [9:0] total,
    output wire [10:0] quotient,
    output wire [2:0] residue
);
    function [1:0] third(input [3:0] digit);
        case(digit)
            1,4,7,10,13:third=1;
            2,5,8,11,14:third=2;
            default:third=0;
        endcase
    endfunction
    function [2:0] whole(input [3:0] digit);
        case(digit)
            0,1,2:whole=0;
            3,4,5:whole=1;
            6,7,8:whole=2;
            9,10,11:whole=3;
            12,13,14:whole=4;
            default:whole=5;
        endcase
    endfunction
    // 256/3 = 85 + 1/3, 16/3 = 5 + 1/3.
    wire [1:0] upper=total[9:8];
    wire [3:0] mid=total[7:4];
    wire [3:0] lo=total[3:0];
    wire [8:0] q_upper=upper==3 ? 9'd256 : {1'b0,upper,upper,upper,upper};
    wire [6:0] q_mid={1'b0,mid,2'b0}+{3'b0,mid}+{4'b0,whole(mid)};
    wire [2:0] fractions={1'b0,third({2'b0,upper})}+{1'b0,third(mid)}+{1'b0,third(lo)};
    wire [3:0] adjust={1'b0,whole(lo)}+{1'b0,whole({1'b0,fractions})};
    assign quotient={2'b0,q_upper}+{4'b0,q_mid}+{7'b0,adjust};
    assign residue={1'b0,third({1'b0,fractions})};
endmodule
`default_nettype wire
