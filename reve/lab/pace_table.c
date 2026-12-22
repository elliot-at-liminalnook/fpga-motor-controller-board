#include "../controller/pace_table.h"
int make_page(int n,ERTable *table) {
    if(n< -8 || n>8)return ER_RANGE;
    ERPlan seq=er_pattern(n);
    ERDomain clock={4u,9u,0,0,(uint32_t)(480000+16*n),0u};
    return (int)er_prepare(&clock,&seq,table);
}
int verify_page(const ERTable *table,uint64_t i,int n) {
    return (int)er_review(table,i,n);
}
int pulse_epoch(ERDomain *clock,const ERLatch *latch,ERPlan *seq) {
    return (int)er_follow(clock,latch,seq);
}
