"""Exercise the logic needed by two motors. No PCB assignment or bitstream."""
from dataclasses import dataclass,asdict
import argparse
import json
import re
from . import ranges,drive,placement,witness,pulses
from .formal_run import suite
from .variants import unique,scratch
from .held import EVIDENCE,HDL,HERE,WORK,need,canonical,digest,data_hash
from .upstream import isolate
from .baseline import save,tab,rounded

RACK=HERE/'rtl/compute.sv'
FREQ=36
ROOT=WORK/'compute'
ECP=['--25k','--package','CABGA256','--speed','6','--lpf-allow-unconstrained']
SITES=HERE/'reference/held-locations.cst.txt'
GW=['--device','GW5A-LV25MG121NC1/I0','--vopt','family=GW5A-25A']


def quick_limit(text):
    # 32,767 is odd. At a magnitude of 655,350 the tie rounds to
    # 32,768 and must trip. Preserve the slow conversion for any input
    # that also consumes the signed sample. The period receiver does not.
    return unique(text,"assign excess = complete && rounded > 23'd32767;",
                  "assign excess = complete && (filtered<=22'd393226 || filtered>=22'd1703926);")


SCALE=HERE/'rtl/scale3.sv'
FIFTH=HERE/'rtl/scale5.sv'
DIGITS={3:SCALE,5:FIFTH}


def quick_scale(text,rate=3):
    need(rate in DIGITS,'Unsupported carrier')
    part=unique(text,'        assign command[j]=total/MULT;',f"""        wire [2:0] remainder;
        scale{rate} scale(.total(total[9:0]),.quotient(command[j]),.residue(remainder));""")
    return unique(part,'residual<=total%MULT;', 'residual<=remainder;')


def combined(spec):
    files=list(pulses.design(spec))
    for j,path in enumerate(files):
        if path.name not in ('node.sv','machine.sv'):continue
        anchor='input wire trial_gear_ten,'
        src=unique(path.read_text(),anchor,anchor+'\n    '+witness.PINS)
        if path.name=='machine.sv':
            anchor='.trial_gear_ten(trial_gear_ten),'
            src=unique(src,anchor,anchor+witness.LINK)
        else:
            anchor='assign feedback_ok[i]=!pulse_bad[i] && q_ok && out_ok && (&reading[i*3+:3]);'
            check=unique(witness.CONNECT,'&& q_ok','&& !pulse_bad[i] && q_ok')
            src=unique(src,anchor,check)
        files[j]=scratch(path,src)
    return (*files,witness.GUARD)


@dataclass(frozen=True)
class Design:
    version:str='complete'
    device:str='ecp5'
    rate:int=3
    quick:bool=False
    scale:bool=False

    @property
    def label(self):return self.device+'-'+self.version+'-'+str(self.rate)+('-quick' if self.quick else '')+('-digits' if self.scale else '')
    @property
    def folder(self):return ROOT/self.label
    @property
    def gw(self):return self.device=='gw5a'
    @property
    def tool(self):return placement.TOOL.replace('ice40','himbaechel' if self.gw else 'ecp5')

    def source(self):
        need(self.version in ('core','motion','complete') and self.device in ('gw5a','ecp5')
             and self.rate in (2,3,5),'Invalid placement')
        spec=drive.Power('mapping',self.rate)
        gen={'core':ranges.variant,'motion':pulses.design,'complete':combined}[self.version]
        paths=[p for p in gen(spec) if p.name!='machine.sv']
        sources={p.name:p.read_text() for p in paths}
        need(len(paths)==len(sources),'Overlapping filenames')
        node=sources['node.sv']
        ports='input wire [8:0] trace_lookup, output wire [15:0] trace_data,'
        node=unique(node,'input wire trial_gear_ten,','input wire trial_gear_ten, '+ports)
        # Retain a full 256 entry diagnostic history. The original
        # simulation leaves the read endpoint disconnected.
        node=unique(node,'.data(captured[address]),',
            ".data(writing ? captured[address] : {7'd0,trace_lookup}),")
        node=unique(node,".read_trace(1'b0),.trace_word(),",".read_trace(!writing),.trace_word(trace_data),")
        sources['node.sv']=node
        if self.quick:sources['acquisition.sv']=quick_limit(sources['acquisition.sv'])
        if self.scale:
            sources['frame_pwm.sv']=quick_scale(sources['frame_pwm.sv'],self.rate)
            scale=DIGITS[self.rate]
            sources[scale.name]=scale.read_text()
        rack=RACK.read_text()
        if self.gw:
            # The placement tool requires named I/O sites. Inject the test
            # words as two synchronous bytes to stay within the 65 sites
            # known to be accessible on the prior controller module.
            rack=unique(rack,'input wire [15:0] din,','input wire [7:0] octet,')
            rack=unique(rack,'    reg [1:0] fire;',"""    reg [7:0] upper;
    always @(posedge clk) upper<=octet;
    wire [15:0] din={upper,octet};
    reg [1:0] fire;""")
        sources[RACK.name]=rack
        return sources

    def command(self,names):
        defines=('-DMUL_DSP_GOWIN ' if self.gw else '')
        if self.version!='core':defines+='-DPULSES '
        if self.version=='complete':defines+='-DBACKUP '
        tech='synth_gowin -family gw5a -nolutram' if self.gw else 'synth_ecp5'
        return ('read_verilog -sv '+defines+' '.join(names)+'; '+tech+
                ' -top compute -json map.json; check -assert')

    def synth(self):
        wd=self.folder
        wd.mkdir(parents=True,exist_ok=True)
        src=self.source()
        for name,text in src.items():(wd/name).write_text(text)
        (wd/'sin1024.hex').write_bytes(HDL[-1].read_bytes())
        command=self.command(src.keys())
        (wd/'map.json').unlink(missing_ok=True)
        with suite() as (mnt,env,info):
            runtime=[p for p in info['packages'] if p['name'] in ('yosys','abc')]
            y=isolate(['yosys','-Q','-T','-p',command],wd,mnt,env=env,timeout=300)
            (wd/'synth.log').write_text(y.stdout+y.stderr)
        return dict(design=asdict(self),json=digest(wd/'map.json'),command=command,
                    sources={name:digest(wd/name) for name in [*src,HDL[-1].name]},tools=runtime)

    def locations(self):
        ports=json.loads((self.folder/'map.json').read_text())['modules']['compute']['ports']
        names=[]
        for key,port in ports.items():
            n=len(port['bits'])
            names+=[key] if n==1 else [f'{key}[{b}]' for b in range(n)]
        sites=re.findall(r'^IO_LOC "[^"]+" ([A-L][0-9]+);',SITES.read_text(),re.M)
        need(len(set(sites))==65 and len(names)==62 and sites[0]=='E2','Site supply')
        names.remove('clk')
        labels=['clk']+sorted(names)
        return '// Artificial timing fixture only. Not a pinout. Never program.\n'+''.join(
            f'IO_LOC "{n}" {s};\n' for n,s in zip(labels,sites[:len(labels)],strict=True))

    def route(self,seed):
        wd=self.folder
        report=wd/f'report-{seed}.json'
        report.unlink(missing_ok=True)
        args=[self.tool,'--json','map.json',*(GW if self.gw else ECP),'--freq',str(FREQ),
              '--threads','1','--seed',str(seed),'--timing-allow-fail','--detailed-timing-report','--report',report.name]
        if self.gw:
            (wd/'fixture.cst').write_text(self.locations())
            args+=['--vopt','cst=fixture.cst']
        log=isolate(args,wd,placement.packages(),timeout=820)
        (wd/f'place-{seed}.log').write_text(log.stdout+log.stderr)
        need('Program finished normally' in log.stderr and 'Routing complete.' in log.stderr,'Incomplete placement')
        return json.loads(report.read_text())


def catalog():
    # Two diagnostic timings before optimization, one feature subtraction,
    # one faster carrier, then three placement starts for each finalist.
    yield Design(),(1,)
    yield Design(quick=True),(1,)
    yield Design(quick=True,scale=True,version='core'),(1,)
    yield Design(quick=True,rate=5),(1,)
    yield Design(quick=True,rate=5,scale=True),(1,2)
    for family in ('ecp5','gw5a'):
        yield Design(device=family,quick=True,scale=True),(1,2,3)


def paths(d,report):
    ((clock,q),)=report['fmax'].items()
    need('clk' in clock and q['constraint']==FREQ and q['achieved']>0,'Unexpected clock goal')
    categories={'posedge '+clock:'reg','<async>':'io'}
    times={p+'_to_'+q+'_ns':'' for p in ('reg','io') for q in ('reg','io')}
    seen=set()
    start=end=''
    for r in report['critical_paths']:
        path=r['path']
        key=categories[r['from']]+'_to_'+categories[r['to']]+'_ns'
        need(key not in seen and len(path)>1,'Ambiguous delay')
        seen.add(key)
        times[key]=round(sum(p['delay'] for p in path),4)
        if key=='reg_to_reg_ns':
            start,end=path[0]['from']['cell'],path[-1]['to']['cell']
    need(start and end and abs(times['reg_to_reg_ns']-1000./q['achieved'])<.002,
         'Critical path and frequency disagree')
    need(d.gw or len(seen)==4,'ECP5 input/output paths missing')
    return dict(clock_MHz=FREQ,reported_MHz=round(q['achieved'],5),
                met_reported_clock=int(q['achieved']>=FREQ),**times,start=start[:140],end=end[:140])


def resources(d,report):
    table=report['utilization']
    logic,ff,ram,mul,io=(('LUT4','DFF','BSRAM','MULTALU27X18','IOB') if d.gw else
                          ('TRELLIS_COMB','TRELLIS_FF','DP16KD','MULT18X18D','TRELLIS_IO'))
    def used(k):return table[k]['used']
    def all_(k):return table[k]['available']
    need(used(io)==(62 if d.gw else 70) and used(mul)>0 and used(ram)>0,'Missing mapped endpoint')
    return dict(combinational=used(logic),available=all_(logic),logic_pct=round(100*used(logic)/all_(logic),3),
                registers=used(ff),blocks=used(ram),multipliers=used(mul),io=used(io))


def detail(d,report,seed):
    # An achieved clock alone does not show which endpoints the timer
    # considered. Count each bit captured at both signed product registers.
    nets=report['detailed_net_timings']
    need(len(nets)>1000,'Empty timing detail')
    key=re.compile(r'logic_test\.controller\.axis\[([01])\]\.core\.mul\.p_(?:TRELLIS_FF|DFF\w*)_Q(?:_[0-9]+)?$')
    data=[{},{}]
    for n in nets:
        for ep in n['endpoints']:
            m=key.fullmatch(ep['cell'])
            if (m and ep['port'] in ('DI','D','M') and
                n['event']==ep['event'] and n['event'].startswith('posedge')):
                reg=data[int(m[1])]
                reg[ep['cell']]=max(reg.get(ep['cell'],0.),ep['delay'][-1])
    if not d.gw:need(all(len(q)==45 for q in data),'Incomplete ECP5 product capture paths')
    log=(d.folder/f'place-{seed}.log').read_text()
    warnings=[line for line in log.splitlines() if line.startswith('Warning:')]
    dedicated=sum('using dedicated routing' in line for line in warnings)
    critical=sum('Max frequency' in line for line in warnings)
    need(dedicated+critical==len(warnings),'Review new timing warnings')
    def delay(values):return round(max(values.values()),4) if values else ''
    return dict(product_bits_a=len(data[0]),product_bits_b=len(data[1]),
                product_ns_a=delay(data[0]),product_ns_b=delay(data[1]),
                dedicated_route_warnings=dedicated,clock_warnings=critical)


def analyze(d,report,seed):
    return dict(name=d.label,device=d.device,carrier_kHz=20*d.rate,seed=seed,
                **resources(d,report),**detail(d,report,seed),**paths(d,report))


def verify(record=False):
    metadata=dict(synthesis='https://github.com/YosysHQ/yosys',
        placement='https://github.com/YosysHQ/nextpnr',distribution=placement.TOP,
        attribution='YosysHQ, Claire Wolf, David Shah, Project Trellis, Project Apicula and contributors',
        license='Yosys ISC, ABC MIT-style, nextpnr ISC. Unmodified tools, local runs only.',
        runtime=placement.PIN,ecp5=ECP,gw5a=GW,sites=digest(SITES),seed_mode='single thread',
        boundary='Experimental controller with artificial synchronous registers, no deployment',
        configurations=[])
    rows=[]
    for d,seeds in catalog():
        print(d.label,'synthesizing',flush=True)
        receipt=d.synth()
        receipt['seeds']=list(seeds)
        for seed in seeds:
            data=d.route(seed)
            row=analyze(d,data,seed)
            rows.append(row)
            print(d.label,seed,row['reported_MHz'],'MHz',row['combinational'],'logic',
                  row['product_bits_a'],row['product_bits_b'],'product bits reported',flush=True)
        if d.gw:receipt['fixture']=digest(d.folder/'fixture.cst')
        metadata['configurations'].append(receipt)
    need(all(r['met_reported_clock']==int('digits' in r['name']) for r in rows),
         'Investigate change to reported timing')
    table=tab(rows)
    metadata['results']=data_hash(table.encode())
    save(EVIDENCE/'compute.csv',table,record)
    save(EVIDENCE/'compute.json',canonical(metadata),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
