#pragma once
#include "base.hpp"

// Parallel dry contacts. Each elastic stretch is bounded by its own
// local traction limit. The solver separates spring energy, irreversible
// motion at an interface and deformation common to the whole pad.
namespace touch {
#define FIELD(name, default_value) double name;
struct Shear {
#include "shear.def"
};
#undef FIELD

struct Response {
    double force=0., heat=0., energy=0.;
    double first=0., last=0., slipped=0., early=0.;
    double small_normal=0., small_shear=0.;
};

class Skin {
    struct Spring {
        double k=0., fraction=0., f=0., x=0.;
        int slip=0;
    };
    std::array<Spring,6> current{}, next{};
    int n=0;
    double kinetic,drag,probe;

    void add(double threshold,double stiffness,double limit) {
        require(n<6 && threshold>0. && stiffness>0. && limit>=0., "contact partitions");
        current[n++]={stiffness/threshold,limit};
    }

public:
    explicit Skin(const Shear& a) : kinetic(a.kinetic),drag(a.drag) {
        require(whole(a.kind,0.,3.) && a.stiffness>0. && a.stiffness<=5.e5
              && kinetic>0. && kinetic<=1. && drag>=0. && a.first>0. && a.first<1.
              && a.patch>0. && a.patch<1. && a.share>=0. && a.share<=1.
              && a.mismatch>0. && a.mismatch<=4., "tangential mechanics");
        if(!a.kind) add(1.,a.stiffness,1.);
        else if(a.kind==2.) {
            // The probe and main contact have different normal pressure
            // per unit of shear stiffness. Changing actual pressure leaves
            // the physical stiffness intact, including a missed patch.
            add(a.first,a.stiffness*a.patch,a.share*a.mismatch);
            add(1.,a.stiffness*(1.-a.patch),1.-a.share);
        } else {
            constexpr double travel[]={.02,.08,.24,.50,.75,1.};
            // Independent fit from the first five groups of Delhaye's
            // records. The elastic sphere uses exact secants at each knot.
            constexpr double human[]={.043255927185819,.1177183223488,.10194726868175,
                                      .2112287140592,.2867073604945,.23914240722994};
            constexpr double sphere[]={.00061032837925586,.0070164908955247,.04459046546866,
                                       .13712254347674,.31066017177982,.5};
            for(int i=0;i<6;++i) {
                double weight=a.kind==1. ? human[i] : sphere[i];
                add(travel[i],a.stiffness*weight,weight);
            }
        }
        probe=a.kind==2. ? a.share : current[0].fraction;
        next=current;
    }

    // Average shear over a specified relative travel in time h.
    // No commitment until the object equation has also converged.
    Response predict(double distance,double normal,double mu,double h) {
        require(normal>=0. && mu>=0. && mu<=5. && h>0.,"invalid friction input");
        double limit=normal*mu,capacity=0.,unused=0.,available=0.;
        Response out;
        int direction=(distance>0.)-(distance<0.);
        for(int i=0;i<n;++i) {
            const auto& state=current[i];
            auto& end=next[i];
            double full=state.fraction*limit;
            double start_cap=state.slip ? full*kinetic : full;
            double a=clamp(state.f,-start_cap,start_cap);
            double span=state.k*distance;
            double target=a+span;
            double cap=(direction && direction==state.slip) ? full*kinetic : full;
            double average;
            if(abs(target)>cap) {
                // Integrate up to the elastic limit before allowing slip.
                double boundary=std::copysign(cap,target);
                double elastic=span ? clamp((boundary-a)/span,0.,1.) : 0.;
                end.f=std::copysign(full*kinetic,target);
                average=.5*(a+boundary)*elastic+end.f*(1.-elastic);
                end.slip=full ? direction : 0;
            } else {
                average=.5*(a+target);
                end.f=target;
                end.slip=0;
            }
            end.x=end.f/state.k;
            capacity+=full;
            unused+=max(0.,cap-abs(average));
            if(!i) {
                out.small_normal=normal*probe;
                out.small_shear=average;
                available=unused;
            }
            out.energy+=.5*end.f*end.x;
            out.heat+=average*distance-.5*(end.f*end.x-state.f*state.x);
            if(i==0) out.early=full ? distance-(end.x-state.x) : 0.;
            if(i==n-1) out.slipped=full ? distance-(end.x-state.x) : 0.;
            out.force+=average;
        }
        double damp=clamp(drag*distance/h,-unused,unused);
        out.force+=damp;
        if(unused>0.) out.small_shear+=damp*(available/unused);
        out.heat+=damp*distance;
        out.first=next[0].x;
        out.last=next[n-1].x;
        require(out.heat>=-1.e-10 && abs(out.force)<=capacity+1.e-10,"active shear law");
        return out;
    }
    void commit() { current=next; }
};
} // namespace touch
