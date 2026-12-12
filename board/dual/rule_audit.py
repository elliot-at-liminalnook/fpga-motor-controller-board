"""Enable even the normally ignored KiCad checks on an isolated copy."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
FILES = ('dual.kicad_pro','dual.kicad_sch','dual.kicad_pcb','dual.kicad_dru',
         'channel.kicad_sym','fp-lib-table','sym-lib-table')
PCB = ('missing_courtyard','track_not_centered_on_via','tuning_profile_track_geometries',
       'footprint_filters_mismatch','pth_inside_courtyard','npth_inside_courtyard',
       'footprint_type_mismatch')
SCH = ('single_global_label','four_way_junction','simulation_model_issue','footprint_filter')


def digest(folder):
    return {name:hashlib.sha256((folder/name).read_bytes()).hexdigest() for name in FILES}


def audit(out):
    src = HERE/'kicad'
    identity = digest(src)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        board = root/'dual'/'kicad'
        board.mkdir(parents=True)
        for name in FILES:
            shutil.copyfile(src/name, board/name)
        for library in ['channel/channel.pretty','dual/dual.pretty']:
            shutil.copytree(HERE.parent/library, root/library)
        if digest(board) != identity:
            raise RuntimeError('project changed while copying')
        pro = board/'dual.kicad_pro'
        config = json.loads(pro.read_text())
        rules = config['board']['design_settings']
        if rules.get('drc_exclusions'):
            raise RuntimeError('inspect project exclusions')
        for key in PCB:
            rules['rule_severities'][key]='warning'
        erc = config.setdefault('erc',{})
        if erc.get('erc_exclusions'):
            raise RuntimeError('inspect ERC exclusions')
        for key in SCH:
            erc.setdefault('rule_severities',{})[key]='warning'
        pro.write_text(json.dumps(config,indent=2))
        result = dict(source_sha256=identity,
                      kicad=subprocess.check_output(['kicad-cli','version'],text=True).strip())
        for kind,check,suffix,extra in [('pcb','drc','pcb',['--schematic-parity']),('sch','erc','sch',[])]:
            report = root/(check+'.json')
            subprocess.run(['kicad-cli',kind,check,*extra,'--severity-all','--format','json',
                            '-o',report,board/('dual.kicad_'+suffix)],cwd=board,check=True,timeout=600)
            parsed = json.loads(report.read_text())
            issues = parsed['violations'] if kind=='pcb' else [
                v for sheet in parsed['sheets'] for v in sheet['violations']]
            result[check]=dict(ignored=parsed['ignored_checks'],
                               counts=dict(Counter(v['type'] for v in issues)),
                               errors=sum(v['severity']=='error' for v in issues))
            print(check,result[check])
        if digest(src)!=identity:
            raise RuntimeError('source changed')
        out.mkdir(parents=True,exist_ok=False)
        for name in ['drc.json','erc.json']:
            shutil.copyfile(root/name,out/name)
        shutil.copyfile(pro,out/'audit.kicad_pro')
        (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
        # Preserve findings even on a failed check. Never certify this audit
        # while rules are skipped, connectivity differs or extra findings exist.
        drc=json.loads((out/'drc.json').read_text())
        if (any(result[c]['ignored'] or result[c]['errors'] for c in ('drc','erc'))
                or drc['unconnected_items'] or drc['schematic_parity'] or drc['violations']
                or result['erc']['counts']!={'pin_to_pin':6}):
            raise SystemExit('HOLD. Review additional rule findings in '+str(out))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    audit(cli.parse_args().output.resolve())
