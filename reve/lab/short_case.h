#ifndef REVE_SHORT_CASE_H
#define REVE_SHORT_CASE_H
#include "../controller/prepared.h"
#ifdef EP_BOOK
#include "../controller/advance.h"
#endif

enum { EP_ANGLE, EP_PREP, EP_ISSUE, EP_RETIRE, EP_PREP_ALT };
typedef struct { EPRequest header;EPSample sample;unsigned task; } ESWord;
typedef struct {
    EPHistory h; EPPrep prep; EPIssue sent;
#ifdef EP_BOOK
    EAhead future;
#endif
} ESBody;
typedef struct { unsigned fault,valid,width[3]; } ESAnswer;
static inline void es_step(const EPlan *p,const ESWord *x,ESBody *s,ESAnswer *r) {
    r->valid=0;
    switch(x->task) {
        case EP_ANGLE:
#ifdef EP_BOOK
            r->fault=ea_start(p,&x->header,&s->h,&s->future);
#else
            r->fault=ep_heading(p,&x->header,&s->h);
#endif
            break;
        case EP_PREP:r->fault=ep_prepare(p,&s->h,&s->prep);break;
        case EP_ISSUE:
            r->fault=ep_issue(p,&s->h,&s->prep,&x->sample,&s->sent);
            if(!r->fault) {
                for(unsigned i=0;i<3;i++)r->width[i]=s->sent.width[i];
                r->valid=s->sent.valid;
            }
            break;
        case EP_RETIRE:
            r->fault=ep_retire(p,&s->h,&s->sent);
#ifdef EP_BOOK
            if(!r->fault && s->h.part==5u)r->fault=ea_book(p,&s->h,&s->future);
#endif
            break;
        default:r->fault=ep_fail(&s->h,E_PROFILE);
    }
}
#endif
