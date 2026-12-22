#include "../controller/material.h"
#include <stddef.h>
#include <math.h>

int em_execute(const EJMode *m,const EMFit *f,const EJWord *x,
              EJStore *s, EMMemory *a,size_t n,float *cmd,unsigned *why,float *state) {
    int bad=0;
    for(size_t i=0;i<n;i++) {
        why[i]=em_move(m,x+i,f,a,s);
        cmd[i]=s->last;
        if(why[i]){if(cmd[i]!=0.f)++bad;continue;}
        for(unsigned j=0;j<EM_SIZE;j++)state[EM_SIZE*i+j]=a->active[j];
        double t=x[i].target;
        if(!isfinite(cmd[i]) || cmd[i]*t<0. || fabs(cmd[i])>m->cap ||
           fabs(cmd[i])*m->eta>fabs(t)+m->cap*2.e-7 ||
           fabs(cmd[i])<fabs(t)*m->eta-m->cap*2.e-7)++bad;
    }
    return bad;
}
