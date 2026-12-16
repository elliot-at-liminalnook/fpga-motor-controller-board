reg started=0;
reg [2:0] history=0;
always @(posedge clk)begin
    if(!started)assume(reset);
    started<=1;
    if(started)begin
        assume(!reset);
        if(history==0 && frame==10 && admit && selected_h>100 && h< -300)
            history<=1;
        if(history==1 && running && !cmd_valid && !reset)
            history<=2;
        if(history==2 && !running && !reset)
            history<=3;
        if(history==3 && tested)
            history<=4;
        cover(history==4 && admit && slot==0 && frame==0);
        cover(frame==9 && admit && h<0 && e>0);
    end
end
