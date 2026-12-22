#include "../controller/speed_window.h"
int need_stop(int n,const int *samples,unsigned cap,int missing,int frozen,unsigned require){
    ERotation voter={0};
    for(int t=0;t<n;t++){
        unsigned word=(unsigned)samples[frozen>=0 && t>=frozen? frozen:t];
        if(er_veto(&voter,cap,word,0xfffffff0u+(uint32_t)t,(unsigned)(t!=missing),require))return t;
    }
    return -1;
}
