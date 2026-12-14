"""Check the real Infineon package solid in the offline verification environment."""
import json
import sys
from tempfile import TemporaryDirectory
from inventory import ROOT,BOARD,DESIGN,HERE,digest,table,write
from part_evidence import need,read,verify_sha,LIVE

sys.path.insert(0,str(DESIGN/'independent'))
from cq_runtime import isolated,ENV,HOST,LOCK
from isolate import launch
from provenance import OUT

DOC=HERE/'step-sources.json'
MODEL=read(DOC)
SOURCE=DESIGN/'independent'/'sources.json'
WORK=OUT/'runs'/'switch-step'


def vetted():
    for ref in MODEL.values():
        verify_sha(ROOT/ref['path'],ref['sha256'])
    part=ROOT/MODEL['step']['path']
    payload=part.read_text(encoding='ascii')
    need(payload.startswith('ISO-10303-21;') and payload.strip().endswith('END-ISO-10303-21;')
         and 'AUTOMOTIVE_DESIGN' in payload and '=EXTERNAL' not in payload
         and payload.count('=MANIFOLD_SOLID_BREP(')==24 and '2024-04-01T18:36:37' in payload,
         'Check AP214 input')
    return part


def extract():
    source=vetted()
    WORK.mkdir(parents=True,exist_ok=True)
    with isolated() as mounts,TemporaryDirectory(dir=WORK) as tmp:
        launch('cadquery',['/input/step_faces.py'],tmp,env=ENV,timeout=150,
               mounts={**mounts,'/input/part.stp':source,'/input/step_faces.py':HERE/'step_faces.py'})
        from pathlib import Path
        record=read(Path(tmp)/'planes.json')
    record.update(source_sha256=digest(source),reader_sha256=digest(HERE/'step_faces.py'),
                  host=HOST,lock=digest(LOCK),cadquery=read(SOURCE)['cadquery'])
    need(len(record['solids'])==24,'STEP solid count')
    print('Body',record['box'],'Invalid solids',[t['i'] for t in record['solids'] if not t['valid']])
    write(WORK/'planes.json',record)
    return record


if __name__=='__main__':
    extract()
