"""Build isolated control variants while preserving the reference source and results."""
from dataclasses import dataclass
from . import model
from .held import HERE,HDL,WORK,digest,need,data_hash

APERTURE=HERE/'rtl/period.sv'
NODE=HERE/'rtl/node.sv'
PAIR=HDL[0]


def unique(body,old,new):
    need(body.count(old)==1,'No unique match for '+old)
    return body.replace(old,new)


def scratch(src,body):
    if src.read_text()==body:
        return src
    folder=WORK/'variants'/data_hash(body.encode())[:18]
    folder.mkdir(parents=True,exist_ok=True)
    p=folder/src.name
    if not p.is_file():
        p.write_text(body)
    need(digest(p)==data_hash(body.encode()),'Source collision')
    return p


@dataclass(frozen=True)
class Drive:
    name:str
    average:bool=False
    sample:int=900
    align:bool=False


def generate(spec):
    need(spec.sample in (900,1680),'Unchecked schedule')
    phase=spec.sample
    node=NODE.read_text()
    pair=PAIR.read_text()
    extra=[]
    if spec.average:
        node=unique(node,'current_stream receive(',f"period_current receive(.mark(phase=={phase-48}),")
        node=unique(node,'.filtered(),.ready(reading[i])','.cadence(),.result(),.ready(reading[i])')
        extra.append(APERTURE)
    if phase!=900:
        node=unique(node,'finished near tick 966',f'finished near tick {phase+66}')
        for shift in (-24,-23,-14,-13):
            node=unique(node,str(900+shift),str(phase+shift))
        node=unique(node,"phase[3:0]-4'd13",f"phase[3:0]-4'd{(phase-23)%16}")
        node=unique(node,'controller(\n        .clk(clk)',f'controller(\n        .tick(phase=={phase}),.clk(clk)')
        pair=unique(pair,'input wire clk, rst, permit','input wire tick, clk, rst, permit')
        pair=unique(pair,'assign sample=samples[0];','assign sample=tick;')
    if spec.align:
        need(spec.average and phase>=1015,'Same-period angle requires later closing time')
        # Group centre 482.5 captures behind the mark, plus one in flight.
        # The rotor counter already sees a short synchronization delay.
        stamp=phase-48-965
        node=unique(node,'reg [15:0] captured[0:9];',
                    f"""reg [15:0] captured[0:9];
    reg [15:0] aligned_theta[0:1];
    always @(posedge clk)
        if(phase=={stamp}) begin
            aligned_theta[0]<=theta[0];
            aligned_theta[1]<=theta[1];
        end""")
        node=unique(node,'captured[5*m+3]<=theta[m]','captured[5*m+3]<=aligned_theta[m]')
    changed={NODE:scratch(NODE,node),PAIR:scratch(PAIR,pair)}
    return (*tuple(changed.get(p,p) for p in model.RTL),*extra)


SHORT=Drive('short')
FULL=Drive('full',True)
SHORT_LATE=Drive('short_late',False,1680)
LATE=Drive('full_late',True,1680)
ALIGNED=Drive('aligned',True,1680,True)
