// Replace a comparison against a constant by a lexicographic chain.
// Flip the high bit on both sides after sign extension for signed order.
// Width reduction can leave asymmetric inputs. Respect Yosys extension rules.
(* techmap_celltype = "$lt $gt $le $ge" *)
module order_bits(A,B,Y);
    parameter A_WIDTH=1,B_WIDTH=1,Y_WIDTH=1,A_SIGNED=0,B_SIGNED=0;
    parameter _TECHMAP_CONSTMSK_A_=0,_TECHMAP_CONSTMSK_B_=0;
    parameter _TECHMAP_CELLTYPE_="";
    input [A_WIDTH-1:0] A;
    input [B_WIDTH-1:0] B;
    output [Y_WIDTH-1:0] Y;
    localparam W=A_WIDTH>B_WIDTH ? A_WIDTH : B_WIDTH;
    localparam S=A_SIGNED && B_SIGNED;
    localparam reverse=_TECHMAP_CELLTYPE_=="$gt" || _TECHMAP_CELLTYPE_=="$ge";
    wire _TECHMAP_FAIL_=Y_WIDTH!=1 || !((&_TECHMAP_CONSTMSK_A_) || (&_TECHMAP_CONSTMSK_B_));
    wire [W-1:0] lhs={{(W-A_WIDTH){S && A[A_WIDTH-1]}},A};
    wire [W-1:0] rhs={{(W-B_WIDTH){S && B[B_WIDTH-1]}},B};
    wire [W-1:0] mask={S,{(W-1){1'b0}}};
    wire [W-1:0] x=(reverse ? rhs : lhs)^mask;
    wire [W-1:0] y=(reverse ? lhs : rhs)^mask;
    wire [W:0] below;
    assign below[0]=_TECHMAP_CELLTYPE_=="$le" || _TECHMAP_CELLTYPE_=="$ge";
    genvar i;
    generate for (i=0;i<W;i=i+1) begin: order
        assign below[i+1]=(x[i]==y[i]) ? below[i] : y[i];
    end endgenerate
    assign Y=below[W];
endmodule
