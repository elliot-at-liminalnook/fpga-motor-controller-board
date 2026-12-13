 // Reachability only. Present the ten register writes in order after a
 // possible stop, clear and arm. The unbounded proof has no bus pattern.
 reg [5:0] scenario_tick=0;
 always @(posedge clk) begin
   scenario_tick<=scenario_tick+1;
   if (scenario_tick<=20) begin
     assume(write==(scenario_tick>=5 && scenario_tick<15));
     if (write) assume(address==scenario_tick-5);
     assume(commit==(scenario_tick==15));
   end
 end
