#ifndef REVE_RACK_H
#define REVE_RACK_H
/* Monitor a 12:1, 140 mm translating axis only. Sample the independent
   apertures at 20 kHz. A valid input is not proof of sensor health.
   Any output other than zero vetoes. There is no reset on this interface. */
typedef struct {
    unsigned tick,fault,last,phase,pitch,extra;
    int up,down;
} EXRack;
enum { EX_INPUT=1,EX_STATE=2,EX_JUMP=4,EX_MOTION=8 };
static inline unsigned ex_compare(EXRack *s,unsigned tick,unsigned valid,unsigned turn,
                                  unsigned beam,unsigned pitch,unsigned extra){
    if(!s)return EX_INPUT;
    if(s->fault)return s->fault;
    if(valid!=1u || tick>=8000 || tick!=s->tick || turn>=16384 || beam>=4 ||
       (pitch!=250 && pitch!=350 && pitch!=500 && pitch!=750) ||
       extra<120u || extra>500u)return s->fault=EX_INPUT;
    int allowance=(int)(pitch+extra)*1024;
    if(s->up<0 || s->down<0 || s->up>allowance || s->down>allowance ||
       s->last>=16384u || s->phase>3u ||
       (tick && (s->pitch!=pitch || s->extra!=extra)))return s->fault=EX_STATE;
    unsigned now=beam^(beam>>1u);
    if(tick){
        int count=(int)turn-(int)s->last;
        if(count>8191)count-=16384;
        if(count< -8192)count+=16384;
        unsigned motion=(now-s->phase)&3u;
        // 96 shaft counts correspond to about 0.43 mm in 50 us.
        if(motion==2u || count>96 || count< -96)return s->fault=EX_JUMP;
        int edge=motion==1u?1:motion==3u?-1:0;
        // Q10 micrometres. Allow 3% mismatch per measured shaft step.
        int delta=4581*count-1024*(int)pitch*edge;
        int pay=138*(count<0?-count:count);
        int a=s->up+delta-pay,b=s->down-delta-pay;
        if(a>allowance||b>allowance)return s->fault=EX_MOTION;
        s->up=a<0?0:a;s->down=b<0?0:b;
    }
    s->last=turn;s->phase=now;s->pitch=pitch;s->extra=extra;
    s->tick++;
    return 0;
}
#endif
