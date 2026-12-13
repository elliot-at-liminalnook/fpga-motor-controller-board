"""Compare fitted values to the printed Yageo and KEMET specifications.

Read the text of each producer sheet. Never infer a passing value from the
order-code syntax. A designer can then change a code without this check
silently changing what the circuit expects.
"""
import hashlib
import math
from collections import Counter
from dataclasses import dataclass
import re
from design import circuit,table,OUT,HERE
from part_sources import PARTS,capture


def number(label):
    """Parse the circuit's 2R, 2K49 and 2u2 style values into SI."""
    left,unit,right=re.fullmatch(r'(\d+)([RKMpnu])(\d*)',label).groups()
    return float(left+'.'+right)*{'R':1,'K':1e3,'M':1e6,'p':1e-12,'n':1e-9,'u':1e-6}[unit]


@dataclass(frozen=True)
class Data:
    size:str
    val:float
    tol:str
    volt:int
    watt:float
    temp:str


def parse(mpn,text):
    s=' '.join(text.replace('\u200b','').split())
    assert s.split()[0]==mpn,(mpn,s[:30])
    def field(expr):
        match=re.search(expr,s)
        assert match,(mpn,expr)
        return match[1]
    size=field(r'Case Code \(EIA / mm\) (\d{4})')
    voltage=int(field(r'Voltage DC ([0-9,]+) V').replace(',',''))
    tol=field(r'Tolerance ([-/+.\d]+(?:%| pF))')
    if mpn.startswith('R'):
        val=float(field(r'Resistance ([\d.]+) [Mk]?Ohms?'))*{
            '':1,'k':1e3,'M':1e6}[field(r'Resistance [\d.]+ ([Mk]?)Ohms?')]
        watt=float(field(r'Power ([\d.]+) W'))
        temp=field(r'Temp\. Coefficient ([/+\-\d]+ ppm/C)')
    else:
        val=float(field(r'Capacitance ([\d.,]+) [pun]F').replace(',',''))*{
            'p':1e-12,'n':1e-9,'u':1e-6}[field(r'Capacitance [\d.,]+ ([pun])F')]
        temp=field(r'Temp\. Coefficient (X7R|C0G)')
        watt=0.
    return Data(size,val,tol,voltage,watt,temp)


def verify(p,d):
    nominal,*rest=p.value.split()
    assert math.isclose(number(nominal),d.val,rel_tol=1e-10,abs_tol=0.),(p.key,p.value,d)
    assert '_'+d.size+'_' in p.land,(p.key,p.land,d.size)
    if p.sym=='C':
        v=rest[0].rstrip('V')
        voltage=int(v[:-1])*1000 if v.endswith('k') else int(v)
        assert voltage==d.volt and d.watt==0.,(p.key,p.value,d)
        assert d.temp==('C0G' if 'C0G' in rest else 'X7R'),(p.key,p.value,d.temp)
        tol=('+/-0.25 pF' if nominal=='6p8' else '5%') if d.temp=='C0G' else '10%'
    else:
        assert p.sym=='R'
        precision='RT 0.1%' in p.source
        tol='0.1%' if precision else '1%'
        if d.size=='0402':
            # Only for the 3.3 V ADC input stops. A rail-to-rail
            # disagreement at 3.465 V across -2% gives 26.1 mW.
            assert re.fullmatch(r'SENS[AB]\.LIM[0-7]',p.key),p.key
            assert p.mpn=='RC0402FR-07470RL' and d.watt>=.063 and d.volt>=50,(p.key,d)
            assert 3.465**2/(d.val*.98)<.027
        else:
            assert d.watt>=dict(zip(('0603','0805'),(.1,.125)))[d.size],(p.key,d)
            assert d.volt>=75,(p.key,d.volt)
        if precision:
            assert float(d.temp.split()[0].strip('+-/'))<=25,(p.key,d)
    assert tol==d.tol,(p.key,tol,d)


def read(mpn,log):
    path=PARTS/(mpn+'.pdf')
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert f'[{mpn}]' in log and any(digest in row and '['+mpn+']' in row for row in log.splitlines()),mpn
    # Don't rely on old extracted text after the PDF changes.
    return parse(mpn,capture('pdftotext','-layout',path,'-'))


def main():
    items=[p for p in circuit().parts.values() if p.maker in ('Yageo','KEMET')]
    counts=Counter(p.mpn for p in items)
    log=(HERE/'passives.md').read_text()
    entries={n:read(n,log) for n in sorted(counts)}
    for p in items:
        verify(p,entries[p.mpn])
    table(OUT/'electrical/nominal-passives.csv',
          'OrderCode Qty Case SI Unit Tolerance DC_V W_70C TempCoefficient',
          [[n,counts[n],d.size,f'{d.val:.10g}','ohm' if d.watt else 'F',
            d.tol,d.volt,d.watt or '',d.temp] for n,d in entries.items()])
    print(f'{len(items)} Yageo/KEMET positions across {len(entries)} verified order sheets. '
          'Nominal only. No DC bias, transient or thermal qualification.')


if __name__=='__main__':
    main()
