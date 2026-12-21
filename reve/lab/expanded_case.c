#include "../controller/expanded.h"
typedef struct { EXTable third; EGData x; } EXImage;
void entry(const EXTable *phases,const EXImage *image,unsigned *sticky,EGTotal *total) {
    *sticky|=ex_sum(&phases[0],&phases[1],&image->third,&image->x,total);
}
int expand_table(const ECorrection *in,EXTable *out) {return ex_expand(in,out);}
