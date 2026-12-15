// The only writer runs in a bounded slot after the motor update. No
// pointer into the controller, hardware registers or consumer memory.
#define RING 256u
#define FIFO 32u
typedef struct {unsigned word[4];} Sample16;
typedef struct {
    Sample16 payload;
    unsigned tick,tag,code,flags,release,release_session,release_fault;
} Observe;
enum {
    LOG_TRIGGER=1u, LOG_POP=2u, LOG_IDLE=4u, LOG_CLEAR=8u,
    LOG_FAILED=16u, LOG_STREAM=32u, LOG_SEAL=64u
};
enum { ROLLING=0u, FINISHING=1u, PINNED=2u };
typedef struct {
    unsigned mode,bank,next,count,skip,valid;
    unsigned step,pre,post,left,trigger,when,tag,begin,taken;
    unsigned first_code,first_tick,first_tag,all_codes;
    Sample16 first;
    unsigned lost,missing,denied,incomplete,skipped,io_error,old,last;
    unsigned front,level,session,fault_serial,continuous;
    Sample16 queue[FIFO];
    Sample16 ram[2][RING];
    unsigned active_codes;
} Recorder;
typedef struct {
    unsigned valid,reason;
    Sample16 item;
} Readout;

static inline unsigned log_add(unsigned a,unsigned b) {
    return a+b<a ? ~0u:a+b;
}

static inline void log_item(Sample16* dst,const Sample16* src) {
    for(unsigned j=0;j<4;j++)dst->word[j]=src->word[j];
}

void record_step(Recorder* r,const Observe* x,Readout* reply) {
    reply->valid=0;
    reply->reason=0;
    for(unsigned i=0;i<4;i++)reply->item.word[i]=0;
    // Reject malformed metadata before any indirect memory access.
    if(!r->session || r->mode>PINNED || r->bank>1 || r->next>=RING || r->count>RING || r->continuous>RING || r->begin>=RING ||
       r->front>=FIFO || r->level>FIFO || r->step-1u>=20u || r->skip>=r->step ||
       r->pre>RING || r->post>RING-r->pre || !r->pre || r->taken>RING ||
       r->left>r->post || (r->mode==FINISHING && (!r->left || r->taken>RING-r->left))) {
        reply->reason=1;
        return;
    }
    unsigned flags=x->flags;
    unsigned fresh=x->code && !r->first_code;
    // A new cause or recurrence invalidates outstanding acknowledgments.
    // Preserve the first cause while a bank is still pinned.
    if(x->code & ~r->active_codes)r->fault_serial=log_add(r->fault_serial,1);
    r->active_codes=x->code;
    if(fresh) {
        r->first_code=x->code;
        r->first_tick=x->tick;
        r->first_tag=x->tag;
        log_item(&r->first,&x->payload);
    }
    r->all_codes|=x->code;
    // A held fault cannot clear itself. Block release of a busy bank
    // or any clear concurrent with a request for another snapshot.
    unsigned request=fresh || (flags&LOG_TRIGGER);
    if(flags&LOG_CLEAR) {
        if(!(flags&LOG_IDLE) || request || x->code || r->mode!=PINNED ||
           !x->release || x->release!=r->trigger || x->release_session!=r->session ||
           x->release_fault!=r->fault_serial || r->fault_serial==~0u) {
            r->denied=log_add(r->denied,1);
            reply->reason|=2;
        } else {
            r->mode=ROLLING;
            r->first_code=r->all_codes=0;
            r->first_tag=r->first_tick=r->taken=r->left=0;
            r->incomplete=0;
            for(unsigned i=0;i<4;i++)r->first.word[i]=0;
            reply->reason|=4;
        }
    }
    if(r->valid) {
        unsigned gap=x->tick-r->last;
        if(gap!=1u) {
            if(gap-1u<0x7fffffffu)r->missing=log_add(r->missing,gap-1u);
            else r->old=log_add(r->old,1);
            r->continuous=0;
            if(r->mode==FINISHING)r->incomplete=1;
            reply->reason|=8;
        }
    }
    r->valid=1;
    r->last=x->tick;
    if(flags&LOG_FAILED)r->io_error=log_add(r->io_error,1);
    else if((flags&LOG_POP) && r->level) {
        log_item(&reply->item,&r->queue[r->front]);
        reply->valid=1;
        r->front=(r->front+1u)&(FIFO-1u);
        --r->level;
    }
    if(!r->skip) {
        r->skip=r->step-1;
        log_item(&r->ram[r->bank][r->next],&x->payload);
        r->next=(r->next+1u)&(RING-1u);
        if(r->count<RING)++r->count;
        if(r->continuous<RING)++r->continuous;
        if(flags&LOG_STREAM) {
            if(r->level<FIFO && !(flags&LOG_FAILED)) {
                unsigned at=(r->front+r->level)&(FIFO-1u);
                log_item(&r->queue[at],&x->payload);
                ++r->level;
            } else r->lost=log_add(r->lost,1);
        }
        if(r->mode==FINISHING) {
            ++r->taken;
            --r->left;
        }
    } else --r->skip;
    if(request) {
        // A snapshot ID cannot wrap. Require a new session when used up.
        if(r->mode!=ROLLING || r->trigger==~0u) {
            r->skipped=log_add(r->skipped,1);
            reply->reason|=16;
        } else {
            ++r->trigger;
            r->when=x->tick;
            r->tag=x->tag;
            r->taken=r->pre<r->count ? r->pre:r->count;
            r->begin=(r->next-r->taken)&(RING-1u);
            r->left=r->post;
            r->mode=FINISHING;
            r->incomplete=(r->taken!=r->pre || r->continuous<r->pre);
        }
    }
    if(r->mode==FINISHING && (!r->left || (flags&LOG_SEAL))) {
        if(r->left)r->incomplete=1;
        r->left=0;
        r->bank^=1u;
        r->next=r->count=r->continuous=0;
        r->mode=PINNED;
        reply->reason|=32;
    }
}
