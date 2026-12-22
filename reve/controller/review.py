"""Compare a catalog or custom motor with a proposed job. Offline study only."""
import argparse
import csv
import json
from pathlib import Path
from . import profile as p

PATH=Path(__file__).resolve().parents[1]/'reference/motors.psv'


def catalog(path=PATH):
    result={}
    with path.open(encoding='utf-8',newline='')as source:
        for r in csv.DictReader(source,delimiter='|'):
            k=r['key']
            p.check(k and k not in result,'Catalog keys must be unique.')
            # Require documented phase conventions and a timed peak.
            phase=r['terminals']=='phase' and r['amps']=='phase-peak 3s'
            rpm=r['speed'].split()
            rating=float(rpm[0])if len(rpm)==2 and rpm[1]=='rated' else None
            fields={z:float(r[z])for z in ('Nm_A','R_mohm','L_uH')if phase and r[z]}
            if phase and r['peak_A']:fields.update(peak_3s_A=float(r['peak_A']))
            motor=p.Model(r['maker']+' '+r['order'],r['drive'],phase,
                          int(r['pairs']) if r['pairs']else None,rated_rpm=rating,
                          **fields,note=r['boundary'])
            motor.validate()
            result[k]=motor
    return result


UNITS={'peak_phase_A':'Peak phase current, A','shaft_rpm':'Shaft speed, rpm',
       'electrical_Hz':'Electrical frequency, Hz','joint_W':'Output power, W',
       'shaft_W':'Shaft power, W','winding_W':'Winding loss at specified resistance, W',
       'ideal_dc_V':'Ideal DC requirement with zero direct-axis current, V'}


def explain(result):
    out=[p.HOLD,'',result['model']+' · '+p.TASKS[result['job']].name,
         result['interface'],result['detail'],'','Required observation — '+result['quantity'],
         'At the motor — '+result['work'],'On the robot — '+result['host'],
         'If the link fails — '+result['response']]
    if result['comparison']:
        out+=['','Illustrative motoring point before voltage reserve and cooling checks']
        out+=[f'  {UNITS[k]}   {x:.5g}'for k,x in result['comparison'].items()]
    out+=['','Review status — '+result['state']]
    out+=[f'  {i}. {issue}'for i,issue in enumerate(result['issues'].values(),1)]
    out+=['','Always required']+['  • '+line for line in result['holds']]
    out+=['','See docs/rev-e/'+result['evidence']+'.md for the related research case.']
    return '\n'.join(out)


def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    group=cli.add_mutually_exclusive_group(required=True)
    group.add_argument('--list',action='store_true',help='show catalog IDs and measurement roles')
    group.add_argument('--motor',help='key from the supplied catalog')
    group.add_argument('--custom',type=Path,help='one local motor description in JSON')
    cli.add_argument('--task',choices=list(p.TASKS),default='effort')
    cli.add_argument('--sensors',nargs='+',choices=list(p.SENSORS),default=[])
    cli.add_argument('--readers',nargs=2,metavar=('PRIMARY','INDEPENDENT'))
    cli.add_argument('--port',choices=('auto',*p.PORTS),default='auto')
    cli.add_argument('--loss',choices=('auto',*p.LOSSES),default='auto')
    cli.add_argument('--point',nargs=5,metavar=('Nm','RAD_S','REDUCTION','EFFICIENCY','BUS_V'),type=float)
    cli.add_argument('--json',action='store_true',help='return a planning record')
    for name in ('support','carries-load','unloaded-reference','veto','clock'):
        cli.add_argument('--'+name,action='store_true',help='declare this planning assumption')
    args=cli.parse_args(argv)
    try:
        if args.list:
            print(p.HOLD)
            for k,m in catalog().items():print(f'{k:5}  {m.name:40}  {p.PORTS[m.drive]}')
            for k,j in p.TASKS.items():print(f'{k:9}  {j.name}')
            for k,s in p.SENSORS.items():print(f'{k:9}  {s}')
            return
        if args.custom:
            p.check(args.custom.is_file() and args.custom.stat().st_size<=4096,
                    'Select a small local JSON file.')
            with args.custom.open('rb') as f:
                model=p.read_custom(f.read(4097).decode('utf-8'))
        else:
            parts=catalog()
            p.check(args.motor in parts,'Unknown motor. Use --list or supply a separate model.')
            model=parts[args.motor]
        result=p.review(model,p.Request(args.task,tuple(args.sensors),args.support,args.carries_load,
              args.unloaded_reference,args.veto,args.clock,args.loss,args.port,
              p.Duty(*args.point)if args.point else None,tuple(args.readers)if args.readers else None))
    except (ValueError,OSError,KeyError,OverflowError)as exc:
        cli.error(str(exc))
    print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)if args.json else explain(result))


if __name__=='__main__':main()
