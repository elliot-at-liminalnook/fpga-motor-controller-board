#ifndef REVE_SENDER_H
#define REVE_SENDER_H
/* Form the drive's wire observation from the ADC window, electric angle,
   latest sensor bytes and voltage-derived displacement. No mechanical
   truth, acceptance token or nominal motion enters this calculation.
   Call with prefix=1 for the first 13 samples. Finish once with prefix=0.
   The application must deliver coherent buffers and a checked sequence. */
#include <stdint.h>

typedef struct {
    uint16_t raw[3][25];       /* previous tail of six, 0 to 18 of following */
    uint16_t tag;
    float center, displacement;
    uint32_t packet[2],prefix;
} ESSource;

typedef struct {
    int64_t accumulated;
    int64_t velocities[48];
    uint16_t previous[3],initial[3],angle[48];
    uint32_t unchanged,jump,invalid,last[2];
    uint16_t next;
    uint8_t repeat,at,count,opened;
} ESBuffer;

typedef struct {uint8_t b[12];} ESTransfer;
typedef struct {uint8_t c[256];} ESTable;

static inline void es_word(uint8_t *out,unsigned value) {
    out[0]=(uint8_t)(value>>8);out[1]=(uint8_t)value;
}
/* Convert finite binary32 radians in [-7,7] to electrical turn units.
   The Q25 constant is round(2^25 * 65536 / (2*pi)). For displacement,
   three periods share a unit of speed. Integrate with 20 fractional bits. */
static inline int64_t es_code(float x,uint64_t scale,unsigned fraction) {
    union {float f;uint32_t word;} v={x};
    unsigned shift=175u-((v.word>>23)&255u)-fraction;
    if(shift>=64u || shift==0)return 0;
    uint64_t m=(v.word&0x7fffffu)+0x800000u;
    uint64_t value=(m*scale+(1ull<<(shift-1)))>>shift;
    return v.word>>31?-(int64_t)value:(int64_t)value;
}
static inline void es_send(const ESTable *p,const ESSource *x,ESBuffer *s,ESTransfer *r) {
    uint8_t *out=r->b;
    if(x->tag!=s->next || x->prefix>1 || x->prefix==s->opened || s->opened>1 ||
       s->at>=48 || s->count>48) {
        out[10]=0; /* deliberately invalid status for a missing transfer */
        s->opened=2;
        return;
    }
    unsigned first=x->prefix;
    unsigned a=first?0:13,b=first?13:25;
    unsigned flat=first?0:s->unchanged;
    unsigned jump=first?0:s->jump;
    unsigned bad=first?0:s->invalid;
    for(unsigned j=0;j<3;j++){
        unsigned prev=s->count || !first ? s->previous[j] : 2048u;
        unsigned initial=first?x->raw[j][0]:s->initial[j];
        unsigned sum=0;
        for(unsigned k=a;k<b;k++){
            unsigned sample=x->raw[j][k];
            unsigned diff=sample-prev;
            jump|=(96u-diff)|(96u+diff);
            flat|=sample^initial;
            bad|=sample&0xf000u;
            if(!first) {
                bad|=((sample-1u)|(4094u-sample))>>16;
                sum+=sample;
            }
            prev=sample;
        }
        s->previous[j]=(uint16_t)prev;
        if(first)s->initial[j]=(uint16_t)initial;
        else es_word(out+4+2*j,sum-12u*2048u);
    }
    s->opened=(uint8_t)first;
    if(first) {
        s->jump=jump;s->invalid=bad;s->unchanged=flat;
        return;
    }
    unsigned pos=s->at;
    if(!(x->center>=-7.f && x->center<=7.f &&
         x->displacement>=-4.f && x->displacement<=4.f &&
         s->accumulated>=-701000000000ll && s->accumulated<=701000000000ll &&
         s->velocities[pos]>=-15000000000ll && s->velocities[pos]<=15000000000ll)) {
        out[10]=0;
        s->opened=2;
        return;
    }
    unsigned held=s->count && x->packet[0]==s->last[0] && x->packet[1]==s->last[1];
    s->repeat=(uint8_t)(held?(s->repeat<8?s->repeat+1:8):0);
    s->last[0]=x->packet[0];s->last[1]=x->packet[1];
    unsigned turn=(unsigned)es_code(x->center,349985421095ull,0)&65535u;
    int64_t move=es_code(x->displacement,116661807032ull,20);
    s->accumulated+=move-s->velocities[pos];
    unsigned stale=0;
    if(s->repeat>=8u && s->count>=48){
        unsigned counted=(unsigned)((uint64_t)(s->accumulated+524288ll)>>20);
        unsigned delta=(counted+s->angle[pos]-turn)&65535u;
        stale=delta>1408u && delta<65536u-1408u;
    }
    s->angle[pos]=(uint16_t)turn;
    s->velocities[pos]=move;
    s->at=(uint8_t)(pos==47u?0u:pos+1u);
    es_word(out,s->next);
    es_word(out+2,turn);
    out[10]=(uint8_t)(160u+(bad!=0)+2u*(!flat && s->count>=2u)+4u*stale+8u*(jump>>31));
    unsigned crc=90;
    for(unsigned i=0;i<11;i++)crc=p->c[crc^out[i]];
    out[11]=(uint8_t)crc;
    s->next++;
    if(s->count<48)s->count++;
}
#endif
