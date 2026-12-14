// At 100 kHz five carrier cycles share each 20 kHz demand.
// 256 = 51 * 5 + 1 and 16 = 3 * 5 + 1. Split before summing.
`default_nettype none
module scale5(
    input wire [9:0] total,
    output wire [10:0] quotient,
    output wire [2:0] residue
);
    function [2:0] fifth(input [3:0] digit);
        case(digit)
            1,6,11:fifth=1;
            2,7,12:fifth=2;
            3,8,13:fifth=3;
            4,9,14:fifth=4;
            default:fifth=0;
        endcase
    endfunction
    function [1:0] whole(input [3:0] digit);
        case(digit)
            0,1,2,3,4:whole=0;
            5,6,7,8,9:whole=1;
            10,11,12,13,14:whole=2;
            default:whole=3;
        endcase
    endfunction
    wire [1:0] upper=total[9:8];
    wire [3:0] mid=total[7:4];
    wire [3:0] lo=total[3:0];
    wire [7:0] q_upper=upper==1 ? 8'd51 : upper==2 ? 8'd102 : upper==3 ? 8'd153 : 8'd0;
    wire [5:0] q_mid={1'b0,mid,1'b0}+{2'b0,mid}+{4'b0,whole(mid)};
    wire [3:0] fractions={2'b0,upper}+{1'b0,fifth(mid)}+{1'b0,fifth(lo)};
    wire [2:0] adjust={1'b0,whole(lo)}+{1'b0,whole(fractions)};
    assign quotient={3'b0,q_upper}+{5'b0,q_mid}+{8'b0,adjust};
    assign residue=fifth(fractions);
endmodule
`default_nettype wire
