#define UINT64_MAX __UINT64_MAX__
#include "../controller/patterns.h"
#include "../controller/balance.h"

typedef struct { unsigned test; union { EMStore pages; EBProfile program; }; } EMTest;
void entry(const EMTest *config,const void *read,void *state,void *out) {
    if(config->test)eb_loop(&config->program,read,state,out);
    else em_choose(&config->pages,read,state,out);
}

#ifndef __arm__
unsigned inspect_pages(EMStore *cache,unsigned counts[17]){
    if(!em_initialize(cache))return 1;
    for(int n=0;n<17;n++) {
        ERLatch at={1,28,7,1200,(uint32_t)(932000+(n-8)*16),980000};
        for(int k=0;k<60;k++) {
            for(int j=0;j<32;j++) {
                ERDomain s={1,28,500000,452000,480000,0};
                EMChoice out={0,0,0};
                cache->page[n].clocks[k]^=1u<<j;
                em_choose(cache,&at,&s,&out);
                if(out.generation!=0 || out.index!=17 || out.err!=ER_LOCAL ||
                   s.denied!=ER_LOCAL)return 2;
                cache->page[n].clocks[k]^=1u<<j;
                em_choose(cache,&at,&s,&out);
                if(!s.denied || out.index!=17 || !out.err)return 3;
                counts[n]++;
            }
        }
    }
    return 0;
}

void loop_case(const EBProfile *p,const EBRead *x,EBState *s,EBOutput *y){
    eb_loop(p,x,s,y);
}
#endif
