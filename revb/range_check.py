"""Linear sensor sensitivity only. Independent fast detectors must survive clipping."""
import csv,sys
from pathlib import Path
from cases import H,check,ROOT
from measurement import adc,encode
import numpy as np

def run(complete=False):
    sample,flag=encode([-32769,-32768,32767,32767.6,32768,float('nan'),float('inf')],1,16)
    check(list(flag)==[True,False,False,True,True,True,True],'signed limits')
    check(list(sample)==[-32768,-32768,32767,32767,32767,0,0],'bounded conversion')
    groups=[]
    for name in ['loop-combined.csv','sense-combined.csv' if complete else 'sense-summary.csv']:
        with (ROOT/'evidence'/name).open() as f:
            groups.append([float(r['peak_A']) for r in csv.DictReader(f) if r['status']=='consistent'])
    check(list(map(len,groups))==[144,48 if complete else 47],'updated input coverage')
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('front total_gain full_scale_A amp_screen_A driver_A step_mA bias_ratio_max failures_648 pair_failures_144 stressed_failures stressed_pairs loop_over_144 tolerance_over_47'.replace('_47','_48' if complete else '_47').split())
    for front,gain in [(50,75),(50,65),(50,45),(20,75),(20,65),(20,60),(20,55),(20,50),(20,45),(20,40)]:
        a=adc(H,16,gain,front)
        stress=adc(H,16,gain,front,snr=89,inl=3)
        driver=3.0/(gain*H["shunt"])
        amp_span=2.3/(front*H["shunt"])
        step=6.6/65536/(H['shunt']*gain)
        def over(data):
            # Sensitivity to +2% gain and 0.25 mV input-referred residual.
            x=np.asarray(data)*1.02+.00025/H['shunt']
            return int(np.sum((x>=min(driver,amp_span))|encode(x,step,16)[1]|encode(-x,step,16)[1]))
        w.writerow([front,gain,step*32768,amp_span,driver,step*1e3,a['worst_bias_ratio'],a['failures'],a['pair_fail'],
                    stress['failures'],stress['pair_fail'],*(over(d) for d in groups)])
if __name__=='__main__':run('--complete' in sys.argv)
