// Proposed independent observer for an Armv6-M processor. No boot,
// peripheral, network, stop-pin or restart code. No floating point.
typedef unsigned short raw12;
typedef struct {
    unsigned seq, flags, count;
    int report_u, report_v;   // Mean ADC codes relative to midscale
    int grant;                // Signed external grant in 1/8 code units
    raw12 adc[75];            // 25 interleaved U,V pairs then 25 zero readings
} Window;
typedef struct {
    unsigned last, warning, latched;
    int limits[5];
} MonitorState;
typedef struct {
    int span;                 // In 1/8 code units
    int span55;               // Exact scale times 55, zero selects old arithmetic
    short sine[4096];         // 14 fractional bits
} Parameters;
typedef struct {
    unsigned warning, immediate, stop;
    int u,v,q,d,energy;       // 1/8 code, squared for energy
} Decision;

static inline int absolute(int v) {return v<0 ? -v:v;}

static inline int eighths(int z) {
    // 5243/16384 approximates 8/25. The largest possible product on a
    // valid input is 25*4093*5243. All negative shifts are arithmetic.
    return (z*5243+8192)>>14;
}

#ifndef IMPLEMENTATION
#define IMPLEMENTATION 0
#endif

#if IMPLEMENTATION==2
// Both rails and every code above full scale are invalid. The mask
// follows the separately exhaustive paired comparator in m4/bank.h.
static inline __attribute__((always_inline)) unsigned legal_sum(const raw12* samples,unsigned count,unsigned* invalid) {
    unsigned words=0,bad=0;
    for(unsigned k=0;k<count;k++) {
        unsigned v;
        __builtin_memcpy(&v,__builtin_assume_aligned(samples+2*k,4),sizeof(v));
        bad|=v&0xf000f000u;
        bad|=(v-0x00010001u)&0x80008000u;
        bad|=(v+0x00010001u)&0x10001000u;
        words+=v;
    }
    *invalid|=bad;
    return words;
}
#endif

void observe(const Parameters* c,const Window* x,MonitorState* s,Decision* r) {
    unsigned warning=0,hard=0;
    r->u=r->v=r->q=r->d=r->energy=0;
    if(s->latched) {
        r->warning=r->immediate=0;
        r->stop=s->latched;
        return;
    }
    int scale=c->span;
    unsigned lost=(x->seq!=s->last+1u || x->flags!=7 || x->count>=4096 ||
                scale<11000 || scale>13200 || x->grant>scale || x->grant< -scale ||
                x->report_u< -2047 || x->report_u>2046 ||
                x->report_v< -2047 || x->report_v>2046);
    int a=0,b=0,origin=0;
#if IMPLEMENTATION==2
    // A packed sum of 25 words would carry from U into V. Two batches
    // of 12 and 13 entries keep each valid lane below 2^16.
    unsigned first=legal_sum(x->adc,12,&lost);
    unsigned second=legal_sum(x->adc+24,13,&lost);
    unsigned neutral=legal_sum(x->adc+50,12,&lost);
    unsigned last=x->adc[74];
    lost|=(last-1u>=4094u);
    a=(int)((first&65535u)+(second&65535u));
    b=(int)((first>>16)+(second>>16));
    origin=(int)((neutral>>16)+(neutral&65535u)+last);
#elif IMPLEMENTATION==1
    for(unsigned j=0;j<3;++j) {
        int sum=0;
        for(unsigned i=0;i<25;++i) {
            unsigned word=x->adc[j==2 ? i+50:2*i+j];
            if(word-1u>=4094u) {
                r->stop=r->immediate=s->latched=8u;
                r->warning=0;
                return;
            }
            sum+=(int)word;
        }
        if(j==0)a=sum;
        else if(j==1)b=sum;
        else origin=sum;
    }
#else
    for(unsigned k=0;k<25;++k) {
        unsigned u=x->adc[2*k],v=x->adc[2*k+1],zero=x->adc[k+50];
        lost |= (u-1u>=4094u)|(v-1u>=4094u)|(zero-1u>=4094u);
        a+=(int)u;
        b+=(int)v;
        origin+=(int)zero;
    }
#endif
    if(lost || absolute(origin-51200)>1275) {
        r->stop=r->immediate=s->latched=8u;
        r->warning=0;
        return;
    }
    s->last=x->seq;
    int low=x->grant,high=low;
    for(int k=4;k>=0;--k) {
        int z=s->limits[k];
        if(z< -scale || z>scale) {
            r->stop=r->immediate=s->latched=8u;
            r->warning=0;
            return;
        }
        low=z<low ? z:low;
        high=z>high ? z:high;
        if(k>0)s->limits[k]=s->limits[k-1];
    }
    s->limits[0]=x->grant;
    int peak=-low>high ? -low:high;
    int u=eighths(a-origin),v=eighths(b-origin);
    r->u=u;r->v=v;
    if(c->span55) {
        // Compare the actual sums before rounding. The two proposed
        // spans are exactly 16384/11 and 8192/5 converter codes. Multiply
        // both sides of the comparison by 25*5500 to keep it integral.
        int span55=c->span55;
        if(!((span55==81920 && scale==11916) || (span55==90112 && scale==13107))) {
            r->stop=r->immediate=s->latched=8u;
            r->warning=0;
            return;
        }
        int eu=a-origin,ev=b-origin;
        int du=absolute(eu-25*x->report_u)*5500,dv=absolute(ev-25*x->report_v)*5500;
        if(du>30*span55+220*absolute(eu) || dv>30*span55+220*absolute(ev))warning|=1;
        if(du>125*span55+550*absolute(eu) || dv>125*span55+550*absolute(ev))hard|=1;
    } else {
        int du=absolute(u-8*x->report_u)*1000,dv=absolute(v-8*x->report_v)*1000;
        if(du>12*scale+40*absolute(u) || dv>12*scale+40*absolute(v))warning|=1;
        if(du>50*scale+100*absolute(u) || dv>50*scale+100*absolute(v))hard|=1;
    }
    // Valid centered channels have absolute value below 16,800.
    // Hence |beta| < 29,101, both dot products fit in signed int, and
    // u*u + beta*beta < 1.13e9. Sine table integrity is assumed.
    int beta=((u+2*v)*18919+16384)>>15;
    unsigned angle=x->count*7u;
    int cosine=c->sine[(angle+1024)&4095u],sine=c->sine[angle&4095u];
    int q=(cosine*beta-sine*u+8192)>>14;
    int d=(cosine*u+sine*beta+8192)>>14;
    r->q=q;r->d=d;
    int energy=u*u+beta*beta;
    r->energy=energy;
    int near_gap=(1638*scale+5243*peak+32768)>>16;
    int far_gap=(3277*scale+9830*peak+32768)>>16;
    int near_radius=peak+near_gap,far_radius=peak+far_gap;
    if(energy>near_radius*near_radius)warning|=2;
    if(energy>far_radius*far_radius)hard|=2;
    if(q<low-near_gap || q>high+near_gap || absolute(d)>near_gap)warning|=4;
    if(q<low-far_gap || q>high+far_gap || absolute(d)>far_gap)hard|=4;
    r->warning=warning;
    r->immediate=hard;
    r->stop=s->latched=hard|(warning&s->warning);
    s->warning=warning;
}
