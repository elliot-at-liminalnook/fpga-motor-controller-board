// Compare two controllers with different read traffic. Non-write data may
// also differ. All exogenous inputs from the arithmetic and timers agree.
module isolation(input wire clk,rst,permit,safety_ok,write,commit,clear,arm,
  input wire [1:0] stop_contact,lease_ok,feedback_ok,admitted,requests,
  input wire [15:0] data,other_data,input wire [3:0] address,
  input wire [1:0] f_bad,f_checked,f_done,f_samples,f_valley,
  input wire [5:0] f_high,f_low,input wire [31:0] f_actual);
  wire [11:0] gates_a,gates_b;
  wire [1:0] live_a,live_b;
  wire fault_a,fault_b,sample_a,sample_b;
  wire [191:0] obs_a,obs_b;
  pair a(.read_trace(requests[0]),.trace_word(),.observation(obs_a),
         .sample(sample_a),.fault(fault_a),.gates(gates_a),.live(live_a),.*);
  pair b(.read_trace(requests[1]),.trace_word(),.observation(obs_b),
         .sample(sample_b),.fault(fault_b),.gates(gates_b),.live(live_b),
         .data(write ? data:other_data),.*);
  always @(posedge clk) begin
    if ($initstate) assume(rst);
    else begin
      assert(gates_a==gates_b);
      assert(fault_a==fault_b);
      assert(live_a==live_b);
      assert(sample_a==sample_b);
      cover((|gates_a) && requests==1);
    end
  end
endmodule
