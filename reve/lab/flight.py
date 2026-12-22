"""Does lower switching stress buy a better impact? Run the new feeder in the two-mass landing."""
from dataclasses import astuple
from . import landing as l, confinement as d
from .confinement import a,s,p,replace,np,product,argparse,check,receipt,EVIDENCE
from .records import ROOT,OUT,digest
from .area_drive import patch

INPUTS=[*l.INPUTS,l.__file__,*d.INPUTS,d.__file__,__file__,
        'docs/rev-e/FLIGHT-TEST.md',EVIDENCE/'confinement.json']
PROFILES={'same':(8,47.25),'short':(8,31.5),'long':(12,31.5),'tall':(14,27.)}
IDS=range(12800,12816)
CHANGES="""
        const uint64_t stamp=500u+50u*uint64_t(i);
        EShapeRequest goal{stamp,stamp+50u,unsigned(i+1),1u,8000u,0,60000,
                           int32_t(std::nearbyint(force*1000.))};
        int32_t output=0;
        if(!es_reference(&shape,&goal,&output))return stop(i,INVALID,1);
        force=output*.001;
        auto &path=feed::node;
        auto data=electric.next(position,speed,accel*electric.rotor.scale,force,supply,path.read());
"""
LEG=None


def library(extension=None):
    global LEG
    _,meta=a.compile_sim()
    folder=OUT/'area_drive'
    header=(ROOT/'reve/lab/leg_axis.hpp').read_text()
    main=(folder/'trade.cpp').read_text()
    name='flight' if extension is None else 'arrival'
    src=folder/(name+'.cpp')
    body=s.f.a.changed(header,
         ('#pragma once',''),
         ('#include "rotary.hpp"','#include "../../controller/transition.h"'),
         ('"landing.hpp"','"../../lab/landing.hpp"'),
         ('"../controller/stance.h"','"../../controller/stance.h"'),
         ('volts=s.bus,',''),('EFoot state{};','EFoot state{}; EShapeState shape{};'),
         ('auto data=electric.next(position,speed,accel*electric.rotor.scale,force,supply,volts);',CHANGES),
         ('volts=supply;','path.finish(i);'))
    src.write_text(main+'\n'+(extension(body) if extension else body))
    path,hardware=s.r.build(name,[src],shared=True)
    a.connect(path)
    LEG=l.connect(path)
    return dict(plant=meta,model=hardware,source=digest(src))


def direct(r):
    # Take the inverse of [[m+j,-j],[-j,f+j]] at the foot. Ignore drag,
    # active effort and relative rotation friction for this short contact.
    m=r.mass
    j=r.rotor*(r.gear/r.reach)**2
    equiv=r.foot+m*j/(m+j)
    incoming=np.sqrt(r.speed**2+2.*l.G*r.clearance)
    # Constant acceleration of both masses is g before contact. During
    # impact an otherwise unforced foot sees g-F/equiv.
    weight=equiv*l.G
    return equiv,weight+np.hypot(weight,incoming*np.sqrt(equiv*r.ground))


def impact(job,experiment=None):
    i,name,v,fraction=job
    ratio,peak=PROFILES[name]
    lot='confirmation' if experiment is None else experiment.lot
    prior=l.Loop(ceiling=peak,hold=240./ratio)
    branch=s.f
    _,stage,r,law=l.bench(branch.ENC,lot,i,'M83',ratio,v,prior,scatter=True)
    if experiment:
        stage,r,law=experiment.adapt(stage,r,law)
    if fraction:stage=replace(stage,factor_L=fraction)
    out=np.zeros(8)
    heat=np.zeros(l.N)
    block=a.MODELS['small']
    a.START(len(a.GRID),a.GRID.ctypes.data,block.ctypes.data,heat.ctypes.data,len(heat))
    cable=s.equipment('ZU4','short','low',ratio)
    meter=np.zeros(len(branch.METER))
    params=np.array(astuple(cable),dtype='f8')
    tape=np.zeros((l.N,len(branch.TRACE)))
    check(not branch.START(params.ctypes.data,len(params),l.N,len(branch.TRACE),tape.ctypes.data,
                        0,len(branch.DETAIL),tape.ctypes.data),'branch initialization')
    with patch.dict(p.c.learn.STAGES,{'G':a.profile('small')}):
        z=s.t.program(25,branch.h.explicit(replace(stage,stage='G')))
        x=p.configuration(branch.ENC,lot,i,z)
        result=l.simulate(LEG,x,z,r,law)
        limit=s.d.l.limit(x,z,40.4)
    a.END(out.ctypes.data)
    check(branch.END(meter.ctypes.data,len(meter))==0,'tape')
    m=dict(zip(branch.METER,meter,strict=True))
    w=result[3]
    n=len(w['body'])
    check(n>0 and out[0]==18*n and abs(heat.sum()-out[1])<1.e-5,'power transitions')
    check(m['error']<2.e-8*(1.+abs(m['input'])) and abs(m['active']-sum(w['link'])*l.DT)<2.e-8,
        'feeder energy')
    check(abs(m['elapsed']-n*l.DT)<1.e-9,'alignment')
    log=dict(zip(branch.TRACE,tape[:n].T,strict=True))
    check(max(abs(np.diff(np.r_[0.,w['issued']])))<8.00001,'slew')
    equiv,estimate=direct(r)
    tag=dict(device=i,profile=name,speed=v,L=fraction,coil=stage.factor_L,ratio=ratio,ceiling=peak,
             line_A=max(m['draw'],-m['reverse']),low=m['minimum'],high=m['maximum'],
             equiv_kg=equiv,instant_N=estimate,switch_J=out[1]*1.e-6,wire_J=m['wire'],cap_J=m['stored'],
             bus_J=m['input'],balance_J=m['error'],limit_rad_s=limit,early_A=d.bounds()['first'])
    rec=l.report(tag,x,z,r,law,result)
    before=np.flatnonzero(w['issued']>.00001)
    launched=int(before[0]) if len(before) else n
    rec.update(pre_N=max(w['peak_load'][:launched],default=0.),pre=int(rec['peak_frame']<launched),
         stable=int(rec['peak_A']<tag['early_A'] and tag['line_A']<36. and
             m['minimum']>=40.4 and m['maximum']<=47. and rec['peak_rad_s']<=min(384.,limit)),
         max_out=max(w['issued']),with_warning=int(bool(rec['good'])and not rec['impact']))
    rec['both']=rec['stable']*rec['good']
    rec['clear']=rec['both']*(1-rec['impact'])
    data=[]
    if (experiment.record if experiment else (i in [IDS[0],IDS[-1]] and fraction==.55)):
        for j in range(n):
            if j%10 and j>700:continue
            data.append(dict(device=i,profile=name,speed=v,frame=j,voltage=log['terminal'][j],
                feeder=log['line'][j],**{k:w[k][j]for k in 'body foot compression body_rate foot_rate peak_load measured requested issued current peak rotor_rate alarm'.split()}))
    if experiment:
        experiment.score(rec,data,w)
    return [rec],data


def report(rows):
    result=[]
    for k,group in p.cc.group(rows,['profile','speed','L']):
        def numbers(field):return np.array([r[field]for r in group])
        result.append(dict(**k,n=len(group),**{field:sum(numbers(field))for field in
            'bad good impact pre stable both clear'.split()},tripped=sum(r['peak_A']>=r['early_A']for r in group),
            maximum=max(numbers('ground')),median=np.median(numbers('ground')),peak=max(numbers('peak_A')),
            stroke=max(numbers('stroke_mm')),speed_rad_s=max(numbers('peak_rad_s')),
            residual=np.median(abs(numbers('ground')-numbers('instant_N'))/numbers('ground')),
            minimum=min(numbers('low')),highest=max(numbers('high')),lost=np.mean(numbers('copper_J')),
            switched=np.mean(numbers('switch_J'))))
    return result


def run(record=False,workers=1):
    build=library()
    jobs=list(product(IDS,PROFILES,(.6,1.2),(0.,.55)))
    rows,signals=s.a.collect(jobs,impact,workers)
    tables=p.cc.write('flight',[('cases',rows,True),('signals',signals,True),('summary',report(rows),False)],record)
    receipt('flight',INPUTS,dict(hardware=build,n=len(rows)),record,tables)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
