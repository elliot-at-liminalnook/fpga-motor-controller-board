#include "../controller/tandem.h"

unsigned et_match(int scale,const ETCapture *data,unsigned n,int *result){
    ETandem t={0};
    for(unsigned j=0;j<n;j++){
        unsigned reason=ed_compare(&t,scale,data+j);
        result[4*j]=(int)reason;
        result[4*j+1]=t.position;
        result[4*j+2]=t.error_um;
        result[4*j+3]=t.recent_um;
    }
    return t.error;
}
