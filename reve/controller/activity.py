"""Fixed comparisons at each prospective boundary. The first flag withdraws a vote."""
from dataclasses import dataclass

import numpy as np
from . import checks as g,adjacent as a

# Alarm mask, captured even if more than one input fails in the same observation.
PRIMARY,RETURN,CURRENT,BACKUP,ANG12,ANG48,ABS,RATES,JUMP,STUCK=tuple(1<<j for j in range(10))


@dataclass(frozen=True)
class Design:
    name:str
    angle:str
    duplicated:int
    history:bool=True


PROFILES=(
    Design('baseline','indexed',2,False),
    Design('index','indexed',2),
    Design('count','changes',2),
    Design('one','changes',1),
    Design('shaft','changes',0),
    Design('electrical','none',2),
    Design('cheap','none',0),
)


def features(signals,samples):
    m=g.checks(signals)
    b=a.indicators(signals,samples)
    return dict(**m,**b,absolute=g.distance(signals.optical,signals.angle),
                copy1=signals.backup_bad[:,0],copy2=signals.backup_bad[:,:2].any(axis=1))


def flags(f,p):
    r=f['primary'].astype(np.int64)*PRIMARY
    r|=(f['watch']>(72 if p.history else 48))*RETURN
    if p.duplicated:
        lost=f['copy'+str(p.duplicated)]
        r|=lost*BACKUP
        r|=(~lost & (f['channels'+str(p.duplicated)]>144))*CURRENT
    if p.angle!='none':
        if p.history:
            r|=(f['travel12']>1536)*ANG12
            r|=(f['travel48']>1536)*ANG48
            if p.angle=='indexed':r|=(f['absolute']>4608)*ABS
        else:r|=(f['relative']>1280)*ANG12
    if p.history:
        r|=(f['coincidence']>1408)*RATES
        r|=(f['jump']>96)*JUMP
        r|=(f['motion_flat']>640)*STUCK
    return r
