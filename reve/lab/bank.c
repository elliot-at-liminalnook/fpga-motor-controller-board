#include "../controller/bank.h"
typedef struct { EXTable third; EVBanks r; EVReady arrival; } EVBankImage;

void entry(const EXTable *pair,const EVBankImage *image,unsigned *sticky,EGTotal *total) {
    *sticky|=ev_consume(&pair[0],&pair[1],&image->third,&image->r,&image->arrival,total);
}

#ifndef __arm__
/* Cross-check the actual sender on the same 25 halfword layout. Fill both
   banks with invalid raw words at reuse. No future conversions on display. */
unsigned run_bank(const EXTable *t,const ESTable *crc,const ETSource *src,
                  unsigned n,EGTotal *sum,ESTransfer *result) {
    EVBanks ring={0};
    ESBuffer state={0};
    const unsigned groups[3]={6,7,12};
    unsigned nc=0;
    for(unsigned i=0;i<n;i++) {
        ETSource *p=&ring.slot[i%2];
        for(int a=0;a<3;a++)for(int b=0;b<26;b++)p->raw[a].v[b]=0xffff;
        p->tag=i;
        ESTransfer *answer=result+i;
        unsigned received=0;
        for(unsigned j=0;j<3;j++){
            unsigned count=groups[j];
            for(unsigned k=0;k<3;k++)for(unsigned q=0;q<count;q++) {
                unsigned sample=received+q+1;
                p->raw[k].v[sample]=src[i].raw[k].v[sample];
            }
            received+=count;
            unsigned seen=(25*(i%2)+received)%50;
            EVReady check={count,i,i,1,{seen,seen,seen}};
            nc+=ev_consume(t,t+1,t+2,&ring,&check,sum+3*i+j);
            if(j==1){
                p->prefix=1;
                et_send(crc,p,&state,answer);
            }
        }
        p->center=src[i].center;
        p->displacement=src[i].displacement;
        p->packet[0]=src[i].packet[0];p->packet[1]=src[i].packet[1];
        p->prefix=0;
        et_send(crc,p,&state,answer);
    }
    return nc;
}
#endif
