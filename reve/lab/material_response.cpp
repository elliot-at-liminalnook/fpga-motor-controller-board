#include "preslip.hpp"
#include <cstring>
extern "C" int displacement(const double *law,const double *pressure,const double *x,
                  int n,double* y) {
    for(int i=0;i<n;++i){
        auto a=microslip::flow(law[4*i],law[4*i+1],pressure[i],x[i],law[4*i+2]>0.);
        y[3*i]=a.end;y[3*i+1]=a.mean;y[3*i+2]=a.derivative;
    }
    return 0;
}

extern "C" int sinusoid(double mass,double frequency,double peak,double viscous,double start,
                        double scale,double fraction,double spread,int shape,double h,
                        int count,double *z) {
    try {
        effort::Setting s;
        s.J=mass;
        s.efficiency=(1.-.5*fraction)/(1.+.5*fraction);
        microslip::Stand rig{};
        rig.p={double(shape),spread,1.,scale,viscous,0.};
        rig.setup(s);
        for(int i=0;i<count;i++){
            double t=(i+.5)*h;
            rig.step(peak*std::sin(start+effort::tau*frequency*t),0.,h);
            double row[]={rig.body.rotor.q,rig.body.rotor.w,rig.link(),
                          rig.mech_error,rig.bank.lost,rig.bank.elastic};
            std::memcpy(z+6*i,row,sizeof(row));
        }
        return 0;
    } catch(const std::exception& e) {
        std::fprintf(stderr,"reference: %s\n",e.what());
        return -1;
    }
}
