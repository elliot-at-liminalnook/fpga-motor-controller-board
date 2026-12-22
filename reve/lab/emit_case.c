#define _POSIX_C_SOURCE 200809L
#include "../controller/sender.h"

void entry(const ESTable *p,const ESSource *x,ESBuffer *s,ESTransfer *r) {
    es_send(p,x,s,r);
}
#ifndef __arm__
#include <stdio.h>
#include <unistd.h>

int export_checks(int fd,const ESTable *p,ESSource *x,unsigned count,
                  const uint8_t *mark,ESTransfer *results) {
    ESBuffer state={0};
    _Static_assert(sizeof(ESSource)==172 && sizeof(ESBuffer)==528,"record layout");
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
