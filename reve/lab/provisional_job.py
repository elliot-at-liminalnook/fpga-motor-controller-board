"""Exercise the bounded and immediate policies under identical sensor schedules."""
import json
import sys
from unittest.mock import patch
from . import disturb_job as z

core=z.job.core
modes=core.MODES
challenge=z.challenge
prepare=z.prepare
review=z.d.review


def compare(wd,tool,x):
    action,mode=x[-1].rsplit('_',1)
    index=modes.index(mode)
    def send(c,unused,*args):return prepare(c,index,*args)
    def evaluate(c,t,i,unused,change,data,observed,s,metric,n):
        row,traces=review(c,t,i,index,change,data,observed,s,metric,n)
        # Use both actual current requests. Never infer policy from a row label.
        end=row['trip'] if row['trip']>=0 else row['frames']
        for k in ('h','e'):
            out=s['issue_'+k][:end]
            age=s['pending'][:end]
            issued=out.copy()
            want=s['plan_'+k][:end].copy()
            if mode=='taper':
                for j in z.np.flatnonzero(age):
                    held=j-int(age[j])
                    z.job.need(held>=0 and 1<=age[j]<=10,'pending history')
                    want[j]=int(int(issued[held])*(10-int(age[j]))/10.)
            z.job.need(z.np.array_equal(out,want),'wrong live command '+mode)
        row['checked_commands']=2*end
        return row,traces
    with patch.object(z,'prepare',send),patch.object(core,'results',evaluate):
        result=challenge(wd,tool,[*x[:-1],action])
    return result


if __name__=='__main__':
    with patch.object(z,'challenge',compare):z.run(json.loads(sys.argv[1]))
