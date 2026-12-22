# hostile lab: own units, moments, shares; extra fault forms. Runs only in the scratch mirror.
import sys, json, math, os, copy
R=os.path.dirname(os.path.abspath(__file__))+'/r'; sys.path.insert(0,R)
from independent.commercial.studies.weakout import joint as J
import numpy as np
S,W,L=J.S,J.W,J.L
L_build=L.build
assert str(J.WORK).startswith(R)
_h=[(a,b) for a,b in L.SWAP['joint.hpp']]
def ed(a,b):
    global _h
    k=[i for i,(x,y) in enumerate(_h) if y.count(a)==1]; assert len(k)==1,(a,len(k)); i=k[0]; _h[i]=(_h[i][0],_h[i][1].replace(a,b))
# rot: turn the wrong voltage by this electrical angle. stub: the output stage goes on although the program declared a fault. scale: program's own voltage times this
ed('double told_t = -1;' if any('double told_t = -1;' in y for _,y in _h) else 'loop_off = 0, told_t = -1;','loop_off = 0, told_t = -1, w_rot = 0, w_stub = 0, w_scale = 0; ')
ed('if (told_t < 0) { told_t = t; if (const char *say = getenv("SAY")) { bm_tele z{}; api->telemetry(&z); FILE *f = fopen(say, "a"); fprintf(f, "%s %d %.1f\\n", kind.c_str(), z.fault, i_peak); fclose(f); } } return; }','if (told_t < 0) told_t = t; if (w_stub == 0) return; x.enable = 1; } if (w_scale != 0) { double m = (x.duty[0] + x.duty[1] + x.duty[2]) / 3; for (int l = 0; l < 3; ++l) x.duty[l] = std::clamp(.5 + w_scale * (x.duty[l] - m), 0., b.max_duty); return; }')
ed('double a = P.elec(P.th), v = wild * .95','double a = P.elec(P.th) + w_rot, v = wild * .95')
ed('mon_load(c, seed, h);','mon_load(c, seed, h); w_rot = c.num("w_rot", 0); w_stub = c.num("w_stub", 0); w_scale = c.num("w_scale", 0);')
L.SWAP={**L.SWAP,'joint.hpp':_h}
def one(way,unit,ratio,motion,t,share,fault='live_full',noise=None,brake=.032,wire=True,js={},push=None,cfg={},stream='confirmation',keep=False,supx={}):
    J.gear('heavy',ratio); u=S.unit(stream,unit,'heavy'); sup=dict(brake_s=brake,grip_s=brake,**supx)
    if wire: sup['fault_wire_s']=J.J0.J.WIRE
    c=W.broken('heavy',J.WAYS[way][0],u,motion,t,'nothing' if fault else 'healthy stop',0,sup=sup,**({'push':push} if push else {}))
    if fault: c['faults']=[dict(type=fault,joint=0,t=c['faults'][0]['t'],**({'value':share} if share is not None else {}))]
    t0=W.r_time(c); J.dress(c,way); x=c['joints'][0]; x.update(js)
    if noise is not None: x['sense']['noise_codes']=noise
    x['config'].update(cfg)
    r=S.run(c)
    if r.err: return dict(way=way,unit=unit,error=r.err)
    z=W.score('heavy',c,r,0,t0); T=r.tr; k=T['t']>=t0-1e-9; q=T['q'][k][:,0]; p=T['qplan'][k][:,0]
    told=r['told_t'][0]; m=r['mon_t'][0]
    o=dict(way=way,unit=unit,ratio=ratio,motion=motion,t=round(t0,4),share=share,past=z['hand_mm'],travel=math.degrees(np.abs(q-q[0]).max())*0+z['travel_deg'],low=400*float(q.min()),high=400*float(q.max()),q0=400*float(q[0]),own=1e3*(told-t0) if told>=0 else None,why=z['why'],ended=z['notice_ms'],mon=[n for i,n in enumerate(J.NAMES) if int(r['mon_why'][0])>>i&1] if m>=0 else None,code=r['drive_fault'],peak=z['i_peak'],vpk=float(np.abs(T['qd'][k][:,0]).max()),offt=None if r['gates_off_t'][0] is None else 1e3*(r['gates_off_t'][0]-t0))
    return (o,r,c) if keep else o
CH,AS,VO,BO,OU,RE,EM,NM=J.MAIN
def draw(i):
    g=np.random.default_rng([90210,i]); mo=('lift','lower','hold')[i%3]; lo,hi=dict(lift=(.24,.46),lower=(.24,.47),hold=(.3,.5))[mo]
    return mo,float(g.uniform(lo,hi)),('8:1','15:1')[(i//3)%2],g
def pool(jobs,f,n=4):
    from concurrent.futures import ProcessPoolExecutor
    L.build()
    with ProcessPoolExecutor(n) as ex: return list(ex.map(f,jobs,chunksize=4))
L.build()
