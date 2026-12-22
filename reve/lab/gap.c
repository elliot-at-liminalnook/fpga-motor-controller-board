#include "../controller/fresh.h"
int gap_test(unsigned n,const uint16_t *data,unsigned step,unsigned age,unsigned words,
             int32_t *out,unsigned edges,unsigned pair) {
    if(!data || !n || !out)return 1;
    EFRepeat s={0};
    EFRate p={(uint16_t)step,(uint16_t)age,(uint16_t)words};
    out[0]=-1;out[1]=0;
    for(unsigned i=0;i<n;i++) {
        unsigned fault=ef_compare(&s,&p,(uint16_t)i,data[2*i+1],data[2*i],i%3==0,edges,pair);
        if(fault) {
            out[0]=(int32_t)i;
            out[1]=(int32_t)fault;
            break;
        }
    }
    return 0;
}
