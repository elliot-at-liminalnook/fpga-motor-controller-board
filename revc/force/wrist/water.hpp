// A neck of liquid forms on first solid contact. Separation stretches
// it until it breaks. Positive velocity closes the gap. Surface work is
// signed and distinct from the dissipative part of the pull.
struct Water {
    int joins=0,breaks=0,kind=0;
    double peak=0.,limit=0.,aa=0.,bb=0.,B=0.,film=0.,clip=0.;
    double work=0.,dissipated=0.;
    bool wet=false;
    void prepare(std::istream& in) {
        if(!(in>>kind>>peak>>limit>>aa>>bb>>B>>film>>clip) ||
           !(kind>=0 && kind<=2 && peak>=0. && limit>0. && aa>0. &&
             bb>0. && B>0. && film>=0. && clip>0.))
            throw std::invalid_argument("water bridge");
    }
    double fraction(double gap)const{
        return 1.-gap/std::sqrt(gap*gap+B);
    }
    double pull(double h,double v,double dt,Line& out) {
        if(!kind)return 0.;
        if(h<=0. && !wet){wet=true;++joins;}
        if(h>=limit && wet){wet=false;++breaks;}
        if(!wet)return 0.;
        double x=std::max(h,0.)/limit;
        double capillary=peak*(kind==1?(1.+aa*x)/(1.+bb*(aa+x)*x):
                                fraction(std::max(0.,h)));
        double drag=0.;
        if(film>0. && h>=0. && v<0.) {
            // Sensitivity to resisting squeeze-film separation only.
            double s=std::max(h,clip);
            drag=film*(-v)*square(fraction(s))/s;
        }
        work+=dt*capillary*v;
        dissipated-=dt*drag*v;
        out.liquid+=dt*(capillary+drag);
        out.pull_peak=std::max(out.pull_peak,capillary+drag);
        return capillary+drag;
    }
    void write(Line& out)const{
        out.active=wet;
        out.joins=joins;out.breaks=breaks;
        out.liquid/=frame;out.solid/=frame;
        out.wet_work=work;out.film_loss=dissipated;
    }
};
