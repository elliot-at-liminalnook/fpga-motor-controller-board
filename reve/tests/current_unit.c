#include "../controller/current.h"
#include <assert.h>
#include <math.h>
#include <limits.h>
#include <stdio.h>

int main(void) {
    for(int i=-10000;i<=10000;++i) {
        double a=.0001*i;
        EPair w=e_rot((float)a);
        assert(hypot(w.x-cos(a),w.y-sin(a))<2.e-7);
        float x[3];
        e_phases(w,x);
        EPair y=e_clarke(x[0],x[1],x[2]);
        assert(hypot(w.x-y.x,w.y-y.y)<2.e-7);
    }
    ECalibration cv={128,65536,{0,0,0},{.001f,.001f,.001f}};
    EIntegral a;
    EPair q;
    assert(e_cal_ok(&cv));
    e_begin(&a);
    for(int i=0;i<128;++i) {
        int k=i<64 ? -65535:65534;
        int code[3]={k,k,k};
        assert(!e_average(&cv,&a,e_xy(1,0),0,1,&q));
        e_measure(&a,&cv,code);
    }
    assert(a.sum[0]==-64 && a.moment[0]==4096*(65534+65535));
    assert(e_average(&cv,&a,e_xy(1,0),.5f,1,&q));
    int fail[3]={INT_MIN,INT_MAX,-65536};
    e_measure(&a,&cv,fail);
    assert(!e_average(&cv,&a,e_xy(1,0),0,1,&q));
    e_begin(&a);
    e_measure(&a,&cv,fail);
    assert(a.clip==7);

    const EDrive p={15,3,1400,112,.120f,.014f,152.f,.32f,60,90,20,60};
    assert(e_drive_ok(&p));
    EFrame f={1,1,1,48,.05f,{0,0},{1,0},0,.8f};
    EHistory h={0};
    EAction z={0};
    double n=0.;
    for(int i=0;i<1000;++i) {
        h.integral=e_xy(0,0);
        assert(!e_control(&p,&f,&h,&z) && z.valid==3 && !z.limited);
        for(int m=0;m<3;++m) {
            float u[3];
            for(int k=0;k<3;++k) {
                assert(z.width[m][k]>=112 && z.width[m][k]<=1288);
                u[k]=(float)z.width[m][k];
            }
            n+=e_clarke(u[0],u[1],u[2]).x*(48./1400);
        }
        ++f.sequence;
    }
    assert(fabs(n/3000.-.0067)<1.2e-5);
    f.turn=.48f;
    assert(!e_control(&p,&f,&h,&z) && z.valid==3 && z.limited==1);
    for(int i=0;i<3;++i) assert(!h.remainder[i]);
    ++f.sequence;
    EHistory safe=h;
    EFrame good=f;
    for(int k=0;k<14;++k) {
        h=safe;
        f=good;
        EDrive config=p;
        switch(k) {
            case 0:f.turn=NAN; break;
            case 1:f.age=INFINITY; break;
            case 2:f.bus=19; break;
            case 3:f.observed=2; break;
            case 4:f.permit=0; break;
            case 5:f.current=e_xy(82,70); break;
            case 6:f.request=60.1f; break;
            case 7:f.sequence-=1; break;
            case 8:config.half=0; break;
            case 9:config.guard=0; break;
            case 10:h.integral.y=NAN; break;
            case 11:h.remainder[2]=INFINITY; break;
            case 12:f.axis=e_xy(0,0); break;
            case 13:f.request=NAN; break;
        }
        unsigned reason=e_control(&config,&f,&h,&z);
        assert(reason && !z.valid);
        assert(e_control(&p,&good,&h,&z)==reason && !z.valid);
    }
    puts("20001 rotations, full aperture, fractional pulse mean, 14 latched refusals");
}
