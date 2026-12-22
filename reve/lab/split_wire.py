"""Use the original automatic pin assignment to time the two independent bus clocks."""
import argparse
import csv
from . import split_fit as s,pace_verify as v
from .pace_verify import w,f,OUT,EVIDENCE,check,digest,cc,json,receipt

INPUTS=[*s.INPUTS,s.__file__,v.__file__,*w.INPUTS,EVIDENCE/'split-fit.csv',
        EVIDENCE/'split_fit.json',__file__]


def aux(raw,row):
    delays=raw['detailed_net_timings']
    def delay(label):
        arrival=[u['delay'][-1] for edge in delays if edge['event'].startswith('posedge clk')
            for u in edge['endpoints'] if u['cell']==label+'$sb_io' and u['event']=='<async>']
        check(arrival,label)
        return round(max(arrival),4)
    # The commissioning-only input "reference" is structurally present
    # but can merge into a LUT. Do not claim a separately traced path.
    check(any(v['event']=='<async>' and v['driver']=='incoming$sb_io'for v in delays),'incoming')
    a=v.wires(raw,row)
    return dict(**a,selected_ns=delay('selected_n'),clock_ns=delay('shift_clock'))


def check_ports(p,quote):
    # The renewal port selects, then rises 2 internal periods later,
    # captures 3 after select / the transfer edge and deasserts select
    # one tick after the last falling edge. Give no credit for the two
    # extra clocks since the final rising edge in the release comparison.
    t=w.FULL/1.0001
    k,access,data,hold,setup,release=quote
    select=p['selected_ns'];clock=p['clock_ns'];incoming=p['input_ns']
    margins=[3*t-select-access-incoming-w.ROUND,3*t-clock-data-incoming-w.ROUND,
             2*t-select-setup-w.ROUND,t-clock-release-w.ROUND]
    return dict(source=k,first_ns=round(margins[0],3),bit_ns=round(margins[1],3),
        select_ns=round(margins[2],3),release_ns=round(margins[3],3),
        external_hold_ns=hold,setup=int(min(margins)>0),verified_hold=0)


def scan():
    path=OUT/'route/split/ice40'
    tag=json.loads((EVIDENCE/'split_fit.json').read_text())['results']['routes']['up5k']
    check(digest(path/'map.json')==tag['settings']['builds']['ice40']['mapped'],'map changed')
    with (EVIDENCE/'split-fit.csv').open()as fp:
        targets=[u for u in csv.DictReader(fp)if u['chip']=='up5k']
    ro=f.pn.packages()
    with f.patch.object(f.up,'WORK',OUT):
        for r in targets:
            seed=int(r['seed'])
            route=json.loads((path/f'report-up5k-{seed}.json').read_text())
            check(abs(next(iter(route['fmax'].values()))['achieved']-
                         float(r['achieved_MHz']))<.0001,'wrong placement')
            raw=w.reroute(path,ro,seed,route)
            p=aux(raw,r)
            for quote in w.SLAVES:
                with f.patch.object(w,'FULL',w.FULL/1.0001):
                    reports=w.acquisition(quote,(p['ss_n_ns'],p['sclk_ns']),p['input_ns'],2)
                for role,info in [('sensor',reports),('command',check_ports(p,quote))]:
                    yield dict(seed=seed,port=role,**p,**info)


def run(record=False):
    data=list(scan())
    files=cc.write('split',[('wire',data,False)],record)
    receipt('split_wire',INPUTS,dict(oscillator_ppm=100,round_ns=w.ROUND,quotes=w.SLAVES),
            record,files)
    print(len(data),'estimates',sum(x['setup']for x in data),'positive')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
