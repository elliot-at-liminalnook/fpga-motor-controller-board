// Included after the pressure channel. This observer can only request a stop.
// Inputs are a command tap, sample words, an independent bridge conversion
// and a simulated terminal voltage sampler. It receives no object truth.
struct Lookout {
    int options=0,broken=0,start=-1,age=0;
    int n=0,bad=0,previous=0;
    double factor=1.,offset=0.,rms=0.,place=0.,pressure=0.;
    double desired=0.,old=0.,diff=0.,floor=0.,slope=0.,level=0.;
    strain::Channel stream{};
    void read(std::istream& in) {
        if(!(in>>options>>broken>>start>>factor>>offset>>rms>>floor>>slope>>level>>stream.seed)
                 || !(options>=0 && options<=15 && start>=-1 && broken>=0 && broken<=4 &&
                   factor>.1 && factor<1.9 && rms>=0. && floor>=0. && slope>=0. &&
                   level>0. && stream.seed))
            throw std::invalid_argument("guide observer");
    }
    unsigned observe(int j,const Reading& r,double request,double target,
                   const ADC& gauge,double recorded) {
        unsigned code=0;
        bool loss=start>=0 && j>=start;
        double volts=quantize(cap(factor*recorded+offset+rms*stream.random(),6.),12./4096.);
        if(loss && broken==1)volts=old;  // common reporting failure
        bool implausible=std::abs(volts-old)>floor+slope*std::abs(old);
        bad=implausible?bad+1:0;
        if((options&8) && bad>=3)code|=8192;
        old=desired;
        desired=request;
        if(j>0 && (options&1) && std::abs(place-r.position)>.00005)code|=1024;
        if(j>0 && (options&2) && target>0. && pressure-r.force>.45*.00980665)code|=2048;
        pressure=r.force;
        place=r.position;
        double coarse=gauge.output;
        if(loss && broken==2)coarse=0.;
        if(loss && broken==3)coarse=-coarse;
        if(previous!=gauge.serial && !(loss && broken==4)) {
            previous=gauge.serial;
            age=0;
        } else ++age;
        if((options&4) && (age>12 || gauge.overload))code|=16384;
        if(target>0.) {
            // Average the difference with time constant 0.6 ms.
            diff+=(1.-std::exp(-frame/.0006))*(coarse-r.force-diff);
            n=std::abs(diff)>level?n+1:0;
            if((options&4) && n>=6)code|=4096;
        } else {diff=0.;n=0;}
        return code;
    }
};
