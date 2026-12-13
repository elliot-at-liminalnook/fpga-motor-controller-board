 always @(posedge clk) begin
   if ($initstate) assume(rst);
   else begin
     if (erase) begin
       assert(clear && inhibited && !hit && ready && (!latched || frozen));
       assert($past(!rst && !clear && inhibited && !hit && ready && (!latched || frozen)));
     end
     if ($past(latched && !rst && !erase)) begin
       assert(first_code==$past(first_code));
       assert(first_time==$past(first_time));
     end
     if ($past(!latched && hit && !rst)) begin
       assert(first_code==$past(cause));
       assert(first_time==$past(stamp));
     end
     if ($past(frozen && !rst && !erase)) assert(frozen);
     cover(first_code!=0 && clear && !inhibited && !erase);
   end
 end
