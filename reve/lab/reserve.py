"""Margins in the DC branch decision path with imperfect references and loss of auxiliary power."""
from itertools import product
import argparse
import csv
import gzip
import math
from . import coast_compare as cc
from .records import EVIDENCE,receipt,check

INPUTS=[__file__,cc.__file__,EVIDENCE/'weight.json',EVIDENCE/'weight-jobs.csv.gz',
        EVIDENCE/'island.json',EVIDENCE/'island-options.csv',
        *(EVIDENCE/(k+'-sources.json') for k in ('branch','island','polarity'))]


def threshold(volts,upper,lower,load):
    """Nominal 25 mV/A, user input is S*I/2.5, finite input loads the bottom leg."""
    return 100.*volts/(1+upper/lower+upper/load)


def windows():
    with gzip.open(EVIDENCE/'weight-jobs.csv.gz','rt')as f:
        sample=[r for r in csv.DictReader(f)if r['fresh']=='1']
    with (EVIDENCE/'island-options.csv').open()as f:
        data=[float(r['busy_ns']) for r in csv.DictReader(f)if r['tag'] in ('design','corner','corner_early')
               and r['case']!='ordinary' and r['completed']=='1']
    dwell=max(data)
    for name,v,err,top,bottom,res in [('rail',5.,.05,1150.,100.,.01),
            ('precision',2.5,.005,1050.,200.,.001),('economy',2.5,.005,1050.,200.,.01),
            ('highZ',2.5,.005,10500.,2000.,.001)]:
        for loading,interference in product((60000.,120000.,240000.),(0.,.002,.010)):
            low=(threshold(v*(1-err),top*(1+res),bottom*(1-res),loading)-100*interference)*.90
            high=(threshold(v*(1+err),top*(1-res),bottom*(1+res),loading)+100*interference)*1.1
            for mode in (-2,-1,25,50):
                peaks=[float(r['cable']) for r in sample if int(r['mode'])==mode]
                for extra in (0,200,1000):
                    ns=250+200+extra+100
                    start=high*1.2+42*ns*.001/1.812
                    peak=start+42*dwell*.001/1.812
                    check(0.<low<high<60 and len(peaks)==264,'trip budget')
                    yield dict(reference=name,loading=loading,interference_V=interference,
                      mode=mode,max_A=max(peaks),early_A=low,margin_A=low-max(peaks),
                      crossings=sum(q>=low for q in peaks),late_A=high,qualified_step_A=high*1.2,
                      logic_ns=extra+200,pre_ns=ns,start_A=start,gate_ns=dwell,
                      cable_A=peak,before_100ns=(100.-high*1.2)*1.812*1000/42-ns-dwell)


def lifetime(C_uF,I_mA,initial,stop,back_ohm):
    """Time under simultaneous constant loads and discharge into a failed, grounded rail."""
    check(C_uF>0 and I_mA>0 and initial>=stop>0 and back_ohm>0,'rail conditions')
    if math.isinf(back_ohm):
        return C_uF*(initial-stop)*1000/I_mA
    extra=I_mA*.001*back_ohm
    return C_uF*back_ohm*math.log1p((initial-stop)/(stop+extra))


def hold():
    # Start at the latest assumed early warning. The second point is a
    # design reserve. Neither trip levels nor loads have been qualified.
    for node,start,end,cap,load in [
            ('observer',4.5,3.,1.,30.),('output',11.,10.,10.,6.),
            ('observation_floor',4.5,4.,1.,30.),('driver_only',11.,9.5,1.,6.)]:
        for derating,overload,path,warning in product((1.,.5,.2),(1.,3.),(math.inf,10.,.1),(0.,2.,10.)):
            value=lifetime(cap*derating,load*overload,start,end,path)
            use=warning+.2+.1+1. # µs independent logic, transfer, stored 1 µs gate budget
            yield dict(side=node,initial_V=start,end_V=end,C_uF=cap*derating,load_mA=load*overload,
               path_ohm='blocked' if math.isinf(path) else path,supervision_us=warning,
               required_us=use,hold_us=value,slack_us=value-use,within=int(value>=use))


def run(record=False):
    panel=list(windows())
    power=list(hold())
    files=cc.write('reserve',[('windows',panel,False),('times',power,False)],record)
    receipt('reserve',INPUTS,dict(screen=len(panel),hold=len(power)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
