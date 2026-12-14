"""Use the closed current loops at the transistor terminals in ngspice.

Apply an inductive current to the selected side. Its freewheel loop carries
the current before the command. Positive phase current tests hard turn-on
of the upper device. Negative tests the lower. The brake uses its load R,L.
"""
from dataclasses import dataclass,replace
from functools import lru_cache
from pathlib import Path
import time
import numpy as np

from device import Transistor,lifetime
from division import components
from loads import model
from loops import ROOT,LEGS,ALL,read_result,Cache,table
from winding_spice import run_spice,compact,effective


WORK=ROOT.parent/'edges'
SIDES={'H':('dc','sw'),'L':('sw','0')}


@dataclass(frozen=True)
class Pulse:
    leg:str='AU'
    amp:float=60.
    bus:float=50.4
    power:Transistor=Transistor.case()
    idle:Transistor|None=None
    board:str='eddy_fine'
    freeze:float=0.
    lead:float=200.
    source:float=.010
    on:float=15.
    off:float=15.
    dump_drive:float=39.
    drive:float=1.
    bias:float=1.
    slew:float=8.
    clamp:float=.6
    pin_pf:float=0.
    pin_clips:bool=False
    extra_nf:float=0.
    extra_ohm:float=.06
    snubber:float=2.
    sncap:float=2.2
    damping:float=.33
    bulk_r:float=22.
    bulk:float=1.
    ceramic:float=1.
    loss:float=1.
    dump:float=.90
    load_nh:float=500.
    start:float=100.
    width:float=1100.
    tail:float=1300.
    step:float=.50
    method:str='gear'
    reltol:float=1.e-5
    scale:float=1.
    soft_sink:float=0.
    backend:str='auto'

    @property
    def phase(self):
        return self.leg in LEGS

    @property
    def first(self):
        return 'H' if self.phase and self.amp>=0. else 'L'

    @property
    def other(self):
        return 'L' if self.first=='H' else 'H'

    @property
    def fall(self):
        return self.start+self.width

    @property
    def stop(self):
        return self.fall+self.tail

    def gate_components(self,side):
        """Capacitance in nF and series resistance in ohms at this gate."""
        if side not in ('H','L'):
            raise ValueError('Unknown transistor')
        return self.extra_nf,1.e8 if getattr(self,'missing','')==side else self.extra_ohm

    def verify(self):
        parts=model().parts
        assert self.backend in ['auto','klu','sparse']
        assert self.leg in ALL and self.method in ['gear','trap']
        assert self.width>3.*self.slew and min(self.start,self.tail,self.step,self.bus,self.lead,self.source)>0.
        assert min(self.drive,self.bias,self.on,self.off,self.dump_drive,self.load_nh,self.dump)>0
        assert self.clamp>=0. and self.soft_sink>=0. and self.pin_pf>=0.
        if self.pin_clips or self.pin_pf:
            assert self.phase
        def part(tag):
            return parts[self.leg+'.'+tag]
        if self.phase:
            assert self.amp
            for s in 'HL':
                assert part('Q'+s).mpn=='IPT067N20NM6ATMA1'
                assert part('DRV'+s).mpn=='UCC21750DWR' and part('GS'+s).value=='10K'
                assert part('GX'+s).mpn=='CC0603JRNPO9BN332'
                assert part('ON'+s).value=='51R' and part('OFF'+s).value=='3R3'
        else:
            assert self.amp==0.
            assert part('DRV').mpn=='2EDN8534FXTMA1' and part('RG').value=='39R'
            assert part('Q').mpn==part('CLAMP').mpn=='IPT067N20NM6ATMA1'
        return self


@lru_cache(32)
def field(tag,leg,sha,freeze):
    table=read_result(ROOT/tag,leg,sha)
    assert table['drive_bypass'] is not None
    if freeze:
        return effective(table,freeze)
    if 'eddy' in table:
        return compact(table)
    return table


def winding(p):
    raw=field(p.board,p.leg,Cache().header['sha256'],p.freeze)
    if p.extra_nf or not raw.get('gate_caps'):
        return raw
    assert raw['names'][-2:]==['GXH','GXL']
    # Remove open ports after reduction so the capacitor-off comparison
    # has exactly the same current geometry for every other port.
    core=dict(raw,names=raw['names'][:-2],gate_caps=None)
    for key in ['R_mOhm','L_nH']:
        core[key]=raw[key][:-2,:-2]
    if 'eddy' in raw:
        core['eddy']=dict(raw['eddy'],mutual=raw['eddy']['mutual'][:,:-2])
    return core


def reservoirs(p,ports,endpoints):
    names=ports[:9 if p.phase else 3]
    c,r=components(p.leg,names,p.bus,esr=p.loss,factor=p.ceramic,bulk=p.bulk,bulk_R=p.bulk_r,
                   damping_ohm=p.damping,snubber_ohm=p.snubber,snubber_nF=p.sncap)
    result=[]
    for tag,cap,series in zip(names,c,r):
        upper,lower=SIDES[tag[-1]] if tag.startswith('SN') else ('dc','0')
        out='cb'+tag
        endpoints[tag]=(lower,out)
        result.append(f'Rc{tag} {out} ct{tag} {max(series*.001,1.e-7):.13g}')
        # Translate the capacitor voltage by a constant. This keeps dV/dt
        # identical but avoids cancellation on the 100 uF reservoirs when
        # the first integration steps are very small. Read the full voltage
        # between the physical terminals, including the constant offset.
        if not tag.startswith('SN') or tag[-1]==p.first:
            result.append(f'Voff{tag} {upper} off{tag} {p.bus}')
            upper='off'+tag
        result.append(f'Cc{tag} ct{tag} {upper} {cap:.13g}n')
    return result,c,r


def gate(p,tag,src,ends):
    node='pad'+tag
    if not p.phase and tag=='H':
        return [],src
    current=tag==p.first
    # One shared resistor for the brake. There is no shared package
    # resistance at the two separate phase driver outputs.
    out=node if p.phase else 'brakeout'
    high=(15.275 if tag=='H' else 15.39) if p.phase else 12.
    bias=high*p.bias
    rup,rdn=(2.50,.30) if p.phase else (.80,.60)
    cards=[f'Vbias{tag} b{tag} {src} {bias:.12g}',f'Rgs{tag} {node} {src} 10k']
    if not p.phase:
        cards.append(f'Rgb {out} {node} {p.dump_drive}')
    for mode,ref,res in [('ON',f'b{tag}',rup*p.drive),('OFF',src,rdn*p.drive),('CL',src,p.clamp)]:
        if mode=='CL' and not p.phase:
            continue
        name=mode+(tag if p.phase else '')
        a='u'+name
        ends[name]=(a,out)
        external=(p.on if mode=='ON' else p.off) if mode!='CL' and p.phase else 0.
        # A ramp of output conductance, with a prescribed transition.
        # The idle clamp is active before this event. For the commanded
        # device the pull-down alone discharges the gate. No extra
        # credit for its eventual clamp or a supply protection diode.
        enabled='curve(v(cmd))' if mode=='ON' else '(1-curve(v(cmd)))'
        if not current:
            enabled='0' if mode=='ON' else '1'
        if mode=='CL' and (current or not p.clamp):
            enabled='0'
        # Optionally resolve an assumed output pin capacitance and
        # current returns beyond the supply rails. Neither is guaranteed
        # by the data sheet. Keep the package inductance in its own port.
        if p.pin_pf or p.pin_clips:
            if external:
                term='pin'+name
                cards.append(f'Rout{name} {term} {a} {external:.12g}')
                a,external=term,0.
            if p.pin_pf:
                cards.append(f'Cout{name} {a} {src} {p.pin_pf:.12g}p')
            if p.pin_clips:
                # An assumed 0.6 V onset, 0.3 ohm path each way.
                for suffix,pin,ret in [('P',a,'b'+tag),('N',src,a)]:
                    cards.append(f'Bclip{suffix}{name} {pin} {ret} I=max(0,v({pin},{ret})-.6)/.3')
        base=f'v({ref},{a})'
        if current and mode=='OFF' and p.soft_sink:
            amp=p.soft_sink
            flow=f'{amp}*tanh({base}/{(external+res)*amp})'
        else:
            flow=f'{base}/{max(1.e-6,external+res):.12g}'
        cards.append(f'Bo{name} {ref} {a} I=({enabled})*({flow})+1.e-7*{base}')
    return cards,node


def mosfet(d,tag,dr,pad,src,scale):
    # The two MOSFETs may have independent parameter sweeps.
    lines=[*d.functions(),*d.cards(tag,dr,pad,src,scale)]
    for alias in ('db','positive','saturate','slope','channel','qgd','qds'):
        lines=[line.replace(alias,alias+tag) for line in lines]
    return lines


def build(p):
    from winding_spice import copper
    p.verify()
    net=winding(p)
    ports=net['names']
    ends={}
    start,fall=p.start,p.fall
    deck=[f'Routed {p.leg} {p.bus} V {p.amp} A, {p.board}, hold',
          f'* PCB {net["PCB"]}',f'Vfeed vbat 0 {p.bus}',f'Rfeed vbat vin {p.source}',f'Lfeed vin dc {p.lead}n',
          '.func curve(z) {z*z*(3-2*z)}',
          f'Bcmd cmd 0 V=.5*(tanh((time-{start+p.slew*.5}n)/{p.slew*.42}n)'
          f'-tanh((time-{fall+p.slew*.5}n)/{p.slew*.42}n))']
    if p.phase:
        # Equivalent freewheeling paths for a motor with matching return
        # connection. No pre-existing current in the remote battery lead.
        deck.append(f'Iphase sw {"0" if p.amp>0 else "dc"} {p.amp}')
    else:
        deck.extend([f'Rdump dc lead {p.dump}',f'Ldump lead sw {p.load_nh}n'])
    items,cap,res=reservoirs(p,ports,ends)
    deck+=items
    vec={'dc':'v(dc)','sw':'v(sw)','feed':'i(Lfeed)','cmd':'v(cmd)'}
    if not p.phase:
        vec['dump']='i(Ldump)'
    for tag,(dr,src) in SIDES.items():
        dev=p.power if tag==p.first or p.idle is None else p.idle
        drive,pad=gate(p,tag,src,ends)
        deck+=drive+mosfet(dev,tag,dr,pad,src,p.scale)
        for name,v in [('v',f'v({dr},{src})'),('pad',f'v({pad},{src})' if pad!=src else 'v(cmd)'),
                       ('gate',f'v(g{tag},{src})'),('channel',f'i(Vch{tag})'),
                       ('diode',f'i(Vdio{tag})'),('fet',f'i(Vdr{tag})')]:
            if name=='pad' and pad==src:
                continue
            vec[tag+name]=v.replace(',0)',')')
    if p.extra_nf:
        assert p.phase and net.get('gate_caps') and p.extra_nf>0 and p.extra_ohm>0.
        for tag,(dr,src) in SIDES.items():
            capacitance,resistance=p.gate_components(tag)
            assert capacitance>0. and resistance>0.
            ends['GX'+tag]=('gx'+tag,'pad'+tag)
            deck.extend([f'Cgx{tag} {src} gxr{tag} {capacitance}n',
                         f'Rgx{tag} gxr{tag} gx{tag} {resistance}'])
            vec['vGX'+tag]=f'v(gxr{tag},{src})'.replace(',0)',')')
    deck+=copper(net,ends)
    for i,port in enumerate(ports):
        vec['i'+port]=f'i(Vw{i})'
        if i<len(cap):
            top=SIDES[port[-1]][0] if port.startswith('SN') else 'dc'
            vec['v'+port]=f'v({top},ct{port})'
    for tag,(dr,src) in SIDES.items():
        if p.phase:
            for name in ['ON','OFF','CL']:
                vec['out'+name+tag]=f'v(u{name}{tag},{src})'.replace(',0)',')')
    deck+=[f'.options method={p.method} maxord=2 itl4=250 reltol={p.reltol} abstol=1e-9 vntol=1e-7',
           f'.tran {p.step}n {p.stop}n 0 {p.step}n',
           '.control','set noaskquit','set wr_singlescale','set numdgt=13','run',
           'wrdata wave.dat '+' '.join(vec.values()),'quit','.endc','.end','']
    return '\n'.join(deck),vec,cap,res


def attempts(p):
    """Retry only timestep failures. Keep equations and all tolerances fixed."""
    if p.backend!='auto':
        yield p.backend,p.step
    else:
        for factor in (1,2,4):
            for backend in ('sparse','klu'):
                yield backend,p.step/factor


def solve_deck(deck,p,backend,step):
    if (backend,step) not in attempts(p):
        raise ValueError('Unrequested solver or timestep')
    original=f'.tran {p.step}n {p.stop}n 0 {p.step}n'
    if deck.count(original)!=1 or deck.count('.options method=')!=1:
        raise ValueError('Unexpected analysis directive')
    text=deck.replace(original,f'.tran {step}n {p.stop}n 0 {step}n')
    return text.replace('.options method=', '.options klu method=') if backend=='klu' else text


def run(p,path):
    t=time.monotonic()
    deck,vec,c,r=build(p)
    failures=[]
    for backend,step in attempts(p):
        text=solve_deck(deck,p,backend,step)
        try:
            raw=run_spice(text,path)
            break
        except RuntimeError as e:
            if 'timestep too small' not in str(e).lower() or p.backend!='auto':
                raise
            failures.append(str(e))
            tag=f'failed-{backend}-{step:g}ns'
            (Path(path)/(tag+'.cir')).write_text(text)
            (Path(path)/(tag+'.log')).write_bytes((Path(path)/'run.log').read_bytes())
    else:
        raise RuntimeError('All timestep attempts failed. '+' '.join(failures))
    wave=dict(zip(['t',*vec],raw.T,strict=True))
    wave['t']*=1.e9
    assert abs(wave['t'][-1]-p.stop)<1.e-5
    wave['backend']=backend
    wave['retries']=len(failures)
    wave['step_ns']=step
    wave['runtime']=time.monotonic()-t
    wave['r_mOhm']=r
    wave['c_nF']=c
    return wave
