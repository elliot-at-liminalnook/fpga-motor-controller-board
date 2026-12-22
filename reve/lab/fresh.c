#include "../controller/fresh.h"

int fresh(unsigned n,const uint16_t *data,unsigned step,unsigned age,unsigned words,
          int32_t *out,unsigned offset,unsigned fault,unsigned trap) {
    if(!data || !n || !out || (step!=4 && step!=16) || age>15 || words<3 || words>4)return 1;
    EFRepeat s={0};
    EFRate policy={(uint16_t)step,(uint16_t)age,(uint16_t)words};
    out[0]=-1;out[1]=0;
    s.tag=(uint16_t)offset;
    for(unsigned i=0;i<n;i++) {
        if(i==fault && trap==2u)policy.words=7u-policy.words;
        unsigned code=ef_motion(&s,&policy,(uint16_t)(offset+i+(i==fault && trap==0u)),
                       data[2*i+1],data[2*i],(i%3==0)^(i==fault && trap==1u));
        if(code) {
            if(out[0]<0) {
                out[0]=(int32_t)i;
                out[1]=(int32_t)code;
            }
            if(code!=(unsigned)out[1])return 2;
        } else if(out[0]!=-1)return 3;
    }
    return 0;
}
