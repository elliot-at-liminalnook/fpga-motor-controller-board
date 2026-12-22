#include "../controller/rack.h"
int intercept(unsigned n,const unsigned *turn,const unsigned *beam,unsigned pitch,unsigned extra,
              int *answers){
    EXRack state={0};
    for(unsigned j=0;j<n;j++){
        unsigned reason=ex_compare(&state,j,1u,turn[j],beam[j],pitch,extra);
        answers[3*j]=state.up;
        answers[3*j+1]=state.down;
        answers[3*j+2]=(int)reason;
        if(reason)return (int)j;
    }
    return -1;
}
