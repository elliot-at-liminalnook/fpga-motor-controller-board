"""Fresh, paired pressure changes with alternative travel and position sensing."""
import argparse

from .angle import Route
from .delicate import evaluate
from .observer import design

SEED=963167
# Emulate local use of TI's measured noise and computed angle delay.
# The T-format wire variant pays for a full reply and phase uncertainty.
LOCAL=Route("medium",.0033,20,16.,20000)
WIRE=Route("medium",.0033,20,90.25,16000)


def comparisons():
    for f,group in ((4.,"range"),(10.5,"fixtures")):
        for name,law,alter in (
            ("base","base",None),
            ("fixed","fixed",None),
            ("motion","motion",None),
            ("guide","motion",Route("medium")),
            ("angle","motion",Route("small",.0033,20,16.,20000)),
            ("local","motion",LOCAL),
            ("wire","motion",WIRE)):
            yield name+str(int(f)),dict(q=design(f,law),object_set=group,inputs=alter)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    evaluate("trim_adaptive",comparisons(),SEED,32,p.parse_args().record)
