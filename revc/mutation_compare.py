"""Prove pin equivalence of surviving MCY paths after three sampled reset edges."""
from . import formal_run as s
from .held import HERE,need,digest
from .variants import unique


def observer(folder,ids):
    # Use the exact split graph consumed by Verilator. Constant selectors
    # are pins, not modifications of the logic or clock synchronizer.
    mapped=unique((folder/'bits.v').read_text(),'module repeat_clock(','module altered_clock(')
    reference=(HERE/'rtl/repeat_clock.sv').read_text()
    body=[mapped,reference,'''module eq_clock(input wire clk,reset,pin);
    reg [2:0] history=0;
    wire forced=reset || !history[2];
    wire original;
    always @(posedge clk)history<={history[1:0],1'b1};
    repeat_clock core(clk,forced,pin,original);''']
    for selector in ids:
        need(0<=selector<=256,'Selector range')
        body.append(f"""    wire changed_{selector};
    altered_clock check_{selector}(clk,forced,pin,changed_{selector},10'd{selector});
    always @(posedge clk)if(history[2])assert(original==changed_{selector});""")
    body.append('endmodule')
    return '\n'.join(body)+'\n'


def prove(folder,rows):
    survivors=[0]+[int(r['selector']) for r in rows if r['status'] in ('ORIGINAL','SURVIVED')]
    negative,=[int(r['selector']) for r in rows if r['status']=='HAZARD'
                and ' -wire qualified ' in r['operation'] and '-mode const1 ' in r['operation']]
    proofs=[]
    with s.suite() as context:
        proofs.append(s.run_case(context,s.Check('forced_on',observer(folder,[negative]),
                                     'eq_clock','bmc',8,'FAIL'),folder))
        # Fold the constant selectors during elaboration. No assumption
        # on external inputs or reset timing after initial qualification.
        for k in range(0,len(survivors),7):
            selected=survivors[k:k+7]
            row=s.run_case(context,s.Check(f'compare_{k}',observer(folder,selected),
                                    'eq_clock','prove'),folder)
            proofs.append(dict(selectors=selected,**row))
        return dict(engine=context[2],negative=negative,after_reset=survivors,
                    proof_inputs=digest(HERE/'mutation_compare.py'),proofs=proofs)
