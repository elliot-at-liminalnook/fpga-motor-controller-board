// Direct view of the simulated fixture. Only the ordinary controller
// observation enters the local algorithm above the actuator.
#include "stylus.hpp"
#include <sstream>
#include <cstdio>
#include <string>
#include <locale>

namespace stylus {
struct Curve {
    double y,v,a,b;
    Curve(const double* start,const double* end) {
        y=start[0];v=start[1]*frame;
        double d=end[0]-y;
        double u=end[1]*frame;
        a=3.*d-2.*v-u;
        b=-2.*d+v+u;
    }
    double at(double t) const {return y+t*(v+t*(a+t*b));}
    double rate(double t)const{return (v+t*(2.*a+3.*b*t))/frame;}
};
void sample(const Line& row,double* values,int width) {
    int i=0;
#define Y(name) values[i++]=row.name;
#include "readout.def"
#undef Y
    if(i!=width)throw std::logic_error("stylus row padding");
}
void run(Tool& a,int n,int nstep,const double* inputs,double* traces,int width) {
    const double dt=frame/nstep;
    for(int j=0;j<n;j++) {
        auto here=inputs+6*j,next=here+6;
        Curve base(here,next),wall(here+2,next+2);
        if(!(here[4]>=-1. && here[4]<50. && here[5]>=0. &&
             here[5]<=8. && here[5]==int(here[5])))throw std::logic_error("request fields");
        a.start(j,here[0],here[2],{here[4],int(here[5])});
        for(int k=0;k<nstep;k++) {
            double at=double(k)/nstep;
            a.advance(base.at(at),base.rate(at),wall.at(at),wall.rate(at),dt);
        }
        a.finish(next[0],next[1],next[2]);
        sample(a.out,traces+j*width,width);
    }
}
} // namespace stylus

extern "C" int stand(const char* args,int n,int steps,const double* inputs,int rows,int width,
                     double* result,char* reason,unsigned size) {
    try {
        if(n<=0 || n>200000 || rows!=n+1 || steps<4 || steps>10000 ||
           width!=int(sizeof(stylus::Line)/sizeof(double)))
            throw std::logic_error("invalid stand dimensions");
        for(int i=0;i<6*rows;i++)if(!std::isfinite(inputs[i]))
            throw std::logic_error("nonfinite stand input");
        std::istringstream spec(args);
        spec.imbue(std::locale::classic());
        stylus::Tool tool;
        tool.configure(spec);
        std::string extra;
        if(spec>>extra)throw std::logic_error("unexpected fields");
        if(inputs[2]!=tool.p.level || inputs[0]!=0. || inputs[1]!=0.)
            throw std::logic_error("stand origin");
        stylus::run(tool,n,steps,inputs,result,width);
        return 0;
    } catch(const std::exception& e){
        std::snprintf(reason,size,"%s",e.what());
        return 1;
    }
}
