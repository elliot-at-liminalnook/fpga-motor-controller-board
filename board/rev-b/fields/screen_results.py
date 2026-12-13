"""Audit the pre-change comparison against its own PCB hash."""
import csv
from edge_sweep import WORK,write
from metal import digest

BATCH={'pilot':40,'screening':140,'dampers':127,'shortlist':160,
       'capacitors':104,'resistors':120,'options':189}
SHA='b85b2ac658eec771278500666536790e98eea450fa42649df61ae4aea01d24d3'


def historical(path):
    return list(csv.DictReader(path.read_text().splitlines()))


def added_cap(batch,row):
    # In the first four studies no gate-capacitor option existed.
    if batch in ('pilot','screening','dampers','shortlist') and 'extra_nf' not in row:
        return '0.0'
    return row['extra_nf']


def audit():
    assert digest()==SHA
    tests=[]
    for batch,count in BATCH.items():
        data=historical(WORK/(batch+'.csv'))
        assert len(data)==len(set(r['name'] for r in data))==count
        assert all(r['PCB']==SHA and r['status']=='computed' for r in data)
        def peak(*args):
            return max(float(r[k]) for k in args for r in data)
        balance=peak('maxKCLA')
        energy=peak('activeEnergyError_pct','idleEnergyError_pct')
        charge=peak('capError_pct')
        retries=sum(int(r['retries']) for r in data)
        assert balance<.001 and energy<.50 and charge<.50
        assert all(0.<float(r['on10_ns'])<float(r['width']) for r in data)
        print(batch,count,retries,balance,energy,charge)
        for r in data:
            item={'study':batch}
            for key in ('name PCB board amp bus on off extra_nf freeze backend retries maxV turnOnV turnOffV '
                        'minGateV onGateV idleGateV peakIdleA idleChannel_uJ clampA peakChannelA reverseA '
                        'reverseSlope_A_ns stepExcess_uJ on10_ns to1V_ns maxKCLA activeEnergyError_pct '
                        'idleEnergyError_pct capError_pct').split():
                item[key]=added_cap(batch,r) if key=='extra_nf' else r[key]
            tests.append(item)
    print('Total',len(tests),'solver retries',sum(int(r['retries']) for r in tests))
    write(WORK/'initial.csv',tests)


if __name__=='__main__':
    audit()
