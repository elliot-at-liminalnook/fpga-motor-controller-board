// Local traces and boundary injections. Never write hardware registers.
#include "carry.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <limits.h>

_Static_assert(sizeof(unsigned)==4 && sizeof(Sequence)==36, "Native trace layout");

static void invalid(Carry s, unsigned p, unsigned mode, const unsigned v[3]) {
    Sequence out;
    for(unsigned j=0;j<3;j++)
        for(unsigned k=0;k<3;k++)out.width[k][j]=555;
    assert(!voltage_counts(&s,p,mode,v,&out));
    assert(!s.mode);
    for(unsigned j=0;j<3;j++) {
        assert(!s.remainder[j]);
        for(unsigned k=0;k<3;k++)assert(!out.width[k][j]);
    }
}

static void test(void) {
    unsigned v[3]={700*ticks_unit,700*ticks_unit,700*ticks_unit};
    for(unsigned mode=1;mode<=3;mode+=2) {
        Carry initial={{123,-1,0},mode};
        invalid(initial,0,mode,v);
        invalid(initial,2,mode,v);
        invalid(initial,1,0,v);
        invalid(initial,1,4-mode,v);
        invalid(initial,1,UINT_MAX,v);
        for(unsigned k=0;k<3;k++) {
            Carry s=initial;
            s.mode=0;
            invalid(s,1,mode,v);
            s=initial;
            s.remainder[k]=INT_MIN;
            invalid(s,1,mode,v);
            s.remainder[k]=ticks_unit/2;
            invalid(s,1,mode,v);
            s.remainder[k]=-ticks_unit/2-1;
            invalid(s,1,mode,v);
            v[k]=UINT_MAX;
            invalid(initial,1,mode,v);
            v[k]=ticks_min*ticks_unit-1;
            invalid(initial,1,mode,v);
            v[k]=ticks_max*ticks_unit+1;
            invalid(initial,1,mode,v);
            v[k]=700*ticks_unit;
        }
        // Exercise every possible incoming fractional remainder, including ties.
        for(int r=-2048;r<2048;r++) {
            Carry s={{r,r,r},mode};
            Sequence out;
            unsigned x[3]={112*ticks_unit,1288*ticks_unit,700*ticks_unit+1536};
            assert(voltage_counts(&s,1,mode,x,&out));
            assert(s.mode==mode);
            for(unsigned k=0;k<3;k++) {
                unsigned sum=0;
                for(unsigned j=0;j<3;j++) {
                    unsigned b=out.width[j][k];
                    assert(b>=112 && b<=1288);
                    sum+=b;
                }
                assert(out.width[0][k]==out.width[2][k]);
                assert(s.remainder[k]>=-2048 && s.remainder[k]<2048);
                assert((int)(sum*4096*mode/3)+s.remainder[k]==(int)(mode*x[k])+r);
            }
        }
    }
}

int main(void) {
    test();
    FILE *input=fopen("in.bin","rb");
    FILE *output=fopen("out.bin","wb");
    assert(input && output);
    unsigned row[4];
    Carry current={{0,0,0},0};
    size_t n=0,reset=0;
    while(fread(row,1,sizeof(row),input)==sizeof(row)) {
        Sequence seq;
        unsigned ok=voltage_counts(&current,row[0]!=0,row[0],row+1,&seq);
        if(!row[0]) {
            assert(!ok);
            ++reset;
            continue;
        }
        assert(ok && fwrite(&seq,1,sizeof(seq),output)==sizeof(seq));
        ++n;
    }
    assert(feof(input) && !ferror(input));
    assert(fclose(input)==0 && fclose(output)==0);
    printf("8192 remainder cases, %zu resets, %zu applied sequences\n",reset,n);
    return 0;
}
