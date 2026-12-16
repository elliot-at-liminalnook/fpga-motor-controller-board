// Independent two-axis command estimate for one authorised, short arm move.
// No access to a servo target, a drive's internal state or simulation truth.
// Arithmetic test only. A separate interlock must check liveness on every
// PWM update, even if this program or its clock stops.
typedef struct {
    unsigned session, key, length;   // local plan identity and 500 us steps
    unsigned duration, cruise;       // 500 us periods
    unsigned reaction, progress, contact_code;
    float distance, retreat, frequency, upper_amp;
    float h0, he0, e0, g0, g1;       // horizontal inertia matrix and gravity
} Mandate;

typedef struct {
    unsigned session, key, slot, expires, presence;
    unsigned joint_id, hand_id, h, e, force;
} Reading;

typedef struct {
    unsigned slot, cause, captured, progress_index;
    int h, e, locked_h, locked_e;
    float vh, ve;
    // Recent end-point travel. Geometry refers to the small-angle model.
    int past[8];
    float goal[8];
} PolicyState;

typedef struct {
    unsigned stop, retreat, through;
    int shoulder, elbow;
    float q, r, h, e;
} Predicted;

#define ALWAYS static inline __attribute__((always_inline))
#define RAD_PER_COUNT (0.00009587379924285257f)
#define PI2 (6.283185307179586f)

typedef struct {float q,v,a;} Path;

// Integrate the specified speed as an independent piecewise polynomial.
// The positive shoulder and elbow excursions have a fixed 2 to 1 ratio.
// Mirror about the midpoint to avoid cancellation near the end.
ALWAYS Path schedule_point(const Mandate* p, int k) {
    Path y={0.f,0.f,0.f};
    if(k<=40)return y;
    k-=40;
    int d=(int)(p->cruise ? p->cruise:p->duration);
    int sign=1;
    if(k>=d) {
        if(p->cruise || k<=d+50){y.q=p->distance;return y;}
        k-=d+50;
        if(k>=d)return y;
        sign=-1;
    }
    int second=k+k>d;
    int n=second?d-k:k;
    if(p->cruise) {
        float v=p->distance*2000.f/(float)(d-40);
        if(n>=40) {
            y.q=v*(float)(n-20)*.0005f;
            y.v=v;
        } else {
            float s=(float)n*.025f;
            y.q=v*.01f*s*s*s*(2.f-s);
            y.v=v*(s*s)*(3.f-2.f*s);
            y.a=v*300.f*s*(1.f-s);
        }
    } else {
        float t=(float)n/(float)d;
        float z=t*(1.f-t),rate=2000.f/(float)d;
        y.q=p->distance*t*t*t*(10.f-t*(15.f-6.f*t));
        y.v=30.f*p->distance*rate*z*z;
        y.a=60.f*p->distance*(rate*rate)*z*(1.f-2.f*t);
    }
    if(second) {y.q=p->distance-y.q;y.a=-y.a;}
    if(sign<0) {y.q=p->distance-y.q;y.a=-y.a;y.v=-y.v;}
    return y;
}

ALWAYS unsigned valid_mandate(const Mandate* p) {
    // Numerical domain of this particular offline policy, not ratings.
    return p->session && p->key && p->length>40u && p->length<=800u &&
        p->duration>=80u && p->duration<=300u &&
        (!p->cruise || (p->cruise>=80u && p->cruise<=700u)) &&
        p->reaction<=2u && (!p->progress || p->progress==25u || p->progress==70u) &&
        p->contact_code && p->contact_code<=1000u &&
        p->distance>0.f && p->distance<=.08f &&
        p->retreat>=0.f && p->retreat<=.01f &&
        p->frequency>=3.f && p->frequency<=30.f && p->upper_amp>0.f && p->upper_amp<=60.f &&
        p->h0>0.f && p->h0<3.f && p->e0>0.f && p->e0<1.f && p->he0>0.f &&
        p->e0*p->h0>p->he0*p->he0 && p->g0>p->g1 && p->g1>0.f && p->g0<100.f;
}

ALWAYS unsigned check_sample(const Mandate* p,const Reading* a,const PolicyState* m) {
    if(!valid_mandate(p))return 1u;
    if(a->session!=p->session || a->key!=p->key)return 2u;
    if(a->slot!=m->slot || a->slot>=p->length || a->slot>=a->expires ||
       a->expires>p->length || a->expires-a->slot>4u)return 4u;
    // IDs start at 1. The initial joint word is the trusted origin 0.
    if(a->presence!=31u || a->joint_id!=a->slot || a->hand_id!=a->slot+1u)return 8u;
    if(a->h>65535u || a->e>65535u || a->force>1000u ||
       (!a->slot && (a->h || a->e)))return 16u;
    return 0u;
}

ALWAYS int signed_angle(unsigned raw) {
    return (int)((raw+32768u)&65535u)-32768;
}

ALWAYS int code(float x) {
    return (int)(x+(x<0.f?-.5f:.5f));
}

ALWAYS float motor(float torque,float travel,float efficiency,float k,float limit,float rise) {
    // Rotary friction estimate uses the direction of intended travel.
    float pos=torque<0.f?-travel:travel;
    if(pos>1.f)pos=1.f;
    if(pos< -1.f)pos=-1.f;
    float v=pos>=0.f ? (1.f-pos)+pos/efficiency : (1.f+pos)-pos*efficiency;
    float amps=(rise*v/k)*torque;
    return amps>limit?limit:amps< -limit?-limit:amps;
}

ALWAYS float c1(float a) {
    // 1 - cos(a) in the short movement domain.
    float b=a*a;
    return b*(.5f-b*(1.f/24.f-b/720.f));
}

ALWAYS float sn(float a) {
    float b=a*a;
    return a*(1.f-b*(1.f/6.f-b/120.f));
}

void evaluate_policy(const Mandate* p,const Reading* a,PolicyState* m,Predicted* y) {
    y->shoulder=y->elbow=0;
    y->q=y->r=y->h=y->e=0.f;
    y->retreat=y->through=0u;
    if(!m->cause)m->cause=check_sample(p,a,m);
    y->stop=m->cause;
    if(y->stop)return;
    int h=signed_angle(a->h),e=signed_angle(a->e);
    if(h>1536 || h< -1536 || e>1536 || e< -1536 || m->progress_index>7u) {
        y->stop=m->cause=32u;
        return;
    }

    Path path=schedule_point(p,(int)a->slot);
    if(!m->captured && p->reaction) {
        unsigned n=m->progress_index;
        int got=h*5+e*2;
        float wanted=path.q*480.f;
        float ahead=wanted-m->goal[n];
        int stalled=p->progress && a->slot>=8u && wanted>=1.f && ahead>=.30f &&
            (float)(got-m->past[n])*(8000.f*RAD_PER_COUNT)<=(float)p->progress*ahead;
        m->past[n]=got;
        m->goal[n]=wanted;
        m->progress_index=(n+1u)&7u;
        if(a->force>=p->contact_code || stalled) {
            m->locked_h=h;
            m->locked_e=e;
            m->captured=a->slot+1u;
        }
    }

    // Constant-coefficient inverse dynamics. First compute the requested
    // acceleration vector, then apply gravity, inertia and velocity coupling.
    const float alpha=0.2099187170622444f; // 1-exp(-2 pi 75 Hz / 2000 Hz)
    m->vh=(1.f-alpha)*m->vh+(2000.f*alpha*RAD_PER_COUNT)*(float)(h-m->h);
    m->ve=(1.f-alpha)*m->ve+(2000.f*alpha*RAD_PER_COUNT)*(float)(e-m->e);
    m->h=h;m->e=e;
    float q=path.q,r=q*.5f;
    if(m->captured) {
        float jump=p->reaction==2u?p->retreat*(1.f/.48f):0.f;
        q=(float)m->locked_h*RAD_PER_COUNT-jump;
        r=(float)m->locked_e*RAD_PER_COUNT-jump*.5f;
        path.v=path.a=0.f;
    }
    const float w=PI2*p->frequency;
    float a1=q-(float)h*RAD_PER_COUNT,a2=r-(float)e*RAD_PER_COUNT;
    float v=path.v,half=v*.5f;
    float ah=path.a+w*(w*a1+1.8f*(v-m->vh));
    float ae=path.a*.5f+w*(w*a2+1.8f*(half-m->ve));
    float element=p->g1*(.24f/9.80665f),coupling=element*sn(r);
    float shift=element*c1(r),g=p->g1*(1.f-c1(q+r));
    float T=(p->h0-2.f*shift)*ah+(p->he0-shift)*ae+
            (p->g0-p->g1)*(1.f-c1(q))+g-1.25f*v*v*coupling;
    float U=(p->he0-shift)*ah+p->e0*ae+g+v*v*coupling;
    float ramp=a->slot<16u?(float)a->slot/16.f:1.f;
    float H=motor(T,1000.f*(a1+v/w),.9f,.96f,p->upper_amp,ramp);
    float E=motor(U,1000.f*(a2+half/w),.8f,.40f,30.f,ramp);
    if(!(H>=-60.f && H<=60.f && E>=-30.f && E<=30.f)) {
        y->stop=m->cause=64u;
        return;
    }
    y->retreat=m->captured;
    y->through=a->slot*10u+10u; // exclusive motor-frame expiry
    y->shoulder=code(H*163.84f);
    y->elbow=code(E*327.68f);
    y->q=q;y->r=r;y->h=H;y->e=E;
    ++m->slot;
}
