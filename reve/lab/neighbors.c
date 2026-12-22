#include "../controller/neighbors.h"

int neighbor_check(unsigned n,const uint16_t *data,unsigned bits,int32_t *out) {
    if(!data || !n || !out)return 1;
    ENeighbors s={0};
    out[0]=-1;out[1]=-1;
    for(unsigned i=0;i<n;i++) {
        unsigned outcome=en_observe(&s,bits,data[2*i],data[2*i+1]);
        if(outcome&4u)return 2;
        for(int j=0;j<2;j++)if((outcome&(1u<<j)) && out[j]<0)out[j]=(int32_t)i;
    }
    return 0;
}
