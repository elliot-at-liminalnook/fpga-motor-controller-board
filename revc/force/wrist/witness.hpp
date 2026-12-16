// Compare the delivered pressure with a separate tap on the two
// calibrated edge words. Check slow bias against the existing strain
// bridge. Neither test can establish contact or request more motion.
struct Witness {
    static constexpr double unit=.00980665;
    static constexpr int length=640;
    double travel=0.,window[length]={},total=0.;
    int samples=0,steps=0,bad=0;
    double estimate[64]={};
    int number[64]={};
    bool check=false,armed=false;
    void read(std::istream& in) {
        int enabled;
        if(!(in>>enabled) || enabled<0 || enabled>1)throw std::invalid_argument("pressure witness");
        check=enabled;
    }
    unsigned inspect(const Reading& r,const Pair& pair,double target) {
        if(!check)return 0u;
        const int slot=pair.serial&63,seen=r.serial&63;
        // Separate rounded words from ahead of the combined path. At
        // most 60 frames of delivery delay in this fixture.
        number[slot]=pair.serial;
        estimate[slot]=.5*(quantize(pair.near.output,unit*.001)
                           +quantize(pair.far.output,unit*.001));
        bool wrong=number[seen]!=r.serial || std::abs(estimate[seen]-r.force)>.002*unit;
        bad=wrong?bad+1:0;
        unsigned code=bad>=2?524288u:0u;
        const double gauge=pair.near.coarse.output;
        // One approach only. Estimate the coarse bridge zero over the
        // reach. A roughly stationary start and end cancel most inertia.
        if(target<=0.) {
            if(!armed){travel+=gauge;++samples;}
            return code;
        }
        armed=true;
        if(samples<2000)return code|1048576u;
        double next=gauge-travel/samples-r.force;
        total+=next-window[steps%length];
        window[steps%length]=next;
        ++steps;
        if(steps>=length && std::abs(total)>length*unit*.032)code|=1048576u;
        return code;
    }
};
