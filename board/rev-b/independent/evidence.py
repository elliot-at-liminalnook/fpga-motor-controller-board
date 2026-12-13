"""Local records for independent verification. No defaults to success."""
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import platform
import subprocess
import tempfile
import traceback
from provenance import DESIGN, HERE, OUT, PCB, pins, read, save, sha, verify

TOOLS = dict(feed='KiPI', thermal='KiCad_Thermal_Sim', fab='kicad-fab-check', si='kisi',
             xyce='Xyce', formal='sby', orientation='kicad-chirality', sensitivity='SALib',
             loop='pypeec', volume='pcb-thermal-lab', clearance='cadquery',
             motor='motulator', mutation='mcy')
RESULTS = OUT / 'results'
STATUS = ('failed execution','disagreement','unsupported','skipped','pass')
SCHEMA = 1


def timestamp():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def aggregate(cases):
    if not cases or any(c['status'] not in STATUS for c in cases):
        raise ValueError('Empty or unknown verification outcome')
    return min((c['status'] for c in cases), key=STATUS.index)


def path_label(path):
    path = Path(path).resolve()
    root = DESIGN.parents[1]
    return str(path.relative_to(root)) if path.is_relative_to(root) else str(path)


def sources(paths):
    return {path_label(p):sha(p) for p in sorted(set(paths))}


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True,
                        separators=(',',':'), allow_nan=False).encode()).hexdigest()


def inputs(module):
    common = [PCB, DESIGN / 'geometry_env.sh', HERE / 'isolate.py', HERE / 'evidence.py',
              HERE / 'provenance.py', Path(module.__file__)]
    return sources([*common, *module.inputs()])


def verify_inputs(record, module):
    if record['schema'] != SCHEMA or record['inputs'] != inputs(module):
        raise ValueError('Changed input or adapter')
    if record['pin'] != pins()[record['tool']]:
        raise ValueError('Changed upstream pin')
    verify(record['tool'])
    for name, digest in record['files'].items():
        path = (DESIGN.parents[1] / name).resolve()
        if not path.is_file() or sha(path)!=digest:
            raise ValueError('Missing or changed evidence file '+name)
    if not record['files'] and any(c['status']=='pass' for c in record['cases']):
        raise ValueError('No retained evidence')
    if record['status'] != aggregate(record['cases']):
        raise ValueError('Inconsistent status')
    if hasattr(module, 'validate'):
        module.validate(record)


def brief(record):
    rows = [f"{record['key']} / {record['tool']} — {record['status'].upper()}"]
    for item in record['cases']:
        rows.append(f"  {item['status'].upper()} · {item['name']} — {item['detail']}")
    return '\n'.join(rows)


def without(key, detail):
    return dict(key=key,tool=TOOLS[key],status='skipped',
                cases=[dict(name='Coverage',status='skipped',detail=detail)])


def latest(key,archive=None):
    path = RESULTS / f'{key}.json'
    if not path.exists():
        return without(key, 'No completed run')
    try:
        saved = read(path)
        checksum = saved.pop('record_sha256')
        if fingerprint(saved)!=checksum or saved['key']!=key or saved['tool']!=TOOLS[key]:
            raise ValueError('Changed or mismatched run record')
        if key=='fab' and archive is not None and saved.get('archive_sha256')!=sha(archive):
            raise ValueError('The selected ZIP differs from the last verified archive')
        if any(c['status'] in ('disagreement','pass') for c in saved['cases']):
            verify_inputs(saved, importlib.import_module('case_'+key))
        elif saved['board_sha256']!=sha(PCB):
            raise ValueError('Stale board')
        return saved
    except Exception as exc:
        return without(key, 'Evidence unavailable or stale. '+str(exc)[:280])


def report(records):
    lines = ['# Secondary verification · engineering hold', '',
        '**Each result covers only the named case.** A missing, changed or incomplete result cannot clear a check. '
        'Keep the primary tests and release conditions in force.', '', f'Current PCB SHA-256 `{sha(PCB)}`.', '']
    for r in records:
        lines.extend([f"## {r['key']} · {r['status'].upper()}", ''])
        for c in r['cases']:
            lines.append(f"- **{c['name']}** {c['status'].upper()} — {c['detail']}")
        pin = r.get('pin',pins()[r['tool']])
        lines.extend(['',f"[{r['tool']}]({pin['url']}/tree/{pin['commit']}) by {pin['authors']}. "
                     f"Version {pin['version']}, commit `{pin['commit']}`, {pin['license']}. "
                     f"Preserve {', '.join(pin['notices'])}.",
                     '', r.get('method','The pinned project has no verified result here.'),''])
        if r.get('finished'):
            lines.extend([f"Run completed {r['finished']}. Board SHA-256 `{r['board_sha256']}`. "
                    f"Input list SHA-256 `{fingerprint(r['inputs'])}`. "
                    f"See `{r['key']}.json` for individual files and numerical results.",''])
    return '\n'.join(lines)+'\n'


def collect(archive=None):
    return [latest(k,archive) for k in TOOLS]


class Run:
    def __init__(self, key, archive=None):
        self.key = key
        self.tool = TOOLS[key]
        self.archive = archive
        self.path = RESULTS / f'{key}.json'
        base = OUT / 'runs'
        base.mkdir(parents=True, exist_ok=True)
        self.work = Path(tempfile.mkdtemp(prefix=key+'-',dir=base))
        self.data = dict(schema=SCHEMA, key=key, tool=self.tool, pin=pins()[self.tool],
                         started=timestamp(), board_sha256=sha(PCB), cases=[], files={}, inputs={},
                         python=platform.python_version(), host=platform.machine(),
                         git=subprocess.check_output(['git','-C',str(DESIGN),'rev-parse','HEAD'],
                                                    text=True).strip())
        self.files = []

    def case(self, name, status, detail, **metrics):
        if not name or not detail or status not in STATUS:
            raise ValueError('Missing case name, outcome or explanation')
        if any(c['name']==name for c in self.data['cases']):
            raise ValueError(f'Repeated case {name}')
        self.data['cases'].append(dict(name=name,status=status,detail=detail,**metrics))

    def retain(self, *paths):
        self.files.extend(paths)

    def store(self):
        self.data['status'] = aggregate(self.data['cases'])
        save(self.path, {**self.data,'record_sha256':fingerprint(self.data)})

    def execute(self):
        self.case('Run','skipped','Incomplete run')
        self.store()   # Invalidate an earlier pass even if the new process gets interrupted.
        self.data['cases'].clear()
        try:
            module = importlib.import_module('case_'+self.key)
            self.data['method'] = module.METHOD
            self.data['inputs'] = inputs(module)
            try:
                verify(self.tool)
            except FileNotFoundError as exc:
                self.case('Prerequisite','skipped', str(exc))
            else:
                with (self.work/'log.txt').open('w') as log:
                    self.log = log
                    module.run(self)
                self.retain(self.work/'log.txt')
                self.data['files'] = sources(self.files)
                self.data['status'] = aggregate(self.data['cases'])
                if any(c['status'] in ('pass','disagreement') for c in self.data['cases']):
                    verify_inputs(self.data,module)
        except Exception as exc:
            # An exception can never preserve a previous passing result.
            path = self.work/'failure.txt'
            path.write_text(traceback.format_exc())
            print(path.read_text()[-1800:])
            self.data['files'] = sources([path,*[p for p in self.files if Path(p).is_file()]])
            self.data['cases'] = [c for c in self.data['cases'] if c['status']!='pass']
            self.case('Execution','failed execution',f"{type(exc).__name__} — {str(exc)[:280]}")
        self.data['finished'] = timestamp()
        self.store()
        result = latest(self.key)
        print(brief(result),flush=True)
        return result
