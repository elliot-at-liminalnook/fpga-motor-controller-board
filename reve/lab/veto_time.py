"""Replay a complete identity, observation, current and motion decision on both Arm cores."""
from . import endpoint as e, observations as obs, rack as r
from .endpoint import thumb, patch, cc, argparse, struct, EVIDENCE, receipt, check
from .observations import ct,build
import math

TASK='reve/lab/veto_time.c'
HEADERS=['reve/controller/'+m+'.h' for m in ('land_check','standing','observation','rack')]
INPUTS=[*obs.INPUTS,*r.INPUTS,TASK,*HEADERS,obs.__file__,r.__file__,__file__,
        EVIDENCE/'rack_fresh.json','docs/rev-e/VETO-TIME-TEST.md']
ROLE=e.s.Role(session=7021,first=4294960000,axis=17,profile=83,duration=2000)
STATE=192


def initial():
    sensor=struct.pack('<Q8I',ROLE.first-500,1247,4,1,500,495,505,0,0)
    return (sensor+bytes(ROLE.code())).ljust(STATE,b'\0')


def record(i,word,beam,readout,goal,value):
    j=i//10
    cmd=e.s.exchange(ROLE,j,delay=334).arrange()
    cmd.local=cmd.time
    event=cmd.time-500
    sensor=struct.pack('<QQII',cmd.time,event,1,32)
    sensor+=obs.packet(event,j+1,4,1247,values=(int(readout),0,0,0))
    return bytes(cmd)+sensor+struct.pack('<4Iii',i,word,beam,1,int(goal),int(value))


def image(frames,profile):
    check(not profile,'extra bytes')
    data=[thumb.HEADER.pack(0x414d3445,len(frames),4,168,STATE,8)]
    for kind,_,wire,start,end,out in frames:
        data.extend((struct.pack('<I',kind),wire,start,bytes(8),end,out))
    return b''.join(data)


def native():
    path,info=build('veto_time',[TASK],c=True,shared=True)
    fn=ct.CDLL(str(path)).entry
    fn.argtypes=[ct.c_void_p]*4
    fn.restype=None
    def run(name,input_data,previous):
        state=ct.create_string_buffer(previous,STATE)
        answer=ct.create_string_buffer(8)
        check(len(input_data)==168,'veto inputs')
        fn(None,bytes(input_data),state,answer)
        return 0,name,bytes(input_data),previous,state.raw,answer.raw
    return run,info


def emulate(frames):
    with patch.object(e,'image',image):
        return e.costs(frames,TASK,HEADERS,prefix='veto_time')


def capture(fn,i,fault):
    original=r.b.run_one
    active={}
    def tap(*args):
        y,a=original(*args)
        active.update(a)
        return y,a
    with patch.object(r.b,'run_one',tap):
        x=r.exposure(i,fault,'confirmation')
    inputs=r.gate(x,250,'base')
    result,_=r.inspect(x,'base',250,240,inputs=inputs)
    stamp=result['stamp']
    check((stamp>=fault if fault else stamp<0),'optical attribution')
    words=inputs[0]
    state=initial()
    frames=[]
    j=-1
    for k in range(min(x['n'],stamp+1 if stamp>=0 else 800)):
        data=record(k,x['word'][k],words[k],x['app'][k],active['request'][k],active['issued'][k])
        raw=bytearray(data)
        kind='joint' if k%20==0 else 'measure' if k%10==0 else 'between'
        def compare(test,code,reason):
            record=fn(test+f'_{i}_{fault}_{k}',raw,state)
            check(struct.unpack('<II',record[-1])==(int(code),int(reason)),(test,k,code,reason,record[-1]))
            frames.append(record)
        if k==0:
            raw[40]^=1
            compare('first',2,0)
            raw[40]^=1
        if k in (20,60,300):
            for kind2,idx,issue,amount in (
                   ('damage',112,4,1),('host',40,0,1),('stop',156,64,1),
                   ('target',160,16,64),('issued',164,32,64)):
                raw[idx]^=amount
                compare(kind2,issue,0)
                if kind2=='host':
                    # A damaged renewal is ignored. The earlier lease remains
                    # valid to its original deadline and cannot be revived there.
                    other=frames[-1][-2]
                    check(struct.unpack_from('<I',other,112)[0]==1,'renewal was accepted')
                    if k==20:
                        for t in range(k+1,k+21):
                            alternate=record(t,x['word'][t],words[t],x['app'][t],
                                             active['request'][t],active['issued'][t])
                            test=fn(f'expiry_{i}_{fault}_{t}',alternate,other)
                            check(struct.unpack('<II',test[-1])==(2 if t==k+20 else 0,0),
                                    'expiry precedence')
                            other=test[-2]
                            frames.append(test)
                raw[idx]^=amount
        compare(kind,active['reason'][k],result['reason']if k==stamp else 0)
        state=frames[-1][-2]
        check(struct.unpack_from('<i',state,136)[0]==active['estimate'][k],'shaped current')
        j=k
    check(stamp<0 or j==stamp,'missed trigger')
    return frames


def costs(rows):
    values=[]
    for key,group in cc.group(rows,['cpu','path']):
        part={col:max(v[col]for v in group)for col in ('instructions','table','busy','divides')}
        cycles=(part['busy']*6+4)//5+160
        values.append(dict(**key,n=len(group),**part,charged=cycles,minimum_MHz=math.ceil(cycles/40),
             room_80_us=40-cycles/80,room_160_us=40-cycles/160,room_480_us=40-cycles/480))
    return values


def run(record=False):
    info=r.setup()
    fn,meta=native()
    frames=[]
    for i in (13460,13461):
        for f in (0,300,640):
            frames+=capture(fn,i,f)
    timed,tools=emulate(frames)
    for row in timed:row['path']=row['test'].split('_')[0]
    summary=costs(timed)
    files=cc.write('veto_time',[('costs',timed,True),('summary',summary,False)],record)
    receipt('veto_time',INPUTS,dict(plant=info,native=meta,arm=tools,checks=len(frames)),record,files)
    for row in summary:print(row)


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--record',action='store_true')
    run(**vars(cmd.parse_args()))
