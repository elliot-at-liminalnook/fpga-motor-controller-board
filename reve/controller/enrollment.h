/* Install a diagnostic reference only at a cold, independently reviewed
   startup. No code here can persist a receipt or authorize hardware.
   The external service must durably consume the generation before emitting
   this one-time transaction and must never replay it across a power cut. */
#ifndef REVE_ENROLLMENT_H
#define REVE_ENROLLMENT_H
#include <stdint.h>
typedef struct {
    uint64_t drive,calibration,previous,reserved,start_us;
    uint32_t axis,profile,valid;
} ENClaim;
typedef struct {
    uint64_t drive,calibration,last;
    uint32_t used,refused;
} ENLocal;
enum { EN_RECORD=1, EN_RESTART=2, EN_IDENTITY=4, EN_REUSED=8, EN_DATE=16,
       EN_ROLLBACK=32, EN_GUARD=64, EN_NUMBER=128 };
static inline unsigned en_prepare(ENLocal *s,const ENClaim *expected,const ENClaim *peer,
                                   uint64_t origin_us,unsigned prerequisites,uint8_t id[24]) {
    if(!id)return EN_RECORD;
    for(unsigned n=0;n<24;n++)id[n]=0;
    if(!s)return EN_RECORD;
    if(s->used || s->refused)return s->refused|=EN_RESTART;
    /* The caller persists a reservation regardless of whether the boot
       completes. Resetting this volatile structure is never a receipt. */
    s->used=1;
    if(!expected || !peer || expected->valid!=1u || peer->valid!=1u)
        return s->refused=EN_RECORD;
    const ENClaim *p=expected;
    unsigned err=0;
    if(prerequisites!=1u)err|=EN_GUARD;
    if(!p->drive || !p->calibration || !p->axis || p->axis>=255u ||
       !p->profile || p->profile>=255u || p->drive!=peer->drive ||
       p->axis!=peer->axis || p->profile!=peer->profile ||
       s->drive!=p->drive)err|=EN_IDENTITY;
    if(!s->calibration || s->calibration!=p->calibration ||
       peer->calibration!=p->calibration)err|=EN_ROLLBACK;
    if(!s->last || s->last!=p->previous || peer->previous!=p->previous)err|=EN_REUSED;
    if(!p->reserved || p->reserved==UINT64_MAX ||
       p->reserved!=peer->reserved || p->reserved!=p->previous+1u)err|=EN_NUMBER;
    /* Leave room for the entire 32-bit sequence and final local lease.
       Only a fresh 1 ms epoch in an already established clock session. */
    if(p->start_us<1000u || p->start_us%1000u ||
       p->start_us>UINT64_MAX-(uint64_t)UINT32_MAX*1000u-32000u ||
       p->start_us!=peer->start_us || p->start_us-1000u!=origin_us)err|=EN_DATE;
    if(err)return s->refused=err;
    s->last=p->reserved;
    id[0]=0x31;id[1]=(uint8_t)p->axis;id[2]=5;id[3]=(uint8_t)p->profile;
    id[12]=1;
    for(unsigned j=0;j<8;j++){
        id[j+4]=(uint8_t)(p->reserved>>(8*j));
        id[j+16]=(uint8_t)(p->start_us>>(8*j));
    }
    return 0;
}
#endif
