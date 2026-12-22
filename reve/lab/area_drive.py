"""Close the loop with per-edge voltage area from the absolute gate experiments."""
from . import volt_seconds as db,crossing as independent
from .crossing import f,c,p
from .forced import receipt,check,np,EVIDENCE,argparse,product
from .volt_seconds import replace,patch
from .records import OUT,digest

s=f.s
ct=s.ct
INPUTS=[*db.INPUTS,db.__file__,*independent.INPUTS,independent.__file__,__file__,
        'reve/lab/volt_area.hpp',EVIDENCE/'volt_seconds.json',EVIDENCE/'volt_seconds-edges.csv.gz',
        EVIDENCE/'crossing.json',EVIDENCE/'crossing-roots.csv.gz']
FRESH=range(12630,12638)
COLUMNS='edges total_uJ low_edge_V high_edge_V max_edge_A shortest_ns longest_ns sum_ns'.split()
PRIOR='switches[6*j+3*e]={open,j,1,up};'
PLAN="""
                if(equivalent::data.n){
                    switches[6*j+3*e]={open,j,3,up};
                    for(int m=1;m<3;++m)switches[6*j+3*e+m]={open,j,4,up};
                    continue;
                }
"""
WHERE='Transition e=switches[edge++];'
REDIRECT="""
                if(e.part==4)continue;
                if(e.part==3){
                    // The sensor and command can depend only on preceding motion.
                    double hold=equivalent::data.event(rail,amps[e.k],e.high);
                    need(hold>0. && hold<400.e-9,"event outside gate table");
                    e.at=now+hold;
                    e.part=0;
                    int cursor=--edge;
                    while(cursor+1<18 && switches[cursor+1].at<e.at) {
                        switches[cursor]=switches[cursor+1];++cursor;
                    }
                    switches[cursor]=e;
                    continue;
                }
"""
MODELS={}
GRID=np.ascontiguousarray(db.AMPS)
START=END=None


def compile_sim():
    meta=s.library()
    folder=OUT/'area_drive'
    folder.mkdir(exist_ok=True)
    images={}
    for name in ('trade.cpp','terminal.cpp','terminal.hpp','observer.hpp','bench.hpp','blend.hpp','carrier.h'):
        text=(OUT/'spectrum'/name).read_text()
        if name=='terminal.hpp':
            text='#include "../../lab/volt_area.hpp"\n'+s.f.a.changed(text,(PRIOR,PLAN+PRIOR),(WHERE,WHERE+REDIRECT))
        (folder/name).write_text(text)
        images[name]=digest(folder/name)
    path,build=s.r.build('area_drive',[folder/'trade.cpp'],shared=True)
    return path,dict(original=meta,replacements=images,binary=build)


def connect(path):
    global START,END
    s.connect()
    lib=ct.CDLL(str(path))
    s.t.ENTER=lib.try_fraction
    s.t.ENTER.argtypes=[ct.c_float]
    s.t.ENTER.restype=None
    s.f.BRANCH=p.connect(path)
    for fn,code in [('feed_start','START'),('feed_end','END')]:
        old=getattr(s.f,code)
        call=getattr(lib,fn)
        call.restype=old.restype
        call.argtypes=old.argtypes
        setattr(s.f,code,call)
    START=lib.voltage_model
    END=lib.voltage_result
    START.restype=END.restype=None
    v=ct.c_void_p
    START.argtypes=[ct.c_int,v,v,v,ct.c_int]
    END.argtypes=[v]
    source=c.tables('volt_seconds-edges')
    for mode in db.MODES:MODELS[mode]=np.ascontiguousarray(db.block(source,mode))


def profile(name):
    ref=p.c.learn.STAGES['G']
    if name in ('prior','original'):return ref
    return replace(ref,delay=35.e-9,gap=46./480.e6,rise=14.e-9)


def drive(job):
    name,index,speed,fraction,refine=job
    heat=np.zeros(10000)
    out=np.zeros(8)
    area=name in db.MODES
    if area:
        data=MODELS[name]
        START(len(GRID),GRID.ctypes.data,data.ctypes.data,heat.ctypes.data,len(heat))
    with patch.dict(p.c.learn.STAGES,{'G':profile(name)}):
        x,z,cmd,parts=s.f.prepare('confirmation',index,'M83',8,speed,call=49.9,factor_L=fraction)
        z=s.t.program(25,z)
        matrix=s.r.apply(cmd,8)
        wire=replace(s.equipment('ZU4','short','low',8),refine=refine)
        check(len(matrix)<=len(heat),'energy buffer')
        code,w,log,m,_=s.f.evaluate(wire,x,z,matrix)
    END(out.ctypes.data)
    count=len(w['peak'])
    if area:
        check(out[0]==18*count and abs(heat.sum()-out[1])<1.e-5,
              ('transition coverage',job,count,code,out))
    else:check(not out[0],'unintended edge')
    item=dict(mode=name,device=index,speed=speed,fraction=fraction,mesh=refine,code=code,count=count,
        peak=m['peak'],minimum=m['minimum'],maximum=m['maximum'],draw=m['draw'],reverse=m['reverse'],
        stable=int(m['minimum']>=40.4 and m['maximum']<=47. and max(m['draw'],-m['reverse'])<36. and
                   not code and m['peak']<72.),early=int(m['peak']>=f.balanced()['first']),
        **dict(zip(COLUMNS,out if area else ['']*8,strict=True)))
    check(count==len(matrix),'a stopped motion requires a separate review')
    j,k=parts['push']
    steady=slice(j+100,k)
    def rms(a):return np.sqrt(np.mean(a**2))
    target=matrix[steady,3]
    item.update(q_mean=w['q'][steady].mean(),torque=w['torque'][steady].mean(),
                ripple=s.amplitude(w['torque'][steady],speed,8,x.d.plant.machine.pairs,1),
                phase_rms=np.sqrt(w['rms_sum'][steady].mean()/3.),
                line_rms=np.sqrt(log['line2'][steady].mean()/s.DT),
                charge_W=log['source'][steady].mean()/s.DT,
                toggle_W=heat[steady].mean()*.02 if area else '',
                mean_request=target.mean(),error_A=rms(target-w['q'][steady]))
    item['stable']=int(item['stable'] and item['line_rms']<=30.)
    return item,w,log,matrix,heat,parts


def jobs():
    for i,speed,scale in [*f.JOBS,*product(FRESH,(-24.,24.),(1.,.55))]:
        for mode in ('prior','original','compact','small','full'):
            yield mode,i,speed,scale,1
            if i in (11540,12630) and mode in db.MODES:yield mode,i,speed,scale,3


def experiment(job):
    item,w,log,cmd,heat,parts=drive(job)
    history=[]
    if job[1:]==(12630,24.,.55,1):
        j=parts['push'][0]
        for n in range(j-10,j+200):
            history.append(dict(mode=job[0],tick=n-j,ms=(n-j)*.05,goal=cmd[n,3],q=w['q'][n],
                  peak=w['peak'][n],torque=w['torque'][n],line=log['line'][n],bus=log['terminal'][n],
                  gates_W=heat[n]*.02 if job[0]in db.MODES else ''))
    return [item],history


def run(record=False,workers=1):
    path,tool=compile_sim()
    connect(path)
    rows,history=s.a.collect(list(jobs()),experiment,workers)
    old=c.tables('forced-jobs')
    seen=0
    for a in rows:
        if a['mode']=='prior' and a['device'] not in FRESH:
            ref,=[t for t in old if all(float(t[k])==a[k]for k in ('device','speed','fraction'))]
            check(all(float(ref[k])==a[l]for k,l in [('peak','peak'),('low','minimum'),('high','maximum')]),
                  'historical motion')
            seen+=1
    check(seen==len(old),'prior coverage')
    files=p.cc.write('area_drive',[('cases',rows,True),('waves',history,True)],record)
    receipt('area_drive',INPUTS,dict(tool=tool,episodes=len(rows),compared=seen),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
