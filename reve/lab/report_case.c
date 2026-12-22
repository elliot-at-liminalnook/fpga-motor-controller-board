#define _POSIX_C_SOURCE 200809L
#include "../controller/report.h"

void entry(const ESTable *p,const ETSource *x,ESBuffer *s,ESTransfer *r) {
    et_send(p,x,s,r);
}
#ifndef __arm__
#include <stdio.h>
#include <unistd.h>
void radians(const float *x,int64_t *y,int64_t *z,int64_t *legacy,unsigned n) {
    for(unsigned j=0;j<n;j++){
        y[j]=et_code(x[j],349985421095ull,17,0);
        z[j]=et_code(x[j],116661807031ull,91,30);
        legacy[j]=es_code(x[j],349985421095ull,0);
    }
}
int export_report(int fd,const ESTable *p,ETSource *x,unsigned count,
                  const uint8_t *mark,ESTransfer *results) {
    ESBuffer state={0};
    _Static_assert(sizeof(ETSource)==180 && sizeof(ESBuffer)==528,"record layout");
    FILE *file=fd>=0?fdopen(dup(fd),"ab"):NULL;
    if(fd>=0 && !file)return -1;
    int saved=0;
    for(unsigned i=0;i<count;i++) {
        ESTransfer *ans=results+i;
        for(int a=1;a>=0;a--){
            x[i].prefix=(unsigned)a;
            if(mark[i] && file){
                if(!fwrite(p,sizeof(*p),1,file) || !fwrite(x+i,sizeof(*x),1,file) ||
                    !fwrite(&state,sizeof(state),1,file) || !fwrite(ans,sizeof(*ans),1,file))return -2;
            }
            entry(p,x+i,&state,ans);
            if(mark[i] && file){
                if(!fwrite(&state,sizeof(state),1,file) || !fwrite(ans,sizeof(*ans),1,file))return -3;
                saved++;
            }
        }
    }
    if(file && fclose(file))return -4;
    return saved;
}
#endif
