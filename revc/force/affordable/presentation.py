"""Build the offline report from the audited tables and re-simulated traces."""
import argparse,json
import numpy as np
from . import audit as A, rescue as R, integrate as I
from .team.embed2.bench import ROOT
PAGE=ROOT/"docs/rev-c/force/affordable/INTEGRATED.html"


def trace(i):
    ps=R.reconstitute(i)
    y=R.event(ps,i)
    z=R.event(ps,i,shear=False)
    q=next(x for x in A.read("slides") if x["pair"]==i)
    I.check(R.P.health(y)["slide_mm"]==q["slide_mm"] and
            R.P.health(z)["slide_mm"]==q["no_shear_slide_mm"],"trace drift")
    s=slice(R.P.EVENT-800,R.P.EVENT+7001,20)
    return np.column_stack((1000*y.height[s],1000*z.height[s],y.command[s],
                            y.left[s],y.estimated[s],1000*y.travel[s])).round(4).tolist()


def render():
    report=A.report()
    I.save(I.ROOT/"audit.json",[report],False)
    report.update(traces={str(i):trace(i) for i in (1,64,85)},names=I.J.NAMES)
    text=(A.HERE/"joint.template").read_text()
    return text.replace("DATA_GOES_HERE",json.dumps(report,separators=(",",":"),allow_nan=False))


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    if cmd.parse_args().record:
        PAGE.write_text(render())
    else:
        I.check(PAGE.read_text()==render(),"interactive page changed")
