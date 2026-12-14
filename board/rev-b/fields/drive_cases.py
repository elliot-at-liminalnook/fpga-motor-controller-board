"""Apply the revised fitted values to the routed power stages."""
from dataclasses import dataclass,replace
import argparse
from edge_sweep import execute,WORK,write,strong,worst_driver
from edge_deck import Pulse,Transistor,build,run,model,winding
from buck import number


def fitted(leg='AU',**kw):
    p=Pulse(leg=leg)
    if p.phase:
        def val(stem):
            s=model().parts[leg+'.'+stem+'L']
            assert s.mpn==model().parts[leg+'.'+stem+'H'].mpn and not s.dnp
            return number(s.value)
        p=replace(p,on=val('ON'),off=val('OFF'),extra_nf=round(1.e9*val('GX'),6))
    else:
        p=replace(p,dump_drive=number(model().parts[leg+'.RG'].value),amp=0.)
    return replace(p,**kw)


def series(amp=60.,geometry='eddy'):
    p=fitted(amp=amp,bus=60.3,board=geometry,width=1550.,tail=950.,step=.75,reltol=2.e-5)
    normal=replace(p,bus=50.4,power=Transistor.case('diffuse',temp=100.))
    sharp=replace(p,power=Transistor.case('sharp',factor=2.))
    fast=strong(p)
    # Tolerances applied to external R, C separately from the transistor.
    tall=replace(fast,board='eddy_tall',on=p.on*.99,off=p.off*.99,extra_nf=p.extra_nf*.95)
    weak=worst_driver(replace(p,extra_nf=p.extra_nf*1.05,on=p.on*1.01,off=p.off*1.01))
    return dict(normal=normal,half=replace(normal,amp=amp/2),sharp=sharp,fast=fast,tall=tall,
                weak=weak,old=replace(sharp,on=15.,off=15.,extra_nf=0.),
                loose=replace(tall,amp=amp*1.2,clamp=.36))


def first():
    for i,a in [('p',60.),('n',-60.)]:
        cases=series(a)
        for key,case in cases.items():
            yield i+'_'+key,replace(case,freeze=10.)
        for key in ['normal','old','sharp','tall','loose','weak']:
            yield i+'_'+key+'_full',cases[key]


def driver():
    for i,a in [('p',60.),('n',-60.)]:
        cases=series(a)
        for tag in ['normal','tall','loose','weak']:
            p=replace(cases[tag],freeze=10.)
            for name,kw in [
                    ('none',{}),('small',dict(pin_pf=5.)),('mid',dict(pin_pf=20.)),
                    ('large',dict(pin_pf=50.)),('clip',dict(pin_pf=20.,pin_clips=True)),
                    ('highR',dict(clamp=1.5)),('noClamp',dict(clamp=0.)),
                    ('noCap',dict(extra_nf=0.)),('esr',dict(extra_ohm=.01)),('fast',dict(slew=3.)),
                    ('slow',dict(slew=15.)),('soft',dict(soft_sink=.25)),
                    ('softer',dict(soft_sink=.4)),('strong',dict(soft_sink=.57))]:
                # Under diffuse recovery the coarse positive cases
                # stopped during some sink and capacitance changes.
                # Tighten time step and tolerances. Re-express Q on an
                # 8 nF integrator where the 1 nF representation failed.
                if i=='p' and tag in ('normal','weak'):
                    if name in ('small','mid','large'):
                        kw.update(step=.25,reltol=5.e-6,scale=8.)
                    elif name in ('highR','noClamp'):
                        kw.update(step=.35,reltol=1.e-5)
                if i=='n' and tag=='loose' and name=='soft':
                    kw.update(step=.35,reltol=1.e-5)
                yield f'{i}_{tag}_{name}',replace(p,**kw)


@dataclass(frozen=True)
class Omission(Pulse):
    missing:str=''


def assembly():
    for i,a in [('p',60.),('n',-60.)]:
        cases=series(a)
        for key in ['normal','sharp','tall','loose']:
            p=replace(cases[key],freeze=10.)
            for who in ('drive','idle'):
                target=p.first if who=='drive' else p.other
                yield f'{i}_{key}_{who}',Omission(**vars(p),missing=target)
            for name,kw in [('openOff',dict(off=1.e6)),('wireOff',dict(off=.05)),('oneSink',dict(off=6.8)),
                            ('slower',dict(extra_nf=0.,on=p.on*(62./51.)))]:
                yield f'{i}_{key}_{name}',replace(p,**kw)


def accuracy():
    for key in ['normal','sharp','tall','weak']:
        p=series()[key]
        for suffix,kw in [('nom',{}),('fine',dict(step=.30,reltol=5.e-6)),
                          ('trap',dict(step=.30,method='trap',reltol=5.e-6)),
                          ('scaled',dict(step=.45,reltol=1.e-5,scale=8.)),
                          ('low',dict(freeze=3.6)),('mid',dict(freeze=10.)),
                          ('high',dict(freeze=40.))]:
            yield key+'_'+suffix,replace(p,**kw)


def locations():
    """Both signs on each leg, using that leg's routed drive and bypass.

    g_nominal is a fixed current distribution. Keep the primary induced
    current model on AU and compare the same pulses before extrapolating.
    Do not relabel the strong-driver sensitivity as normal service.
    """
    from metal import LEGS
    for leg in LEGS:
        for sign,s in (('p',1.),('n',-1.)):
            for amp in (15,30,60):
                nominal=series(s*amp)['normal']
                yield f'{leg}_{sign}{amp}',replace(nominal,leg=leg,board='g_nominal')
            for key in ('sharp','loose'):
                trial=series(s*60.)[key]
                yield f'{leg}_{sign}_{key}',replace(trial,leg=leg,board='g_nominal')


def coupling():
    """Use the exact same terminals, magnetic grid and drive for the A-U pair.

    eddy includes induced redistribution and g_trial holds the sheet currents
    fixed. The strong-drive trial uses nominal heights in both simulations.
    """
    for name,case in locations():
        if name.startswith('AU_'):
            for board in ('g_trial','eddy'):
                yield f'{name}_{board}',replace(case,board=board)


def brakes():
    # Switching of the low side into the series external braking load.
    # Vary lead inductance without relying on an ideal resistor transient.
    for leg in ['D1','D2']:
        for v in (52.,60.3):
            for cable in (50.,500.,2000.,10000.):
                p=fitted(leg,bus=v,width=max(3000.,3.5*cable),tail=max(1600.,7.*cable),
                         step=min(6.,max(1.,cable/600.)),reltol=2.e-5,
                         board='eddy' if leg=='D1' else 'g_nominal')
                p=replace(p,load_nh=cable)
                for key,case in [('base',p),('low',replace(p,dump=.81,bias=1.10,drive=.6,
                    power=Transistor.case('sharp',factor=2.,shift=-.7,gain=1.15,rg=1.8,gs=.8,gd=.8,ds=.8)))]:
                    yield f'{leg}_{key}_{v}_{int(cable)}',case


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('batch',choices=('first','driver','accuracy','brakes','assembly','locations','coupling'))
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    execute('fit_'+args.batch,globals()[args.batch](),resume=args.resume)


if __name__=='__main__':
    main()
