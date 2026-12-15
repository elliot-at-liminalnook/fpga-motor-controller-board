#ifndef REVC_INTENTION_C
#define REVC_INTENTION_C
// Offline candidate for the monitor CPU. Receive only signed current
// references for torque mode. A battery message cannot pass this decoder.
typedef struct {
    unsigned session0,session1,tag,group,index;
    unsigned key[4];                   // axis + 256 * calibration profile
    int cap[4],change[4];              // absolute and per-ms limits
    unsigned table[256];
} Binding;
typedef struct {
    unsigned size,errors,now0,now1,due0,due1,sequence;
    int previous[4];                   // last validated point, including peers
    unsigned char wire[48];
} Delivery;
typedef struct {
    unsigned ready,reject;
    int next[4],row[20];               // use row[j] at due - 1000 + 50*j us
} Proposal;

static inline unsigned get_unsigned(const unsigned char* p) {
    return (unsigned)p[0]|((unsigned)p[1]<<8)|((unsigned)p[2]<<16)|((unsigned)p[3]<<24);
}

static inline int get_signed(const unsigned char* p) {
    return (((int)p[0]+((int)p[1]<<8)) ^ 32768)-32768;
}

// Write the result in a private buffer. The caller must publish it atomically
// only after return, rechecking session, timing and stop status.
void intention(const Delivery* d,Proposal* out,const Binding* b) {
    const unsigned char* p=d->wire;
    out->ready=0;
    out->reject=1;
    if(d->size!=48u || d->errors || !d->sequence || b->group-1u>=254 ||
       !b->tag || b->index>=4 || !(b->session0|b->session1))return;
    out->reject=2;
    if(p[0]!=0x26u || p[1]!=b->group || p[2]!=1 || p[3]!=4 ||
       get_unsigned(p+4)!=b->session0 || get_unsigned(p+8)!=b->session1 ||
       get_unsigned(p+24)!=b->tag)return;
    out->reject=3;
    if(get_unsigned(p+12)!=d->sequence || get_unsigned(p+16)!=d->due0 ||
       get_unsigned(p+20)!=d->due1 || d->due1<d->now1 ||
       d->due1-d->now1!=(unsigned)(d->due0<d->now0) ||
       (d->due0-d->now0)-1050u>950u)return;
    out->reject=4;
    unsigned crc=~0u;
    for(unsigned k=0;k<44;++k)crc=(crc>>8)^b->table[(p[k]^crc)&255u];
    if((~crc)!=get_unsigned(p+44))return;
    out->reject=5;
    for(unsigned j=0;j<4;++j) {
        const unsigned char* slot=p+28+4*j;
        unsigned axis=slot[0],profile=slot[1];
        if(axis-1u>=254 || profile-1u>=254 || b->key[j]!=axis+256*profile)return;
        for(unsigned i=0;i<j;++i)if((b->key[i]&255u)==axis)return;
        int prev=d->previous[j],v=get_signed(slot+2),max=b->cap[j],change=b->change[j];
        if(max<=0 || max>13107 || change<=0 || change>2*max ||
           v>max || v< -max || prev>max || prev< -max ||
           v-prev>change || prev-v>change || (d->sequence==1 && (v || prev)))return;
    }
    for(unsigned j=0;j<4;++j)out->next[j]=get_signed(p+30+4*j);
    int current=d->previous[b->index],delta=out->next[b->index]-current;
    int direction=delta<0 ? -1:1;
    unsigned distance=(unsigned)(direction*delta);
    // floor(distance/20) exactly for every distance in 0..26214.
    unsigned base=(distance*52429u)>>20;
    unsigned remainder=distance-20u*base,error=10;
    int step=(int)base*direction;
    for(unsigned j=0;j<20;++j) {
        out->row[j]=current;
        current+=step;
        error+=remainder;
        if(error>=20) {current+=direction;error-=20;}
    }
    out->reject=6;
    if(current!=out->next[b->index])return;
    out->reject=0;
    out->ready=d->sequence;
}
#endif
