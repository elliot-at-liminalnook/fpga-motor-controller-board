"""Coordinate the acceleration over a range of unknown takeoff heights."""
import argparse
from ..baseline import save,tab
from . import EVIDENCE
from .take_trade import trial
from .take_weight import Transfer
from .take_cases import conditions,FRESH

GLIDE=Transfer("roll",.00225,.30,.40,.24,True)
SHORT=Transfer("short",.00225,.26,.32,.12,True)
EASY=Transfer("easy",.00225,.62,.54,.70,True)
SWIFT=Transfer("swift",.00225,.19,.27,0.,True)


def main(record):
    rows=[]
    for i,k,mu,shape in conditions():
        levels=[(4.,GLIDE),(4.,SHORT),(4.,SWIFT)] if mu==.55 else [
                (4.,GLIDE),(4.,EASY),(4.5,SHORT),(4.5,SWIFT)]
        rows+=list(trial(i,k,mu,shape,FRESH,levels))
    save(EVIDENCE/"take_roll.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
