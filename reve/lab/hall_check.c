#include "../controller/hall.h"

unsigned edge_table(const EHProfile *profile,int n,const EHInput *x,float *y) {
    if(!profile||!x||!y||n<=0)return 255;
    EHMemory memory={0};
    EHReading out;
    for(int i=0;i<n;++i) {
        unsigned code=eh_read(profile,&memory,x+i,&out);
        *y++=out.turn;*y++=out.align;*y++=(float)memory.changes;*y++=(float)code;
    }
    return memory.error;
}
