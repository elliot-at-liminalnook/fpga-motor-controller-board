"""Recover wheel electrical angle boundaries from marked turns and only available readings."""
from dataclasses import dataclass
import numpy as np
from . import coast
from .identify import require

TAU=2.*np.pi


def difference(x,y):
    return np.remainder(np.asarray(x)-y+np.pi,TAU)-np.pi


@dataclass(frozen=True)
class Edges:
    word:tuple
    center:tuple
    positive:tuple
    negative:tuple
    repeat:float
    error:float
    largest:float
    smallest:float
    trained:coast.Map

    def validate(self):
        require(.53<=self.smallest<=self.largest<=1.49,
                'Hall sector too wide or narrow. Inspect the mounting and the motor profile.')
        require(max(self.error,self.repeat)<=.12,
                'Hall changes did not repeat. Inspect signal timing, sensor retention and wiring.')
        return self


def edges(code,turn,trained):
    words=np.asarray(code)
    require(words.shape==turn.code.shape and words.dtype.kind in 'ui'
          and set(words.tolist())==set(range(1,7)),
          'Check all three Hall inputs. Record all six valid states over a complete turn.')
    after=np.nonzero(np.diff(words)!=0)[0]+1
    require(6*trained.pairs-1<=len(after)<=6*trained.pairs+1,
          'Wrong number of Hall transitions. Check the magnet count and cable.')
    alpha=trained.phase_sign*trained.axis(turn.code.astype(float)*TAU/65536.)
    arcs=difference(alpha[after],alpha[after-1])
    require(np.max(np.abs(arcs))<.18,'Capture intermediate samples or slow the rotation.')
    phase=alpha[after-1]+.5*arcs
    start=words[after-1];end=words[after]
    if turn.sign<0:start,end=end,start
    require(all((int(a)^int(b)).bit_count()==1 for a,b in zip(start,end,strict=True)),
            'Two Hall wires changed together. Check the sample timing and the harness.')
    return start,end,phase


def assess(training,hidden,ctx):
    """Each item is a Turn and the same number of Hall snapshots."""
    train=[x for x,_ in training]
    test=[x for x,_ in hidden]
    result=coast.review(train,test,ctx,'detail')
    require(not result.warning(ctx),result.warning(ctx))
    m=result.model
    require(m.pairs>=8,'This experiment needs at least eight pole pairs for repeated edges.')
    order={}
    observations={}
    for item in (training,hidden):
        for turn,signals in item:
            src,dst,theta=edges(signals,turn,m)
            for a,b,q in zip(src,dst,theta,strict=True):
                a,b=int(a),int(b)
                if item is training:order.setdefault(a,b)
                require(order.get(a)==b,'Hall order changed. Check for missed or crossed leads.')
                observations.setdefault((turn.sign,b,item is training),[]).append(float(q))
    line=[1]
    for k in range(6):line.append(order.get(line[-1],0))
    require(line[-1]==1 and sorted(line[:-1])==list(range(1,7)),
            'Invalid Hall cycle. Recover a complete six-state rotation.')
    pos=[];neg=[];error=repeat=0.
    for direction,dest in ((1,pos),(-1,neg)):
        for k in line[:-1]:
            t=observations.get((direction,k,True),[])
            z=observations.get((direction,k,False),[])
            require(len(t)>=2*m.pairs-2 and len(z)>=m.pairs-1,
                    'Insufficient observations at a Hall boundary. Repeat the marked turns.')
            value=np.angle(np.mean(np.exp(np.array(t)*1j)))
            dest.append(float(value))
            repeat=max(repeat,float(np.max(np.abs(difference(t,value)))))
            error=max(error,float(np.max(np.abs(difference(z,value)))))
    mid=np.asarray(neg)+.5*difference(pos,neg)
    arcs=difference(np.roll(mid,-1),mid)
    centers=difference(mid+.5*arcs,0.)
    # Positive and negative tables refer to the same physical boundary.
    # A negative crossing enters the preceding state.
    return Edges(tuple(line[:-1]),tuple(map(float,centers)),tuple(pos),tuple(neg),
                  repeat,error,float(max(arcs)),float(min(arcs)),m).validate()
