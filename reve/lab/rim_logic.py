"""Drive the FPGA from synchronized traffic while the recorder port toggles."""
import argparse
import csv
import gzip
from io import StringIO
from unittest.mock import patch
import numpy as np
from . import rim,compact
from .monitor_proof import Check,FORM,change
from .compact import full,EVIDENCE,compare,csv_text,receipt,f
from .records import check,digest,OUT

TOP='e_wheel'
FILES=[*full.SOURCES,'reduced.sv','rim.sv','wheel.sv']
BASE=[*compact.INPUTS,compact.__file__,__file__,f.RTL/'rim.sv',f.RTL/'wheel.sv',
      'docs/rev-e/RIM-TEST.md']
BENCH='rim_link.cpp'
FORMAL=FORM/'rim.svh'


def place(record=False):
    with patch.object(full,'TOP',TOP):
        rows,info=full.fit('rim',FILES)
    file=EVIDENCE/'rim-fit.csv'
    compare(file,csv_text(rows),record)
    receipt('rim_fit',BASE,info,record,[file])


def prove(record=False):
    body=f.plant(['rim.sv'])
    end=body.index('endmodule')
    code=body[:end]+FORMAL.read_text()+body[end:]
    def checkit(key,src,mode,expect='PASS'):
        return Check(key,src,'e_rim_step',mode,17,expect)
    cases=[checkit('distance',code,'prove'),checkit('cross',code,'cover'),
          checkit('larger',change(code,"grow>8'sd44","grow>8'sd55"),'bmc','FAIL'),
          checkit('ignore',change(code,'if(!valid || count','if(count'),'bmc','FAIL')]
    rows,info=f.proof(cases,'rim')
    file=EVIDENCE/'rim-formal.csv'
    compare(file,csv_text(rows),record)
    receipt('rim_formal',[*BASE,'reve/lab/monitor_proof.py',FORMAL],info,record,[file])


def motions():
    folder=OUT/'slot_data'
    folder.mkdir(exist_ok=True)
    native,build=rim.library()
    law=rim.v.laws()['tuned']
    requests=[]
    with gzip.open(EVIDENCE/'rim-trials.csv.gz','rt') as s:
        old={(int(r['index']),r['title']):r for r in csv.DictReader(s)}
    for i,titles in [(8540,['common','timing','locked','heated','motion','lost','second','beyond']),
                      (8551,['cold','impact','startup','late','bridge','reversed'])]:
        case=rim.b.sample('confirmation',i)
        noise=rim.b.noise('confirmation',i)
        _,body=rim.h.prepare(native[1],'confirmation',i,case)
        for t in rim.tests(i):
            if t.title not in titles:continue
            _,_,_,output=rim.mode(native[0],body,case,law,noise,t,i,'confirmation',False)
            stop,alarm=rim.independent(output)
            baseline=old[i,t.title]
            check(int(baseline['first'])==stop and int(baseline['proposal'])==alarm,'changed wheel')
            array=np.zeros((len(output),3),'u1')
            count=output[:,1].astype('u2')
            array[:,0]=count&255
            array[:,1]=count>>8
            array[:,2]=output[:,0].astype('u1')
            path=folder/f'{i}-{t.title}.bin'
            path.write_bytes(array.tobytes())
            requests.append((path,dict(name=path.stem,bytes=digest(path),observations=len(output),
                                       first=stop,alarm=alarm)))
    return requests,build


def run(record=False):
    inputs=[*BASE,*rim.INPUTS,rim.__file__,f.LAB/BENCH,'reve/controller/rim.h',
            EVIDENCE/'rim.json']
    exe=f.compile_model(TOP,FILES,BENCH,['-DREVE_TEST','-DRIM_TRACE'],['reve/controller/rim.h'])
    frames,build=motions()
    raw=f.simulate(exe,*(p for p,_ in frames),timeout=800)
    rows=list(csv.DictReader(StringIO(raw)))
    check(len(rows)==49+len(frames),'missing wire tests')
    for i,(p,entry) in enumerate(frames):
        row=rows[49+i]
        check(row['case']==f'trial_{i+1}' and int(row['observations'])==entry['observations'] and
              int(row['C_cause'])==entry['alarm'],'trace or fault changed')
        stop=int(row['C_period'])
        check((entry['first']-1)*3==stop if entry['first']>0 else stop==-1,'missed wheel decision')
        row['case']=p.stem
    file=EVIDENCE/'rim-port.csv'
    compare(file,csv_text(rows),record)
    receipt('rim_link',inputs,dict(version=f.version(),binary=digest(exe),reuse=build,
         observations=sum(int(r['observations']) for r in rows),cases=[v for _,v in frames]),record,[file])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('part',choices=('proof','fit','test'))
    ap.add_argument('--record',action='store_true')
    a=ap.parse_args()
    dict(test=run,proof=prove,fit=place)[a.part](a.record)
