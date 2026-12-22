#include "../controller/time_evidence.h"
unsigned check_date(EWHistory *s,EWObservations *t,EWInterval *o){
    return ew_bound(s,t,o);
}
void sweep_dates(const EWObservations *t,EWInterval *o,unsigned *fail,
               unsigned n,int remember) {
    EWHistory past={0};
    for(unsigned i=0;i<n;i++){
        fail[i]=ew_bound(remember?&past:0,&t[i],&o[i]);
        if(fail[i]==EW_INPUT || fail[i]==EW_EMPTY)past=(EWHistory){0};
    }
}
