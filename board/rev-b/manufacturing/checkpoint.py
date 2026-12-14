"""Bundle the exact local B export, checked application report and retained evidence.

This packages a review on engineering hold. Disagreement and failed simulations
stay in the review. A stale or missing record cannot stand in for a completed run.
"""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import cam
import read_sealed

B=cam.DESIGN
ROOT=B.parents[1]
OUT=B/'out'
DEST=OUT/'checkpoint'
sys.path.insert(0,str(B/'independent'))
import evidence
from provenance import pins

def require(condition,message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text())


def items(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def copy(src,dst,expected=None):
    require(src.is_file() and not src.is_symlink() and not dst.exists(),'Missing or duplicate '+str(src))
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst)
    digest=cam.sha(dst)
    require(cam.sha(src)==digest and (expected is None or expected==digest),'Stale evidence '+str(src))


def review_records(records,board,seal):
    require([r['key'] for r in records]==list(evidence.TOOLS),'Missing or repeated independent check')
    for rec in records:
        name=rec['key']
        require(rec.get('finished') and rec.get('board_sha256')==board and rec.get('inputs')
                and rec.get('tool')==evidence.TOOLS[name] and rec['status']==evidence.aggregate(rec['cases']),
                'Stale, incomplete or invalid independent evidence for '+name)
        if name=='fab':
            require(rec.get('archive_sha256')==seal and rec['status']=='pass','Unverified manufacturing archive')
    return Counter(r['status'] for r in records)


def secondary(folder,archive,board,seal):
    records=evidence.collect(archive)
    counts=review_records(records,board,seal)
    for rec in records:
        file=evidence.RESULTS/(rec['key']+'.json')
        copy(file,folder/file.name)
        require(read(folder/file.name)==dict(rec,record_sha256=evidence.fingerprint(rec)),
                'Stored comparison changed '+file.name)
    summary=evidence.RESULTS/'SUMMARY.md'
    copy(summary,folder/summary.name)
    require((folder/summary.name).read_text()==evidence.report(records),'Regenerate secondary summary')
    copy(B/'independent/sources.json',folder/'sources.json')
    for tool,pin in pins().items():
        for name,digest in pin['notices'].items():
            copy(OUT/'independent/src'/tool/name,folder/'notices'/tool/name,digest)
    attachments(folder,{r['key']:r for r in records},board)
    return counts


def share(primary,independent):
    def index(data):
        values={(x,y,d):v for x,y,d,v in data}
        require(values and len(values)==len(data),'Missing or ambiguous via coordinates')
        return values
    a,b=index(primary),index(independent)
    require(a.keys()==b.keys(),'Different via lists')
    return [dict(x_mm=key[0],y_mm=key[1],drill_mm=key[2],primary_A=a[key],KiPI_A=b[key],
                 absolute_difference_A=abs(a[key]-b[key])) for key in sorted(a)]


def attachments(folder,records,board):
    # Only named, previously retained outputs. Do not sweep a job directory.
    def take(tool,name,output=None):
        candidates=[(ROOT/p,h) for p,h in records[tool]['files'].items() if p.endswith('/'+name)]
        require(len(candidates)==1,'Missing or ambiguous '+name)
        src,expected=candidates[0]
        dest=folder/'models'/(output or src.name)
        copy(src,dest,expected)
        return dest
    fit=read(take('clearance','solid-count.json'))
    step=take('clearance','RevB-H-HOLD-envelopes.step')
    take('clearance','fit.json')
    require(fit['filename']==step.name and fit['board_sha256']==board,'Wrong 3D envelope')
    for key,file in [('volume','BU-local.png'),('thermal','primary/cooling.png'),
                     ('sensitivity','sobol.json'),('motor','motor.json'),
                     ('orientation','board-check.json'),('orientation','power-apertures.json')]:
        take(key,file)
    a=take('feed','current/primary_vias.json')
    b=take('feed','current/kipi/fine_vias.json')
    check,=[v for v in records['feed']['cases'] if v.get('primary',{}).get('sha256')==board]
    rows=share(read(a),read(b))
    require(check['independent']['sha256']==board and check['via_count']==len(rows) and
            check['peak_error_A']==max(x['absolute_difference_A'] for x in rows),
            'Feed comparison and exported via pairs differ')
    dest=folder/'models/via-pairs.csv'
    with dest.open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    require(items(dest)==[{k:str(v) for k,v in r.items()} for r in rows],'Via comparison readback')


def result(folder,name,board,base):
    src=OUT/'fields'/name
    record=read(src)
    require(record.get('board_sha256',record.get('pcb'))==board,'Wrong board for '+name)
    for k,digest in record['inputs'].items():
        require(cam.sha(base/k)==digest,'Changed input for '+name+' '+k)
    copy(src,folder/name)
    for k,digest in record.get('files',record.get('outputs')).items():
        copy(src.parent/k,(folder/name).parent/k,digest)
    return record


def joint_checks(data,joint):
    matched={'joint_'+r['pulse']+'_'+r['case']+'_'+format(float(r['lead_nH']),'g'):r for r in data}
    names=set(matched)
    missing=set(joint['missing'])
    require(len(data)==len(names) and not names & missing and len(missing)==len(joint['missing']) and
            names|missing==set(joint['rows']) and len(joint['rows'])==32,
            'Coupled detector coverage differs between solvers')
    for key,row in matched.items():
        trial=joint['rows'][key].get('ngspice')
        require(trial and all(row.get(k)==str(v) for k,v in trial.items()),'Changed detector values '+key)
    return names,missing


def links(guide):
    for k in re.findall(r'\]\(([^)]+)\)',guide.read_text()):
        if k.startswith('https://'):
            continue
        f=guide.parent/k
        require(f.resolve().is_relative_to(guide.parent.resolve()) and f.exists(),'Broken local link '+k)


def solver_evidence(folder,board,report):
    """Retain both detector models. Never fill an unsolved sample with zero."""
    records=[]
    for model,title in [('external','Two-way detector loading'),('junction','Diode junction loading')]:
        case,=[c for c in report['cases'] if c['name']==title]
        require(len(case['rows'])==32 and
                {k for k,x in case['rows'].items() if x['ngspice'] is None}==set(case['missing']) and
                {k for k,x in case['rows'].items() if x.get('errors')}==set(case['different']),
                'Inconsistent solver run summary '+model)
        for key,r in case['rows'].items():
            absent=key in case['missing']
            conflicts=r.get('errors',[])
            state='failed execution' if absent else 'disagreement' if conflicts else 'pass'
            row=dict(model=model,case=key,comparison_status=state,lead_nH=r['lead_nH'],differences=' '.join(conflicts))
            for source in ('xyce','ngspice'):
                for k in r['xyce']:
                    row[source+'_'+k]=None if r[source] is None else r[source][k]
            records.append(row)
    with (folder/'solver-pairs.csv').open('x',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    require(items(folder/'solver-pairs.csv')==[
            {k:'' if v is None else str(v) for k,v in row.items()} for row in records],
            'Detector table differs after readback')
    path=OUT/'fields/desaturation/integration/probe-gear-limit-trap-euler-100.json'
    if not path.exists():
        return 'The optional 100 ps integration diagnostic was skipped.'
    data=read(path)
    require(data['pcb']==board and cam.sha(B/'fields/joint_stability.py')==data['source'],
            'Stale integration diagnostic')
    expected={f'{name}_4_{method}_100' for name in ('p_normal_study','p_loose_late','n_normal_study','p_sharp_coupling')
              for method in ('gear','limit','trap','euler')}
    require(len(data['rows'])==16 and {r['key'] for r in data['rows']}==expected,'Diagnostic coverage')
    for row in data['rows']:
        folder0=path.parent.parent/'joint'/row['pulse']/row['corner']/str(row['nH'])
        require(cam.sha(folder0/'00-gear-sparse/input.cir')==row['original'] and
                cam.sha(path.parent/row['key']/'input.cir')==row['test'],'Changed detector diagnostic deck')
    copy(path,folder/'integration.json')
    failed=sum(row['status']!='solved' for row in data['rows'])
    return f'The [100 ps diagnostic](fields/desaturation/integration.json) had {failed} unsuccessful attempts in 16 trials.'


def primary(folder,board):
    field=OUT/'fields'
    for k in ('study','train','cold-edges','modes'):
        result(folder,'sensor-noise/'+k+'.json',board,ROOT)
    for pitch in ('1','0.5'):
        result(folder,'heat/options/ports-'+pitch+'.json',board,B)
        name='heat/options/record-'+pitch+'.json'
        rec=read(field/name)
        require(rec['pcb']==board,'Stale cooling model')
        copy(field/name,folder/name)
        for name,digest in rec['outputs'].items():
            if name.endswith('.csv'):
                copy(field/'heat/options'/name,folder/'heat/options'/name,digest)
    require(read(field/'dc/0.07/parameters.json')['pcb']==board,'Stale DC model')
    for name in ('parameters.json','loss.csv','pin.csv','barrel.csv','sense.csv'):
        copy(field/'dc/0.07'/name,folder/'dc/0.07'/name)
    for name in ('maps/link-drop.png','maps/motor-foil.png','maps/battery-foil.png',
                 'maps/loop-current.png','maps/induced.png','heat/options/cooling.png'):
        copy(field/name,folder/name)
    for name,col in [('loops/ac-loops.csv','PCB'),('desaturation/joint/coupled.csv','pcb')]:
        copy(field/name,folder/name)
        data=items(folder/name)
        require({v[col] for v in data}=={board},'Wrong or empty model '+name)
    compared=read(folder.parent/'independent/xyce.json')
    joint,=[c for c in compared['cases'] if 'missing' in c and 'rows' in c and
            any(v.startswith('joint_') for v in c['rows'])]
    names,missing=joint_checks(data,joint)
    (folder/'desaturation/joint/missing.json').write_text(json.dumps(sorted(missing),indent=2)+'\n')
    return len(names),len(missing),solver_evidence(folder/'desaturation',board,compared)


def timing_reference(rows):
    """Retain the earlier logic fixtures separately from the physical board."""
    expected={'default':{'P','H'},'loaded':{'H'},'wide':{'H'},'combined':{'H'},'correction':{'P','H'}}
    require({k:set(v) for k,v in rows.items()}==expected,'Missing timing fixture')
    tests=[(variant,axis,v) for variant,axes in rows.items() for axis,v in axes.items()]
    failed=[]
    for variant,axis,v in tests:
        if v['result']=='fail':
            code='high-power' if axis=='H' else 'precision'
            label=('the '+code+' trial with switch timing correction' if variant=='correction'
                   else 'the '+code+' '+variant+' trial')
            if v['calibrated_routes']<10:
                label+=f" ({v['calibrated_routes']} calibrated wire segments, 10 required)"
            failed.append(label)
        else:
            require(v['result']=='pass' and v['calibrated_routes']>=10 and v['achieved_MHz']>=43.2
                    and len(v['multiplier_ns'])==2 and all(0<t*43.2<1000 for t in v['multiplier_ns']),
                    'Invalid logic timing result')
    note=f"{len(tests)-len(failed)} of {len(tests)} [retained logic fixtures](logic/seed-2.json) passed."
    if failed:
        note+=' The timing check failed for '+', '.join(failed)+'.'
    return note


def description(archive,stats,counts,solves,timing):
    case_summary=', '.join(str(counts[k])+' '+k for k in evidence.STATUS if counts.get(k))
    return f"""# Revision B dual motor controller · {cam.HOLD}

**Keep this design on hold.** {cam.CAUTION}

1. Read [the component findings and next actions](qualification/SUMMARY.md). Search [the offline report](qualification/index.html) by ordering code, reference or pin. It covers {stats['order_codes']} codes and {stats['counts']['orderable']:,} component positions. {stats['fully_qualified']} codes meet every applicable check.
2. Read [the independent checks](independent/SUMMARY.md). The project recorded {case_summary}. Each status covers only its listed tests. See the adjacent JSON files for conditions and skipped cases. The [pinned source list](independent/sources.json) identifies authors and original licenses. The method notes explain any changes. The notices folder keeps the upstream notices.
3. Extract [the original manufacturing ZIP]({archive.name}) separately. Start with its READ-ME-FIRST.md. The comparison of plots, holes and connections passed for those exact bytes. That checks the export. The physical assembly and operation still require validation.

## Protection remains unresolved

The circuit simulator ngspice returned {solves[0]} of 32 coupled fault-detector results. [The missing cases](fields/desaturation/joint/missing.json) identify {solves[1]} unsolved cases. [Compare both detector models](fields/desaturation/solver-pairs.csv). The table reports solver agreement only. A blank ngspice result means the solver did not finish. {solves[2]} See [the Xyce comparison](independent/xyce.json) for model differences and solver failures. Do not infer safe shutdown, unpowered holding or a continuous current rating from the simulations.

## The ten review gates remain separate

A passing file or logic check applies to that check alone. The test logic assumes signals at its inputs. The board still needs the complete sensor, command and recording paths working together.

| Gate | What the evidence shows | What remains open |
|---|---|---|
| V1 · permission | [Logic proofs](independent/formal.json) exercise shutdown and restart. | Verify the independent supply, reset and stop paths when logic loses power. |
| V2 · switching and sensing | [One open capacitor](qualification/evidence/site-events.csv) removes the voltage margin in the fast +72 A fault test. | Establish actual switching, detection and interruption with the fitted parts. |
| V3 · cooling | [Modeled temperatures](qualification/thermal.csv) put the power stage above the review threshold in the 30 A hold. | Bound current and time by actual load, cooling and sensor delay. |
| V4 · braking and support | [Brake response](qualification/evidence/brake-onset.csv) depends on the available supply and energy path. | Verify shared power limits, energy absorption and independent support after loss of torque. |
| V5 · feedback | [Receiver examples](qualification/evidence/receiver-cases.csv) include false counts and a cable fault. | Verify polarity, decoding, freshness and independent motion checks on each axis. |
| V6 · control | [Simulated windings](independent/motor.json) show a sensitivity to delay during reversal. | Close the loop through actual logic, sensors and a moving motor model. Current alone does not measure torque. |
| V7 · communications | [Signal models](independent/si.json) disagree on coupling. | Verify the real network interface, timing, loss of messages and sensor interference. |
| V8 · recording | [Read isolation](independent/formal.json) holds inside the proof assumptions. | Check the complete interface under congestion and faults. |
| V9 · manufacture and logic | [Part and process checks](qualification/coverage.csv) flag contact, packing and fit risks. {timing} | Verify assembly and timing across the final clock, input and output connections. |
| V10 · reproduction | The [file comparison](qualification/fabrication.json) covers the exact manufacturing ZIP. | Keep original sources and failed cases. Rebuild after any change. |

## Read the model evidence with its assumptions

- [The 3D model](independent/models/RevB-H-HOLD-envelopes.step) uses simplified envelopes at fitted locations. [The fit study](independent/models/fit.json) includes assumed posts and a panel. Verify the final module, connector tolerances, cable bends and tool access separately.
- [Voltage drop](fields/maps/link-drop.png), [battery lead](fields/maps/battery-foil.png) and [motor lead](fields/maps/motor-foil.png) use the routed board. The [via current comparison](independent/models/via-pairs.csv) matches positions and drill sizes for 30 A each at A-W and B-U.
- [Switching current](fields/maps/loop-current.png) and [induction](fields/maps/induced.png) show model results. Compare the [full board](independent/models/cooling.png), [cooling options](fields/heat/options/cooling.png) and [local 3D temperature rise](independent/models/BU-local.png). The local model fixes the mount temperature.
- [Temperature input](fields/sensor-noise/modes.json) records the time and space resolution checks. Signals near a threshold need measurement. No physical measurements were made.
- [Sensitivity estimates](independent/models/sobol.json) and [motor response](independent/models/motor.json) use assumed inputs. The full controller and moving motor have yet to run together.
- The engineering workspace retains the detailed solver files and source documents. This local copy includes the audit, selected tables and maps, and references to those inputs. It omits the upstream programs and manufacturer documents.

## Match both archives to the checked design

- Board SHA-256 `{stats['board_sha256']}`
- Manufacturing archive SHA-256 `{stats['archive_sha256']}`
- Export source commit `{stats['source_commit']}`

Check SHA256SUMS in each extracted folder. The outer checklist includes the unchanged inner ZIP. Keep both together.
"""


def assemble(folder,archive):
    board,seal=cam.sha(cam.BOARD),cam.sha(archive)
    require(archive.name==f'RevB-H-manufacturing-review-HOLD-{board[:12]}-{seal[:12]}.zip',
            'Use the original held manufacturing review filename for this board')
    report=OUT/'qualification'/('report-'+seal[:12])
    subprocess.run([sys.executable,'-B','qualification/report.py','--archive',str(archive),'--verify'],
                   cwd=B,check=True)
    stats=read(report/'summary.json')
    require(stats['board_sha256']==board and stats['archive_sha256']==seal and
            stats['release']=='ENGINEERING HOLD' and stats['fabrication_readback']=='pass',
            'Incorrect report identity or incomplete fabrication check')
    copy(archive,folder/archive.name,seal)
    with tempfile.TemporaryDirectory(dir=DEST) as work:
        src=Path(work)/'source-review'
        cam.unpack(folder/archive.name,src)
        ident=cam.verify_source(src)
        require(ident['stage']=='manufacturing-review' and ident['commit']==stats['source_commit'],
                'Wrong source revision or archive type')
    manifest=read(report/'manifest.json')
    copy(report/'manifest.json',folder/'qualification/manifest.json')
    for key,expected in manifest['files'].items():
        copy(report/key,folder/'qualification'/key,expected)
    counts=secondary(folder/'independent',archive,board,seal)
    solves=primary(folder/'fields',board)
    copy(ROOT/'LICENSE',folder/'LICENSE')
    copy(ROOT/'revb/evidence/sensor-routes.json',folder/'logic/seed-2.json')
    timing=timing_reference(read(folder/'logic/seed-2.json'))
    (folder/'READ-ME-FIRST.md').write_text(description(archive,stats,counts,solves,timing))
    for name in ('READ-ME-FIRST.md','qualification/SUMMARY.md','independent/SUMMARY.md'):
        links(folder/name)
    (folder/'CHECKPOINT.json').write_text(json.dumps(dict(restriction=cam.HOLD,board_sha256=board,
        archive_sha256=seal,archive=archive.name,export_commit=stats['source_commit'],
        independent=counts,detector=dict(solved=solves[0],missing=solves[1])),indent=2)+'\n')
    require(cam.sha(archive)==seal and cam.sha(cam.BOARD)==board,'Design changed during collation')


def compare(bundle,folder,dest):
    n=cam.unpack(bundle,dest)
    def hashes(path):
        return {f.relative_to(path):cam.sha(f) for f in path.rglob('*') if f.is_file() and f!=path/cam.LIST}
    require(hashes(dest)==hashes(folder),'Checkpoint differs from the checked inputs')
    return n


def build(archive,existing=None):
    DEST.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST) as temp:
        folder=Path(temp)/'review'
        folder.mkdir()
        assemble(folder,archive)
        bundle=existing or Path(temp)/'held.zip'
        if not existing:
            cam.zip_tree(folder,bundle)
        seal=cam.sha(bundle)
        n=compare(bundle,folder,Path(temp)/'readback')
        read_sealed.review(bundle,archive,seal)
        name=f'RevB-H-checkpoint-HOLD-{cam.sha(archive)[:12]}-{seal[:12]}.zip'
        if existing:
            require(existing.name==name,'Incorrect checkpoint name')
        else:
            target=DEST/name
            if not target.exists():
                target.hardlink_to(bundle)
            bundle=target
        require(cam.sha(bundle)==seal,'Existing or changed checkpoint digest')
        print(cam.HOLD,n,'checked members. SHA-256',seal)
        print(bundle)
        return bundle


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,required=True,help='original manufacturing review ZIP')
    parser.add_argument('--verify',type=Path,help='existing checkpoint to read back against current evidence')
    args=parser.parse_args()
    build(args.archive.resolve(strict=True),args.verify)
