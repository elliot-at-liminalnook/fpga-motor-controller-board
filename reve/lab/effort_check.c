/* Exercise the same effort.h with a C compiler. */
#include "../controller/effort.h"
#include <stddef.h>
#include <math.h>
int propose(const EJMode *m,EJStore *s,const EJWord *x,float *y,size_t n,unsigned *cause) {
    int bad=0;
    for(size_t i=0;i<n;i++) {
        cause[i]=ej_update(m,x+i,s);
        float v=y[i]=s->last;
        if(cause[i]){if(v!=0.f)bad++;continue;}
        double a=x[i].target*m->eta;
        double b=x[i].target/m->eta;
        double tol=m->cap*2.e-7;
        if(!isfinite(v) || (v<0 && x[i].target>=0) || (v>0 && x[i].target<=0) ||
           fabs(v)>m->cap || v<fmin(a,b)-tol || v>fmax(a,b)+tol)bad++;
    }
    return bad;
}
