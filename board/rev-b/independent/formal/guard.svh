 // Synchronous command inputs. The direct permission can change on any sample.
 always @(posedge clk) begin
   if ($initstate) assume(rst);
   else begin
     if (rst || !session || !permit || !lease_ok || !torque_ok || trip)
       assert(!motion_allowed && !release_request);
     if (motion_allowed) assert(release_request && opened && armed);
     if (release_request) assert(pending && armed && observed && age<LAST_SAMPLE);
     if (stale || late || (sample && (!coherent || (released && applied))))
       assert(!release_request);
     if ($past(session && !rst && (trip || !permit || !lease_ok || !torque_ok ||
         stale || late || (sample && (replay || bad_time || !coherent || contradiction)))))
       assert(trip && !motion_allowed && !release_request);
     if ($past(rst || !session)) assert(!motion_allowed && !release_request);
     if (opened && !$past(opened))
       assert($past(pending && sample && request && released && !applied && coherent));
     if (pending && !$past(pending))
       assert($past(prepared && !previous && request && applied && !released && sample));
     cover(motion_allowed);
     cover(trip && $past(motion_allowed));
   end
 end
