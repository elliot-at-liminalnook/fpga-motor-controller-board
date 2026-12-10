create_clock -name clk50 -period 20 -waveform {0 10} [get_ports {clk50}]
create_clock -name clk36 -period 27.777 -waveform {0 13.888} [get_nets {clk36}]
