"""Check whether a longer planned withdrawal preserves the shaped stop."""
from dataclasses import replace
import argparse
from .brake_stress import variation,extra_cases
from .brake_path import evaluate,choose


def change(t,rate):
    return replace(t,spec=replace(t.spec,retreat_mm=2.),brake=replace(t.brake,rate_h=rate))


def panel():
    # First 32 compare with the shorter displacement. Test both changes
    # against the unmodified input on another fixed 32 before reporting.
    for name,t in variation(64):
        if not name.startswith("soft"):continue
        i=int(name[4:])
        if i>=32:
            yield "test_original"+str(i),replace(t,brake=replace(t.brake,rate_h=60.))
        yield ("test" if i>=32 else "repeat")+str(i),change(t,1.)
    for name,t in extra_cases():
        yield "check_"+name,change(t,1.)
    for h in (12.,18.,24.,30.,36.):
        yield "location",change(choose(height=h),1.)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    evaluate(panel(),"brake_clear",p.parse_args().record)
