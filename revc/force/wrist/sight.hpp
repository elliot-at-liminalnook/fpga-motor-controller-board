// Included inside the temporary stylus namespace, immediately after ADC.
struct Sight {
    ADC coarse{};
    Light emitter{};
    Divider scale{};
    int serial=0;
    bool overload=false,lost=false;
    double elapsed=0.,output=0.;
    void prepare(const Properties& p,std::istream& in) {
        coarse.prepare(p);
        emitter.read(in);
        scale.load(in);
    }
    void tick(double gauge,double displacement,double t,double dt,const Properties& p) {
        // Keep a different measurement for the two-arm coarse response.
        coarse.tick(gauge,t,dt,p);
        elapsed+=dt;
        if(elapsed+1.e-14<.000005)return;
        emitter.step_time(displacement,t,elapsed);
        elapsed=0.;
    }
    void sample() {
        double a=emitter.reading(0,overload),b=emitter.reading(1,overload);
        double v=scale.measure(a,b,overload);
        if(!lost){output=v;++serial;}
    }
};
