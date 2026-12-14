// Offline comparison of a single-axis current loop. The caller supplies
// coherent ADC windows, a centered encoder reading and a fresh command.
// There is no startup, device configuration or interrupt vector here.
typedef unsigned short sample;
typedef struct {
    float span, units, kp, ki, inverse_bus, cap_A, ff_V, predict;
    unsigned n, half, timer;
    short sine[4096];
    float zero[5]; // Sum to subtract from a window, in raw converter counts.
} Settings;
typedef struct {
    unsigned sequence, enable, angle, ready;
    int request_uA;
    int timed_span;
    unsigned age;
    sample raw[20][5];
} Measurements;
typedef struct {
    unsigned previous, fault, pending, observed;
    unsigned positions[4];
    float d_i,q_i;
} History;
typedef struct {
    unsigned pulse[3], stop;
    float d,q,vu,vv,vw;
} Result;

static inline float limit(float value,float cap) {
    return value>cap ? cap : value< -cap ? -cap : value;
}
static inline float sin16(const Settings *s,unsigned x) {
    return s->sine[((x+8u)>>4)&4095u]*(1.f/32767.f);
}

void current_step(const Settings *s,const Measurements *in,History *h,Result *out) {
    // A reset is a separate test fixture action. Latch a missed frame.
    out->stop=0;
    out->pulse[0]=out->pulse[1]=out->pulse[2]=0;
    out->d=out->q=out->vu=out->vv=out->vw=0.f;
    if(h->fault) {out->stop=h->fault;return;}
    if(!s->n || s->n>20 || s->half<100 || s->half>10000 ||
       !in->enable || in->ready!=31 || in->sequence!=h->previous+1u || in->angle>65535u)
        h->fault|=1u;
    if(h->fault) {out->stop=h->fault;return;}
    h->previous=in->sequence;
    // Settings are fixed for a trial. Every ADC must supply a usable
    // reading even if only one end of the window reaches the rail.
    int v[5]={0};
    unsigned bad=0;
    for(unsigned k=0;k<s->n;k++) {
        for(unsigned j=0;j<5;j++) {
            unsigned raw=in->raw[k][j];
            bad|=(raw-1u)>=4094u;
            v[j]+=(int)raw-2048;
        }
    }
    if(bad) h->fault|=2u;
    float phase[5];
    for(unsigned j=0;j<5;j++) {
        if(!(__builtin_fabsf(s->zero[j])<=4.f*s->n))h->fault|=64u;
        phase[j]=((float)v[j]-s->zero[j])*s->units;
    }
    float u=phase[0],v1=phase[1],w=phase[2];
    unsigned suspicious=0;
    for(unsigned j=0;j<2;j++) {
        float extra=phase[j+3];
        float delta=__builtin_fabsf(phase[j]-extra);
        float absolute=__builtin_fabsf(extra);
        if(delta>s->span*(328.f/32768.f)+absolute/16.f) suspicious|=1u<<j;
        if(delta>s->span*(1311.f/32768.f)+absolute/8.f) h->fault|=4u;
    }
    float norm=__builtin_fabsf(u)+__builtin_fabsf(v1)+__builtin_fabsf(w);
    if(__builtin_fabsf(u+v1+w)>s->span*(655.f/32768.f)+norm/128.f) suspicious|=4u;
    if(suspicious&h->pending) h->fault|=8u;
    h->pending=suspicious;
    if(h->fault) {out->stop=h->fault;return;}

    float a=(2.f*u-v1-w)/3.f;
    float b=(v1-w)*0.57735026919f;
    unsigned angle=in->angle;
    float c=sin16(s,angle+16384u),sn=sin16(s,angle);
    float q=b*c-a*sn, d=a*c+b*sn;
    out->d=d;out->q=q;
    // Four 50 us intervals. A displacement of half a turn is ambiguous.
    unsigned at=h->observed&3u;
    int movement=(int)((angle-h->positions[at]+32768u)&65535u)-32768;
    h->positions[at]=angle;
    if(h->observed<4u) movement=0;
    // Keep a rotating pointer even after years of control updates.
    h->observed=h->observed==7u?4u:h->observed+1u;
    if(movement>24576 || movement< -24576) {
        h->fault|=16u;out->stop=h->fault;return;
    }
    // A timer supplies the most recent four consecutive encoder periods.
    // INT_MAX selects the baseline estimate from frame positions instead.
    float distance=(float)movement;
    if(s->timer) {
        unsigned period=in->timed_span<0 ? 0u-(unsigned)in->timed_span : (unsigned)in->timed_span;
        if(period && (period<1200u || period>840000u ||
            (period<=31733u && in->age>period/2+14u))) {
            h->fault|=32u;out->stop=h->fault;return;
        }
        if(period==0 || in->age>=period) distance=0.f;
        else {
            unsigned width=period;
            if(in->age>period*5u/16u)width=4u*in->age-period/4u;
            // 4 edges * 7 pole pairs * 16 angle units *
            // 4 observation intervals * 8,400 clocks per control period.
            distance=(in->timed_span<0 ? -15052800.f : 15052800.f)/(float)width;
        }
    }
    const float demand=limit((float)in->request_uA*.000001f,s->cap_A);
    const float err=demand-q;
    const float accu_q=h->q_i+s->ki*err;
    const float accu_d=h->d_i-s->ki*d;
    const float q_v=accu_q+s->kp*err+distance*s->ff_V;
    const float d_v=accu_d-s->kp*d;
    // Rotate the voltage vector to the midpoint of the applied pulse.
    unsigned target=angle+(unsigned)(int)(distance*s->predict);
    c=sin16(s,target+16384u);sn=sin16(s,target);
    float alpha=c*d_v-sn*q_v,beta=sn*d_v+c*q_v;
    float x=alpha*s->inverse_bus;
    float y=(.86602540378f*beta-.5f*alpha)*s->inverse_bus;
    float z=(-.86602540378f*beta-.5f*alpha)*s->inverse_bus;
    float hi=x>y ? x : y,lo=x<y ? x : y;
    if(z>hi)hi=z;
    if(z<lo)lo=z;
    // Preserve direction when limiting voltage. Freeze the integrators
    // on a saturated update and leave at least 8 percent at each rail.
    float scale=1.f;
    if(hi-lo>.84f) scale=.84f/(hi-lo);
    else {h->d_i=accu_d;h->q_i=accu_q;}
    float center=.5f*(hi+lo);
    out->vu=.5f+(x-center)*scale;
    out->vv=.5f+(y-center)*scale;
    out->vw=.5f+(z-center)*scale;
    out->pulse[0]=(unsigned)(out->vu*s->half+.5f);
    out->pulse[1]=(unsigned)(out->vv*s->half+.5f);
    out->pulse[2]=(unsigned)(out->vw*s->half+.5f);
}
