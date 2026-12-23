#!/usr/bin/env python3
"""Export one matched before/after contact from the recorded bump test to src/arm.json.

Pair 53 is used because its peaks (27.1 and 12.7 N) are close to the medians of all 32 pairs (25.7 and 13.0 N).
Needs the large local recordings in revc/out/force, which are not in git. src/arm.json is kept so the site builds without them."""
import csv,json,statistics as st,sys
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[2]; E=R/'revc/force/evidence'; S=Path(__file__).resolve().parent.parent/'src'
sys.path.insert(0,str(R)); from revc.held import data_hash
rows={r['group']:r for r in csv.DictReader(open(E/'brake_clear.csv'))}; runs={r['case']:r for r in json.load(open(E/'brake_clear.json'))['runs']}
a=[rows[f'test_original{i}'] for i in range(32,64)]; b=[rows[f'test{i}'] for i in range(32,64)]
med=lambda x:st.median(float(r['peak_N']) for r in x)
assert (round(med(a),1),round(med(b),1))==(25.7,13.0),'typical peaks changed'
STEP,FROM=10,900   # one point every 0.5 ms; frames are 0.05 ms
out=dict(ms=STEP*.05,object=float(rows['test53']['height_mm']))
for name,r in (('before',rows['test_original53']),('after',rows['test53'])):
    z=np.load(R/f"revc/out/force/brake_clear/{r['case']}.npz"); assert abs(z['peak'].max()-float(r['peak_N']))<1e-6
    assert {k:data_hash(z[k].tobytes()) for k in z.files}==runs[int(r['case'])]['signals'],'recording differs from its saved fingerprint'
    n=len(z['j']); idx=range(FROM,n,STEP)
    out[name]=dict(arm=[round(z['base'][i]*1e3,2) for i in idx],tip=[round(z['face'][i]*1e3,2) for i in idx],
      force=[round(float(z['peak'][i:i+STEP].max()),2) for i in idx],off=(int(r['trip'])-FROM)//STEP if int(r['trip'])>=0 else -1,peak=round(float(r['peak_N']),2))
    print(name,'points',len(idx),'peak N',out[name]['peak'],'lbf',round(out[name]['peak']/4.44822,2),'end force',out[name]['force'][-1],'gap at end mm',round(out['object']-out[name]['tip'][-1],2),'off',out[name]['off'],'max arm',max(out[name]['arm']))
json.dump(out,open(S/'arm.json','w'),separators=(',',':'))
