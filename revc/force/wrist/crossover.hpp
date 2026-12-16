// Fast motion of the carriage with respect to a stiff, stationary object
// also moves the spring shades. Give this reading limited authority after
// arrival. The independent plausibility check still gets unfiltered data.
struct CrossOver {
    double weight=0.,alpha=0.,time=0.,base=0.,displacement=0.;
    bool engaged=false;
    void configure(std::istream& in) {
        double hz;
        if(!(in>>weight>>hz>>time) || !(weight>=0. && weight<=1.25 && hz>=0. &&
                     hz<=80. && time>=0. && time<=.2))
             throw std::invalid_argument("sensor crossover");
        alpha=pole(hz);
    }
    double follow(double pos,double indication,int elapsed) {
        if(!alpha || elapsed<0 || elapsed*frame<time) {
            engaged=false;
            return pos;
        }
        double local=cap(indication/7.5,.0003);
        if(!engaged) {
            base=pos;displacement=local;
            engaged=true;
        }
        base+=alpha*(pos-base);
        displacement+=alpha*(local-displacement);
        // Long term, follow the carriage ruler, even if the pressure
        // indication drifts. Never infer more than 20 um from this blend.
        return pos+cap(base-pos+weight*(local-displacement),.00002);
    }
};

struct Transitions {
    double span=0.;
    double previous[8]={};
    unsigned n=0;
    bool check(double pos,bool enabled) {
        bool suspect=false;
        if(enabled && span>0.)
            for(unsigned i=0;i<std::min(8u,n);i++)
                if(std::abs(pos-previous[i])>span)suspect=true;
        previous[n%8]=pos;
        ++n;
        return suspect;
    }
};
