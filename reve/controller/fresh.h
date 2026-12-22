#pragma once
/* Match the optical history to a completed absolute sample. This indication
   only withdraws permission. Transport and absolute angle checks remain live. */
#include "plausible.h"

typedef struct {
    uint16_t step,age,words;   /* angle units, optical ticks of delay, absolute samples */
} EFRate;
typedef struct {
    uint16_t counts[16],next,used;
    uint16_t raw,anchor,run,second,origin,other,changes;
    uint16_t tag,part,threshold,pair;
    EFRate selected;
    unsigned fault;
} EFRepeat;
enum {EF_SAME=1u,EF_PAIR=2u,EF_LINK=4u};

static inline unsigned ef_compare(EFRepeat *s,const EFRate *r,uint16_t tag,
                  uint16_t disc,uint16_t raw,unsigned new_absolute,
                  unsigned edges,unsigned compare_pair) {
    if(!s)return EF_LINK;
    if(s->fault)return s->fault;
    if(!r || edges<3u || edges>6u || compare_pair>1u ||
       r->age>15u || (r->step!=4 && r->step!=16) || r->words<3u ||
       r->words>4u || s->tag!=tag || s->used>16u || s->next>15u || s->part>2u ||
       new_absolute!=(s->part==0u) ||
       (new_absolute && (raw&(r->step-1u))))return s->fault=EF_LINK;
    if(!s->used) {
        s->selected=*r;
        s->threshold=(uint16_t)edges;
        s->pair=(uint16_t)compare_pair;
    }
    else if(r->step!=s->selected.step || r->age!=s->selected.age ||
            r->words!=s->selected.words || s->threshold!=edges ||
            s->pair!=compare_pair)return s->fault=EF_LINK;
    s->part=s->part==2u ? 0u : s->part+1u;
    s->tag++;
    s->counts[s->next]=disc;
    uint16_t pos=s->counts[(s->next+16u-r->age)&15u];
    s->next=(s->next+1u)&15u;
    if(s->used<16u)s->used++;
    if(!new_absolute || s->used<=r->age)return 0u;

    /* Count only new packets. Waiting four words instead of three
       accommodates slow refresh. A hold can persist across many packets. */
    if(!s->run || s->raw!=raw) {
        if(!s->run || (raw!=s->second && (s->changes ? raw!=s->other :
                                em_gap(raw,s->second)!=r->step))) {
            s->second=raw;s->other=raw;s->changes=0;
            s->origin=pos;
        } else {
            if(!s->changes)s->other=raw;
            if(s->changes<4u)s->changes++;
        }
        s->raw=raw;s->run=1u;s->anchor=pos;
    } else if(s->run<r->words)s->run++;
    if(s->run>=r->words && em_gap(pos,s->anchor)>=edges)s->fault|=EF_SAME;
    if(compare_pair && s->changes>=4u && em_gap(pos,s->origin)>=edges)s->fault|=EF_PAIR;
    return s->fault;
}

static inline unsigned ef_motion(EFRepeat *s,const EFRate *r,uint16_t tag,
                  uint16_t disc,uint16_t raw,unsigned new_absolute) {
    return ef_compare(s,r,tag,disc,raw,new_absolute,3u,1u);
}
