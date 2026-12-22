#include "../controller/strip.h"
typedef struct { EXTable third; ELRing r; ELSpan span; } ELImage;
void entry(const EXTable *pair,const ELImage *image,unsigned *sticky,EGTotal *total) {
    *sticky|=el_strip(&pair[0],&pair[1],&image->third,&image->r,&image->span,total);
}
