"""Separate state proofs, pin-path checks and a new sender schedule budget."""
import argparse
import csv
from . import link_pins as w
from . import pacing as a
from .monitor_proof import f,FORM,Check,change
from .pacing import cc,EVIDENCE,OUT,check,digest,receipt,json

INPUTS=[*w.INPUTS,*a.INPUTS,a.__file__,__file__,FORM/'absolute.svh',FORM/'pace.svh',
        'reve/lab/monitor_proof.py',EVIDENCE/'pacing-fit.csv',EVIDENCE/'pacing_fit.json']


def proof():
    logic=f.plant(['pace.sv'])
    for top,test in [('e_pace','pace'),('e_deadline','absolute')]:
        sep=logic.index('endmodule',logic.index('module '+top))
        code=logic[:sep]+(FORM/(test+'.svh')).read_text()+'\n'+logic[sep:]
        if test=='absolute':
            variant=change(code,"remain-1'b1","remain-1'b0")
        else:
            variant=change(code,'add && tick==390','add && tick==389')
        yield Check('bad_'+test,variant,top,'bmc',7,'FAIL')
        yield Check(test,code,top,'prove',6,'PASS','smtbmc z3')


def wires(raw,row):
    # Eligibility can have only async-origin paths in these maps.
    # Evaluate the serial outputs themselves. Keep the global maximum
    # input allowance, including all asynchronous launches to registers.
    edges=raw['detailed_net_timings']
    def outgoing(label):
        delays=[p['delay'][-1]for e in edges if e['event'].startswith('posedge clk')
                for p in e['endpoints'] if p['cell']==label+'$sb_io' and p['event']=='<async>']
        check(delays and min(delays)>0.,label)
        return round(max(delays),4)
    for label in ('watching','driving'):
        check(any(v['event']=='<async>' and v['driver']==label+'$sb_io' for v in edges),label)
    ingress=max(p['delay'][-1]for v in edges if v['event']=='<async>'
                for p in v['endpoints'] if p['event'].startswith('posedge clk'))
    return dict(ss_n_ns=outgoing('ss_n'),sclk_ns=outgoing('sclk'),
                input_ns=max(float(row['pin_reg_ns']),round(ingress,4)))


def routes():
    where=OUT/'route/paced/ice40'
    expected=json.loads((EVIDENCE/'pacing_fit.json').read_text())['results']['data']['up5k']
    check(digest(where/'map.json')==expected['settings']['builds']['ice40']['mapped'],'map drift')
    with (EVIDENCE/'pacing-fit.csv').open() as fp:
        base=[u for u in csv.DictReader(fp)if u['chip']=='up5k']
    ro=f.pn.packages()
    with f.patch.object(f.up,'WORK',OUT):
        for row in base:
            seed=int(row['seed'])
            reference=json.loads((where/f'report-up5k-{seed}.json').read_text())
            check(abs(next(iter(reference['fmax'].values()))['achieved']-
                      float(row['achieved_MHz']))<.0001,'report drift')
            ports=wires(w.reroute(where,ro,seed,reference),row)
            # Include the +100 ppm fast observer corner with earlier transmitter bounds.
            with f.patch.object(w,'FULL',w.FULL/1.0001):
                for quote in w.SLAVES:
                    info=w.acquisition(quote,(ports['ss_n_ns'],ports['sclk_ns']),ports['input_ns'],2)
                    print(seed,info,flush=True)
                    yield dict(seed=seed,**info,**ports)


def run(record=False):
    pins=list(routes())
    steps,resources=f.proof(list(proof()),'observer')
    result=cc.write('pace_verify',[('pins',pins,False),('proof',steps,False)],record)
    receipt('pace_verify',INPUTS,dict(resources=resources,quotes=w.SLAVES,
                   allowance=w.ROUND,fast_ppm=100),record,result)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
