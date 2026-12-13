 reg [1:0] command_seen=0;
 always @(posedge clk) begin
   if ($initstate) assume(rst);
   else begin
     // The separate unbounded timing proof supplies this one assumption.
     assume((high & low)==0);
     if (rst || !permit || !safety_ok || (|stop_contact) || (|bad) ||
         (sample && (|(live & ~fresh))) || rejected) begin
       assert(fault);
       assert(gates==0);
     end
     if ($past(fault || invalid_commit)) assert(!armed && !cleared && !proved && live==0 && gates==0);
     if ($past(invalid_commit && !rst)) assert(fault && rejected);
     if ($past(commit && (!complete || write || sample || (|busy)))) assert(!armed && !live);
     if ($past(rst)) assert(!live && !armed && !cleared && !proved && !stop_seen);
     if (stop_seen && !$past(stop_seen))
       assert($past(!rst && !permit && safety_ok && (&feedback_ok) && !(|bad) && (&stop_contact)));
     if (proved && !$past(proved)) assert($past(stop_seen && !fault && (&feedback_ok)));
     if (cleared && !$past(cleared))
       assert($past(proved && clear && !prev_clear && !arm && (&checked) && (&feedback_ok) && !fault));
     if (armed && !$past(armed))
       assert($past(cleared && arm && !prev_arm && !clear && (&valid) && !fault && !invalid_commit));
     if (|live) assert(armed);
     if (armed) assert(!cleared && !proved);
     assert(!( |(gates[5:3]&gates[2:0])));
     assert(!( |(gates[11:9]&gates[8:6])));
     cover(armed);
     cover(|gates);
     cover((|$past(gates)) && !(|gates) && !permit);
     cover((|$past(gates)) && timeout && fault);
   end
 end
 generate for (genvar k=0;k<2;k=k+1) begin : obligations
   always @(posedge clk) begin
     if (rst || !live[k] || !valid[k] || fault || invalid_commit)
       command_seen[k]<=0;
     else if (commit && (&written) && !write && !sample && !(|busy))
       command_seen[k]<=1;
     if (!$initstate) begin
       if (!live[k] || !valid[k] || !admitted[k] || fault || !started[k])
         assert(gates[6*k+:6]==0);
       if (|gates[6*k+:6]) assert(command_seen[k] && armed);
       if ($past(live[k] && !valid[k])) assert(!live[k]);
       if (live[k] && !$past(live[k])) assert(armed && !$past(armed));
       if (live[k] && sample && !fresh[k]) assert(fault && gates==0);
       if (fresh[k] && !$past(fresh[k]))
         assert($past(armed && live[k] && valid[k] && complete && commit && !invalid_commit));
     end
   end
 end endgenerate
