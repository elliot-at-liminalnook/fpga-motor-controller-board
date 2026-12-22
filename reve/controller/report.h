#ifndef REVE_REPORT_H
#define REVE_REPORT_H
/* Second drive reporter. Reuse the 96-bit wire format and history layout
   of sender.h. Only et_send is the entry to this candidate. */
#include "sender.h"

#if __BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__
#error "Requires little endian halfword interleaving"
#endif
typedef union {uint16_t v[26];uint32_t word[13];} ETLine;
typedef struct {
    ETLine raw[3];          /* unused halfword, then 13 early and 12 central */
    float center,displacement;
    uint32_t packet[2],tag,prefix;
} ETSource;

/* 349985421095 + 17/128 approximates 2^25 * 65536 / (2*pi).
   Use 116661807031 + 91/128 for a third of that factor. Scale remains
   below 2^39. The 24-bit significand and rounding fit unsigned 64 bits. */
static inline int64_t et_code(float x,uint64_t whole,unsigned numerator,unsigned fraction) {
    union {float f;uint32_t word;} v={x};
    unsigned shift=175u-((v.word>>23)&255u)-fraction;
    if(shift>=64u || shift==0)return 0;
    unsigned m=(v.word&0x7fffffu)+0x800000u;
    uint64_t product=m*whole+((m*numerator)>>7);
    uint64_t value=(product+(1ull<<(shift-1)))>>shift;
    return v.word>>31?-(int64_t)value:(int64_t)value;
}

static inline void et_send(const ESTable *p,const ETSource *x,ESBuffer *s,ESTransfer *r) {
    uint8_t *out=r->b;
    if(x->tag!=s->next || x->prefix>1 || x->prefix==s->opened ||
       s->opened>1 || s->at>=48 || s->count>48) {
        out[10]=0;s->opened=2;
        return;
    }
    unsigned first=x->prefix;
    uint32_t changes=first?0:s->unchanged;
    uint32_t jump=first?0:s->jump;
    uint32_t bad=first?0:s->invalid;
    uint32_t malformed=0;
    for(unsigned j=0;j<3;j++) {
        const ETLine *line=x->raw+j;
        uint32_t last=s->count || !first ? s->previous[j] : 2048u;
        if(first) {
            uint32_t now=line->v[1];
            uint32_t delta=now-last;
            jump|=(96u-delta)|(96u+delta);
            malformed|=now;
            last=now;
        }
        uint32_t sum=0;
        const uint32_t *v=&line->word[first?1:7];
        /* Both halves store twelve bits. Adding 4096 before subtracting
           prevents a borrow into the upper half on a valid pair. A borrow
           in a threshold test already means the low channel is out. */
        for(unsigned i=0;i<6;i++){
            uint32_t pair=v[i];
            malformed|=pair;
            uint32_t previous=(pair<<16)|last;
            uint32_t d=pair+0x10001000u-previous;
            changes|=pair^previous;
            jump|=(d-0x0fa00fa0u)|(0x10601060u-d);
            if(!first){
                bad|=(pair-0x00010001u)|(0x0ffe0ffeu-pair);
                sum+=pair;
            }
            last=pair>>16;
        }
        s->previous[j]=(uint16_t)last;
        if(!first)es_word(out+4+2*j,(sum>>16)+(sum&65535u)-12u*2048u);
    }
    if(malformed&0xf000f000u)bad|=0x80008000u;
    s->opened=(uint8_t)first;
    if(first) {
        /* The single first sample uses a 32-bit signed overflow flag. */
        s->jump=jump;s->invalid=bad;s->unchanged=changes;
        return;
    }
    unsigned pos=s->at;
    if(!(x->center>=-7.f && x->center<=7.f &&
         x->displacement>=-4.f && x->displacement<=4.f &&
         s->accumulated>=-717000000000000ll && s->accumulated<=717000000000000ll &&
         s->velocities[pos]>=-15000000000000ll && s->velocities[pos]<=15000000000000ll)) {
        out[10]=0;s->opened=2;
        return;
    }
    unsigned same=s->count && x->packet[0]==s->last[0] && x->packet[1]==s->last[1];
    s->repeat=(uint8_t)(same?(s->repeat<8?s->repeat+1:8):0);
    s->last[0]=x->packet[0];s->last[1]=x->packet[1];
    unsigned turn=(unsigned)et_code(x->center,349985421095ull,17,0)&65535u;
    int64_t move=et_code(x->displacement,116661807031ull,91,30);
    s->accumulated+=move-s->velocities[pos];
    unsigned stale=0;
    if(s->repeat>=8u && s->count>=48){
        unsigned total=(unsigned)((uint64_t)(s->accumulated+536870912ll)>>30);
        unsigned delta=(total+s->angle[pos]-turn)&65535u;
        stale=delta>1408u && delta<65536u-1408u;
    }
    s->angle[pos]=(uint16_t)turn;
    s->velocities[pos]=move;
    s->at=(uint8_t)(pos==47u?0u:pos+1u);
    es_word(out,s->next);
    es_word(out+2,turn);
    out[10]=(uint8_t)(160u+!!(bad&0x80008000u)+2u*(!changes && s->count>=2u)
                      +4u*stale+8u*!!(jump&0x80008000u));
    unsigned crc=90;
    for(unsigned i=0;i<11;i++)crc=p->c[crc^out[i]];
    out[11]=(uint8_t)crc;
    s->next++;
    if(s->count<48)s->count++;
}
#endif
