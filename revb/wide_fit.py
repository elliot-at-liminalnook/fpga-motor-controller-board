"""Generate a separate H resource fixture with support and retained raw diagnostics."""
from cases import ROOT,check

def render():
    text=(ROOT/'rtl/fit.sv').read_text()
    for a,b in [
        (' wire [15:0] trace_word=packet[13]?', ''' wire [15:0] first_raw;
 wire [3:0] first_address;
 wire first_overrange,first_outside;
 wire [15:0] first_status={10'd0,first_outside,first_overrange,first_address};
 wire [15:0] trace_word=packet[14]?(packet[0]?first_status:first_raw):packet[13]?'''),
        (' loaded_pair unit(',''' wide_loaded unit(.first_raw(first_raw),.first_address(first_address),
   .first_overrange(first_overrange),.first_outside(first_outside),''')]:
        check(text.count(a)==1,'fixture interface')
        text=text.replace(a,b)
    return text

if __name__=='__main__':print(render(),end='')
