#include "../controller/panel.h"
typedef struct { EXTable third; ELRing r; ELSpan span; } EVImage;
void entry(const EXTable *pair,const EVImage *image,unsigned *sticky,EGTotal *total) {
    *sticky|=ev_panel(&pair[0],&pair[1],&image->third,&image->r,&image->span,total);
}
