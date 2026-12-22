"""Inject common hand errors ahead of the two arithmetic paths in the private fixture."""
import json
import sys
import numpy as np
from unittest.mock import patch
from . import early_job as e
from .early_job import d,job,unique

prepare=job.core.prepare
plain=e.plain
adjust=e.adjust
instrument=e.instrument


def sensors(wd):
    instrument(wd)
    q=wd/'plant/hand_stop.hpp'
    text=unique(q.read_text(),'struct HandStop {',
            'struct HandStop {\n    std::array<double,1600> disturbance{};')
    q.write_text(unique(text,'true_force*gain+bias,','true_force*gain+bias+disturbance.at(k),'))
    q=wd/'m4/arm_trial.cpp'
    q.write_text(unique(q.read_text(),'sensors.configure(std::cin);','''
        sensors.configure(std::cin);
        for(int k=0;k<finish/10;++k)require(bool(std::cin>>touch.disturbance.at(k)),"hand error");'''))


def challenge(wd,tool,x):
    distance,fault,threshold=x[-1].split('_')
    name=x[-2]
    data={}
    def apply(*args,**kwargs):
        c=plain(*args,**kwargs)
        if fault=='gain':return d.replace(c,multiplier=.89)
        if fault=='high':return d.replace(c,multiplier=1.11)
        return c

    def readings(*args,**kwargs):
        t,device=prepare(*args,**kwargs)
        count=t.frames//10
        idx=np.arange(count)
        rng=np.random.default_rng([178324,x[5]])
        noise=rng.normal(0.,.035,count)
        errors={
            'low':noise-.12, 'plus':noise+.12,
            'blur':noise, 'buzz':noise+.10*np.sin(idx*.37+.5),
            'burst':noise+.86*((idx>=130)&(idx<148)),
            'bogus':noise+1.3*((idx>=130)&(idx<148)),
            'stuck':noise+2.2*(idx>=130)}
        err=errors.get(fault,np.zeros(count))
        data.update(rms_N=float(np.sqrt(np.mean(err**2))),max_error_N=float(np.max(abs(err))))
        return d.replace(t,body=t.body+' '+' '.join(map(str,err))),device

    with patch.object(job.core,'prepare',readings),patch.object(e,'plain',apply):
        case=adjust(wd,tool,x)
    v=case['trial']
    assert v['case']==name
    v.update(data)
    v['air']=int(x[1]==58)
    v['unearned']=int(v['reported']>=0 and v['witness']>=0 and
                      (v['first_touch']<0 or max(v['reported'],v['witness'])<v['first_touch']))
    return case


def run(requests):
    with patch.object(e,'instrument',sensors),patch.object(e,'adjust',challenge):e.run(requests)


if __name__=='__main__':run(json.loads(sys.argv[1]))
