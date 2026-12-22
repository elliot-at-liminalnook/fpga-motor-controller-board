"""Cross-check motion on the joint itself while two local sensors freeze during a landing."""
from . import land_check as b
from .land_check import (g,fl,s,l,o,ct,patch,replace,np,product,ROOT,OUT,
                        EVIDENCE,digest,receipt,json,check,first,argparse)
from .compile import build

INPUTS=[*b.INPUTS,b.__file__,__file__,'reve/lab/rack.c','reve/controller/rack.h',
         EVIDENCE/'land_check.json',EVIDENCE/'indexing-sources.json','docs/rev-e/RACK-TEST.md']
ANGLES=(250,350,500,750)
WIDTH=(120,160,200,240,280,320,400,500)
HOLD=(0,-1,300,440,640,1160,2400)
INITIAL=range(13400,13416)
FINAL=range(13460,13492)
SAVED=b.instrument
VOTE=FRAME=None
HEAD='rack'


def inject(body):
    change=s.f.a.changed
    base=SAVED(body)
    tap=OUT/'area_drive/rotary.hpp'
    original=tap.read_text()
    tap.write_text(change(original,
       ('inline thread_local bool lose_rotor;', 'inline thread_local bool lose_rotor; inline thread_local unsigned start;'),
       ('id>=settle+300u','id>=settle+permit_test::start')))
    return change(base,('namespace land {','''extern "C" void rack_time(unsigned n){permit_test::start=n;}
namespace land {'''),('permit.physical(i,', '''
        // Last raw angle, polarity normalized using the configured sign.
        unsigned signed_turn=electric.history[(electric.head-1u)&15u];
        if(motor.tracker->encoder_sign>0)signed_turn=(16384u-signed_turn)&16383u;
        permit_test::scope[i*sizeof(permit_test::Notes)/sizeof(double)+2]=signed_turn;
        permit.physical(i,'''))


def setup():
    global VOTE,FRAME
    with patch.object(b,'instrument',inject):
        plant=b.library()
    FRAME=ct.CDLL(str(OUT/'bin/arrival.so')).rack_time
    FRAME.argtypes=[ct.c_uint]
    FRAME.restype=None
    path,tool=build('rack',['reve/lab/rack.c'],c=True,shared=True)
    VOTE=ct.CDLL(str(path)).intercept
    VOTE.argtypes=[ct.c_uint,ct.c_void_p,ct.c_void_p,ct.c_uint,ct.c_uint,ct.c_void_p]
    VOTE.restype=ct.c_int
    return dict(plant=plant,check=tool)


def exposure(i,freeze,lot):
    def start(ctx,z,r,law):
        z,r,law=o.Boot.adapt(ctx,z,r,law)
        return z,r,replace(law,frozen=freeze)if freeze>0 else law
    FRAME(max(0,freeze))
    with patch.object(b.Event,'adapt',start):
        result,a=b.run_one(i,'both'if freeze>0 else 'arrival'if freeze<0 else 'normal',lot)
    n=result['n']
    raw=np.ascontiguousarray(a['word'],dtype=np.uint32)
    if freeze>0:check(n>freeze and np.all(raw[freeze:]==raw[freeze-1]),'real freeze')
    um=1.e6*a['travel']
    # Lever and travel are simulator truth for scoring and synthesis of a
    # separate optical stream only. The quarter turn ignores initial error.
    angle=20*12*(um-um[freeze-1])*1.e-6/result['lever'] if freeze>0 else np.zeros(n)
    if freeze>0:angle[:freeze]=0.
    return dict(i=i,freeze=freeze,lot=lot,n=n,um=um,word=raw,app=a['read_um'],r=result,
      angle=angle,beyond=first(abs(angle)>=np.pi/2),stroke=first(um>65000))


def compare(x,beam,pitch,extra):
    n=x['n']
    review=np.full((n,3),-1,'i4')
    stamp=VOTE(n,x['word'].ctypes.data,beam.ctypes.data,pitch,extra,review.ctypes.data)
    # Independent cumulative form using unwrapped displacement plus total
    # variation. At each sample compare against all earlier extrema.
    raw=(np.diff(x['word'].astype(np.int64))+8192)%16384-8192
    phase=np.choose(beam,[0,1,3,2])
    step=(np.diff(phase)+2)%4-2
    jump=(abs(raw)>96)|(abs(step)==2)
    lost=first(jump)
    total=4581*np.r_[0,raw.cumsum()]-1024*pitch*np.r_[0,step.cumsum()]
    diff=138*np.r_[0,abs(raw).cumsum()]
    up=total-diff
    down=-total-diff
    high=up-np.minimum.accumulate(up)
    low=down-np.minimum.accumulate(down)
    over=np.maximum(high,low)>(pitch+extra)*1024
    if lost>=0:over[lost+1]=True
    check(first(over)==stamp,'optical vote')
    end=n if stamp<0 else stamp
    check(np.array_equal(review[:end,0],high[:end])and np.array_equal(review[:end,1],low[:end]),
          'unwrapped discrepancy')
    return stamp,review


def gate(x,pitch,variant):
    # A sliding target. Four successive boundaries per pattern. Two
    # separate through-beams with offset, edge placement and phase scatter.
    rng=l.cohort.rng(x['lot'],x['i'],'assembly',58231)
    start=rng.uniform(-.5,.5)
    scale=1.+rng.uniform(-.005,.005)
    offset=rng.uniform(-45.,45.)
    cuts=np.arange(-64,360)
    shape=rng.uniform(-30.,30.,len(cuts))
    slow=rng.uniform(10.,50.)
    if variant=='skew':offset=190.
    if variant=='delay':slow=400.
    edges=(cuts+start)*pitch*scale+(cuts%2)*offset+shape
    # The two channels can exchange order on a badly misaligned assembly.
    # Each beam still crosses its own alternating slits in order.
    check(np.all(edges[2:]>edges[:-2]),'invalid slit width')
    # t_i is the start of the i-th period. Two stored optical samples
    # plus device latency. Interpolate only between previously completed states.
    t=np.arange(x['n'])
    z=np.interp(t-3.-slow/50.,t,x['um'],left=0.)
    a0=np.searchsorted(edges[::2],z,side='right')&1
    b0=np.searchsorted(edges[1::2],z,side='right')&1
    beam=np.ascontiguousarray(a0|(b0<<1),dtype=np.uint32)
    if min(np.diff(edges))>0:
        k=np.searchsorted(edges,z,side='right')%4
        check(np.array_equal(beam,k^(k>>1)),'reference strip')
    if variant=='silent'and x['freeze']>0:beam[x['freeze']:]=beam[x['freeze']-1]
    # Simple optical vane aligned with the half-millisecond joint measurement.
    a=np.interp(t-11.,t,x['um'],left=0.)
    threshold=2000.+rng.uniform(-250.,250.)
    marker=first((a>=threshold)&(x['app']<800)&(t%10==0))
    return beam,marker,slow,scale,offset,float(min(np.diff(edges)))


def inspect(x,variant,pitch,extra,keep=False,inputs=None):
    beam,marker,slow,scale,offset,small=gate(x,pitch,variant) if inputs is None else inputs
    j,view=compare(x,beam,pitch,extra)
    hot=x['freeze']>0
    def timely(k,h):return int(h>=0 and k>=0 and k+1<h)
    def before(k):return int(k>=0 and (not hot or k<x['freeze']))
    def votes(k,h):return int(h>=0 and not before(k)and timely(k,h))
    n=x['n']
    score=dict(index=x['i'],lot=x['lot'],freeze=x['freeze'],variant=variant,
         pitch=pitch,extra=extra,frames=n,peak=x['r']['peak_A'],clear=x['r']['clear'],
         angle=x['beyond'],stroke=x['stroke'],stamp=j,marker=marker,
         false=before(j),single_false=before(marker),reason=0 if j<0 else view[j,2],
         covers=votes(j,x['beyond']),travel=votes(j,x['stroke']),
         vane=votes(marker,x['beyond']),vane_travel=votes(marker,x['stroke']),
         us=slow,scale=scale,offset=offset,shortest_um=small,
         movement=max(abs(x['angle']))*180./np.pi)
    values=[]
    if keep:
        for k in range(n):
            if k<800 or k%10==0 or abs(k-j)<75 or abs(k-x['beyond'])<75:
                values.append(dict(index=x['i'],freeze=x['freeze'],variant=variant,frame=k,
                         um=x['um'][k],turn=x['word'][k],read=x['app'][k],pair=beam[k],
                         high=view[k,0],low=view[k,1],deg=x['angle'][k]*180./np.pi))
    return score,values

def evaluate(args):
    i,start,lot,selection=args
    x=exposure(i,start,lot)
    if selection is None:
        return [inspect(x,'base',p,v,inputs=obs)[0] for p in ANGLES
                for obs in [gate(x,p,'base')]for v in WIDTH],[]
    rows=[];signals=[]
    for mode in ('base','skew','silent','delay'):
        keep=i in (13460,13461) and start in (0,300,640) and mode in ('base','silent')
        result,trace=inspect(x,mode,*selection,keep=keep)
        rows.append(result);signals+=trace
    return rows,signals


def summary(rows,keys):
    result=[]
    for data,group in g.p.cc.group(rows,keys):
        def count(k):return int(sum(r[k]for r in group))
        margin=[50*(r['angle']-r['stamp']-1) if r['stamp']>=0 and not r['false']
                else -10**6 for r in group if r['angle']>=0]
        time=[50*(r['stroke']-r['stamp']-1)for r in group if r['travel']]
        result.append(dict(**data,n=len(group),false=count('false'),alarm=sum(r['stamp']>=0 for r in group),
            vane_false=count('single_false'),vane=count('vane'),vane_travel=count('vane_travel'),
            angle=len(margin),covers=count('covers'),miss=len(margin)-count('covers'),
            stroke=sum(r['stroke']>=0 for r in group),travel=count('travel'),
            min_us=min(margin,default=0),travel_us=min(time,default=0),
            peak_A=max(r['peak'] for r in group),clear=count('clear'),min_gap=min(r['shortest_um']for r in group)))
    return result


def rank(r):
    return (bool(r['false']),r['miss'],r['stroke']-r['travel'],-r['min_us'],-r['pitch'],-r['extra'])


def batch(record,workers,fresh,meta):
    inputs=list(INPUTS)
    if fresh:
        name='rack_fresh'
        inputs+=[EVIDENCE/'rack.json']
        selected=json.loads(inputs[-1].read_text())['results']['selected']
        jobs=list(product(FINAL,HOLD,['confirmation'],[selected]))
        rows,signals=s.a.collect(jobs,evaluate,workers)
        table=summary(rows,['variant','pitch','extra','freeze'])
        lines=summary(rows,['variant','pitch','extra'])
        files=[('cases',rows,True),('signals',signals,True),('times',table,False)]
    else:
        name='rack'
        jobs=list(product(INITIAL,HOLD,['selection'],[None]))
        rows,_=s.a.collect(jobs,evaluate,workers)
        lines=sorted(summary(rows,['variant','pitch','extra']),key=rank)
        check(not lines[0]['false'],'no valid optical candidates')
        selected=[lines[0][k]for k in ('pitch','extra')]
        files=[('cases',rows,True)]
    logs=g.p.cc.write(name,files+[('summary',lines,False)],record)
    receipt(name,inputs,dict(build=meta,selected=selected,physical=len(jobs),comparisons=len(rows)),record,logs)
    print(lines[0])


def run(record=False,workers=1,fresh=False,both=False):
    check(not(fresh and both),'choose either --both or --fresh')
    meta=setup()
    batch(record,workers,fresh,meta)
    if both:batch(record,workers,True,meta)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--fresh',action='store_true')
    cli.add_argument('--both',action='store_true')
    run(**vars(cli.parse_args()))
