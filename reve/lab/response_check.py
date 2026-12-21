"""Challenge the development calibration on differently shaped converters."""
import argparse
from . import relative as lab
from .records import EVIDENCE,compare,csv_text,receipt,check


def run(record=False):
    rows=[]
    for job,kind in [('P','fast'),('H','fast'),('H','hall'),('P','hall')]:
        for i in range(64):
            rows.extend(lab.unit(i,job,kind,'challenge',True))
    output=[]
    summary=lab.summarize(rows)
    for name,data in [('response',summary),('response-devices',rows)]:
        path=EVIDENCE/(name+'.csv')
        compare(path,csv_text(data),record)
        output.append(path)
    check(len(rows)==5376,'missing challenge')
    receipt('response',[*lab.INPUTS,__file__,EVIDENCE/'calibration.json'],
        dict(lot='challenge',index=[0,63],shape='interpolated knots, every 16 codes',
             questions=['Retain accuracy on another ADC shape?','Preserve refusals?']),
        record,output)
    for r in summary:
        if r['job']=='H' and r['channel']=='fast' and r['degC']!=0:
            print(r['degC'],r['method'],r['refused'],r['all_good'],r['misses'],r['median_rmse_mA'])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(ap.parse_args().record)
