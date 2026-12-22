"""Separate shaft speed and acceleration screens from the digital comparison result."""
import argparse
import csv
import gzip
import json
from .records import EVIDENCE,check,manifest,receipt
from .coast_compare import write

LIMITS={'poll':4000,'light':8000,'core':28000,'OA':60000}
INPUTS=[__file__,'reve/reference/position.tsv',EVIDENCE/'position-sources.json',
        'reve/lab/second_angle.py','reve/lab/disagree.py']
SOURCES={'travel-drive':'travel_drive','logic-streams':'logic_sensor'}


def rpm(khz):
    # 500 cycles per revolution, four edges per cycle.
    return khz*(60000./500.)


def limitations(reader,khz,acceleration):
    check(khz>=0. and acceleration>=0.,'invalid optical data')
    return (rpm(khz)>LIMITS[reader],khz>100. or acceleration>250000.)


def rows(name):
    plain=EVIDENCE/(name+'.csv')
    with (plain.open() if plain.is_file() else gzip.open(str(plain)+'.gz','rt')) as f:
        return list(csv.DictReader(f))


def screen(name,table):
    prefix='exact_' if name=='travel-drive' else ''
    for t in table:
        code=t['reader']
        rate=float(t['disk_kHz'])
        primary,optic=limitations(code,rate,float(t['max_accel']))
        check(optic==bool(int(t['exceeds_disk'])),'optical screen')
        early=int(t[prefix+'false'])
        raw=t['event']!='-' and int(t['first_bad'])>=0
        status=('other' if not raw else 'premature' if early else 'optical' if optic else
                'speed' if primary else 'inside')
        yield dict(group=name,device=t['index'],motor=t['motor'],episode=t['episode'],
            reader=code,peak_rpm=round(rpm(rate),6),limit_rpm=LIMITS[code],primary=int(primary),
            optical=int(optic),premature=early,physical_event=int(raw),category=status,
            late=int(t[prefix+'unsafe']),original_late=int(t['old_unsafe'] if prefix else t['unsafe']))


def run(record=False):
    inputs=list(INPUTS)
    detail=[]
    groups=[]
    for source,stem in SOURCES.items():
        log=EVIDENCE/(stem+'.json')
        data=json.loads(log.read_text())
        check(manifest(data['outputs'])==data['outputs'],'changed evidence')
        check(any('/'+source+'.csv' in key for key in data['outputs']),'wrong receipt')
        inputs.extend([log,*data['outputs']])
        cases=list(screen(source,rows(source)))
        detail.extend(cases)
        for reader in [*LIMITS,'all']:
            w=[x for x in cases if reader=='all' or x['reader']==reader]
            def total(col):return sum(x[col] for x in w)
            counts={k:sum(x['category']==k for x in w) for k in
                    ['other','premature','optical','speed','inside']}
            check(sum(counts.values())==len(w),'count')
            eligible=[x for x in w if x['category']=='inside']
            groups.append(dict(group=source,reader=reader,cases=len(w),above_speed=total('primary'),
                above_optical=total('optical'),premature_all=total('premature'),
                events=total('physical_event'),**counts,initial_late=sum(x['original_late'] for x in eligible),
                late=sum(x['late'] for x in eligible)))
    files=write('rating',[('trials',detail,True),('groups',groups,False)],record)
    receipt('rating',inputs,dict(rows=len(detail),limits=LIMITS),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
