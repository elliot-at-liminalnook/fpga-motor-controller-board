"""Test different motion choices before physical compression. Preserve hard denial."""
import json
import sys
from unittest.mock import patch
from . import diagnose_job as d
from revc.variants import unique

job=d.job
install=job.install
simulate=d.simulate
plain=d.make


def instrument(wd):
    install(wd)
    q=wd/'m4/reflex.hpp'
    q.write_text(unique(q.read_text(),'r.touch.seen>=2.;',
        '(r.touch.seen>=2. || std::lround(r.touch.seen*20.)>=int(watch.spec.contact_code));'))


def adjust(wd,tool,x):
    # No event information is supplied to the controller. Motion choices are
    # declared and fixed in the same contract as the trajectory.
    distance,variant,level=x[-1].split('_')
    def chosen(*args,**kwargs):
        result=plain(*args,**kwargs)
        return d.replace(result,trigger=float(level))
    with patch.object(d,'make',chosen):
        result=simulate(wd,tool,[*x[:-1],distance+'_'+variant])
    result['trial']['variation']=x[-1]
    result['trial']['hand_N']=float(level)
    for line in result['trace']:line['variation']=x[-1]
    return result


def run(requests):
    with patch.object(d,'simulate',adjust),patch.object(job,'install',instrument):d.run(requests)


if __name__=='__main__':run(json.loads(sys.argv[1]))
