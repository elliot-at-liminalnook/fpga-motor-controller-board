#define _POSIX_C_SOURCE 200809L
#include "../controller/inspect.h"

void entry(const EIProfile *p,const EIPair *x,EIHistory *s,unsigned *r) {
    *r=ei_watch(p,x,s);
}

#ifndef __arm__
/* Only the native runner has this capture helper. Store consecutive
   snapshots for comparison with the cross-compiled implementation. */
#include <stdio.h>
#include <unistd.h>
int capture(int fd,const EIProfile *p,const uint8_t *src,unsigned n,
            const uint8_t *chosen,unsigned *out) {
    EIHistory s={0};
    FILE *file=fd>=0?fdopen(dup(fd),"ab"):NULL;
    if(fd>=0 && !file)return -1;
    unsigned saved=0;
    for(unsigned i=0;i<n;i++) {
        EIPair x;
        for(unsigned j=0;j<12;j++) {
            x.a[j]=src[26u*i+j];x.b[j]=src[26u*i+12u+j];
        }
        unsigned r=0;
        if(chosen[i] && file) {
            if(!fwrite(p,sizeof(*p),1,file) || !fwrite(&x,sizeof(x),1,file) ||
                !fwrite(&s,sizeof(s),1,file)||!fwrite(&r,sizeof(r),1,file))return -2;
        }
        entry(p,&x,&s,&r);
        out[i]=r;
        if(chosen[i] && file) {
            if(!fwrite(&s,sizeof(s),1,file)||!fwrite(&r,sizeof(r),1,file))return -3;
            saved++;
        }
    }
    if(file && fclose(file))return -4;
    return (int)saved;
}
#endif
