"""Partial SPI timing budgets from a routed nextpnr SDF and the Rev A PCB."""
import argparse
import collections
import hashlib
import math
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
NS=1000/36
# ADS7038 SBAS979C pp6-7, DRV8353 SLVSDY6A p18. See DRV8353.md.
ADC_LAUNCH=16
CS_ENABLE=15
DRV_LAUNCH=30


def paths(text):
    # No cell delay is given for some pass-through and output LUTs.
    # Use the slowest annotated LUT arc for every LUT hop in this screen.
    assert '(TIMESCALE 1ps)' in text and '(DIVIDER /)' in text
    kind={}
    wires=collections.defaultdict(list)
    lut=[]
    clk=[]
    setup=[]
    def ps(line):
        pairs=re.findall(r'\((-?\d+):(-?\d+):(-?\d+)\)',line)
        assert len(pairs)==2
        return [max(map(int,x)) for x in pairs]
    for line in text.splitlines():
        if '(CELLTYPE ' in line:
            cell=line.split('"')[1]
        elif '(INSTANCE ' in line:
            name=line.strip()[10:-1]
            kind[name]=cell
        elif '(INTERCONNECT ' in line:
            _,start,end,*_=line.split()
            src,out=start.rsplit('/',1)
            dst,pin=end.rsplit('/',1)
            if (src.startswith(('adc_','enc_')) or '.core.' in src) and out in ('O','F','Q'):
                wires[src].append((dst,pin,max(ps(line))))
        elif '(IOPATH ' in line:
            if cell.startswith('LUT'):
                lut.append(max(ps(line)))
            elif cell.startswith('DFF') and 'CLK Q ' in line:
                clk.append(max(ps(line)))
        elif '(SETUPHOLD ' in line and 'edge D)' in line and cell.startswith('DFF'):
            setup.append(ps(line)[0])
    budgets=max(lut),max(clk),max(setup)
    def walk(src,visited=()):
        assert src not in visited and len(visited)<6
        for dst,pin,wire in wires[src]:
            if kind[dst].startswith('LUT') and pin.startswith('I'):
                for dest,t in walk(dst,(*visited,src)):
                    yield dest,t+wire+budgets[0]
            elif (pin=='D' and kind[dst].startswith('DFF')) or (pin=='I' and kind[dst] in ('OBUF','TBUF')):
                yield dst,wire
    def delay(source,receiver):
        hits=[(src,dst,t) for src in wires if src.startswith(source)
              for dst,t in walk(src) if dst.startswith(receiver)]
        if len(hits)!=1:
            raise ValueError((source,receiver,hits))
        src,dst,t=hits[0]
        if kind[src].startswith('DFF'):
            t+=budgets[1]
        else:
            assert kind[src]=='IBUF' and kind[dst].startswith('DFF')
            t+=budgets[2]
        return t/1000
    return budgets,delay


def lengths(pcb):
    import pcbnew
    board=pcbnew.LoadBoard(str(pcb))
    totals=collections.defaultdict(float)
    vias=collections.Counter()
    for item in board.GetTracks():
        net=item.GetNetname()
        if isinstance(item,pcbnew.PCB_VIA):
            vias[net]+=1
        else:
            totals[net]+=item.GetLength()*1e-6
    return totals,vias


def report(sdf,pcb):
    for f in (sdf,pcb):
        print(f.name,hashlib.sha256(f.read_bytes()).hexdigest())
    budgets,delay=paths(sdf.read_text().replace(chr(92),''))
    print('LUT / clock-to-Q / D setup allowances in ps',budgets)
    tracks,vias=lengths(pcb)
    for axis in (0,1):
        core=f'dual.ch[{axis}].core.'
        print('Channel',axis+1)
        for net in ('SCLK','CS_ADC','MOSI','MISO','MISO2','ENC_A'):
            n=f'M{axis+1}_{net}'
            assert tracks[n]>0
            print(f'  {n} total tracks {tracks[n]:.2f} mm and {vias[n]} vias')
        # Select by both origin and destination, independent of pin suffix.
        sclk=delay(core+'adc.sclk_DFF','adc_sclk_OBUF')
        cs=delay(core+'adc.cs_n_DFF','adc_cs_n_TBUF')
        mosi=delay(core+'adc.mosi_DFF','adc_mosi_OBUF')
        enc=delay('enc_a_IBUF',core+'enc.meta_DFF')
        print(f'  ADC CLK {sclk:.3f}, CS {cs:.3f}, MOSI {mosi:.3f}, encoder A {enc:.3f} ns')
        # Debit complete late path, credit zero minimum early path.
        margin=[2*NS-cs-3.5,NS-sclk-6,2*NS-mosi-1.5,2*NS-sclk-2]
        print('  CS setup, CS release, SDI setup and hold remaining ns',*[round(x,3) for x in margin])
        for port in ('a','b'):
            rx=delay('adc_miso_'+port+'_IBUF',core+'adc.sh'+port+'_DFF')
            first=2*NS-CS_ENABLE-cs-rx
            later=2*NS-ADC_LAUNCH-sclk-rx
            print(f'  ADC {port} RX {rx:.3f} ns, enable {first:.3f} ns, subsequent {later:.3f} ns remaining')
            margin.extend([first,later])
        issue=delay(core+'cfg.sclk_DFF','adc_sclk_OBUF')
        read=delay('adc_miso_a_IBUF',core+'cfg.miso_q_DFF')
        left=14*NS-DRV_LAUNCH-issue-read
        print(f'  Driver CLK {issue:.3f} ns, RX {read:.3f} ns, {left:.3f} ns available for rise and omitted delays')
        for reserved in (0,20,50):
            cap=(left-reserved)*1000/(-4700*math.log1p(-2/3.3))
            print(f'  Driver 4.7k pull-up at 3.3 V to 2.0 V with {reserved} ns reserve allows {cap:.2f} pF')
        assert min(margin)>0 and left>50
    print('HOLD pending pad, module, skew, threshold, RC, duty cycle, clock and hardware checks')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('sdf',type=Path,nargs='?',default=HERE/'build/routed.sdf')
    cli.add_argument('--pcb',type=Path,default=HERE.parents[1]/'board/dual/kicad/dual.kicad_pcb')
    args=cli.parse_args()
    report(args.sdf,args.pcb)
