#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <limits>

namespace equivalent {
// This plant owns the table. Nothing in the control or observer receives it.
struct Trace {
    const double *grid=nullptr,*points=nullptr;
    int n=0;
    double delay=0.,heat=0.,low=1.e9,high=0.,min_t=1.e9,max_t=0.,peak=0.;
    unsigned count=0;
    double *slots=nullptr;
    int capacity=0;

    double event(double supply,double amps,bool rising) {
        low=std::min(low,supply);high=std::max(high,supply);
        peak=std::max(peak,std::abs(amps));
        if(supply<38. || supply>46. || amps<grid[0] || amps>grid[n-1])
            return -1.;
        int j=std::clamp(int(std::upper_bound(grid,grid+n,amps)-grid),1,n-1);
        int rail=supply<42. ? 0:1;
        double a=(amps-grid[j-1])/(grid[j]-grid[j-1]);
        double b=(supply-38.)/4.-rail;
        auto value=[&](int key) {
            auto row=[&](int r) {
                auto p=points+4*(n*r+j-1)+key;
                return p[0]+a*(p[4]-p[0]);
            };
            return (1.-b)*row(rail)+b*row(rail+1);
        };
        double d=value(!rising);
        double w=value(2+!rising);
        min_t=std::min(min_t,d);
        max_t=std::max(max_t,d);
        delay+=d;
        heat+=w;
        if(int(count)/18>=capacity)return -1.;
        slots[count/18]+=w;
        ++count;
        return d*1.e-9;
    }
};
inline thread_local Trace data{};
}
extern "C" void voltage_model(int count,const double *grid,const double *points,
                              double *heat,int size) {
    equivalent::data=equivalent::Trace{};
    auto &m=equivalent::data;
    m.n=count;m.grid=grid;m.points=points;m.slots=heat;m.capacity=size;
}
extern "C" void voltage_result(double *x) {
    auto &m=equivalent::data;
    x[0]=m.count;x[1]=m.heat;x[2]=m.low;x[3]=m.high;
    x[4]=m.peak;x[5]=m.min_t;x[6]=m.max_t;x[7]=m.delay;
    equivalent::data=equivalent::Trace{};
}
