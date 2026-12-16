// A position sensor reports the number of marks passed, without
// access to the contacting surface or to the wall. Compare a uniform
// scale with alternate early and late transitions of two grating tracks.
struct Ruler {
    int every=1,delay=0,shift=-1,lost=0;
    double skew=0.,bend=0.,phase=0.,held=0.;
    double buffer[16]={};
    void read(std::istream& in) {
        if(!(in>>skew>>bend>>phase>>every>>delay>>shift>>lost)
              || !(std::abs(skew)<=.5 && bend>=0. && bend<=.00002 &&
                   std::abs(phase)<=7. && every>=1 && every<=8 &&
                   delay>=0 && delay<16 && shift>=-1 && std::abs(lost)<=64))
            throw std::invalid_argument("ruler");
    }
    double observe(int j,double actual,double noise,double pitch) {
        if(j%every==0) {
            double signal=actual+noise;
            if(bend>0.)signal+=bend*std::sin(3141.592653589793*actual+phase);
            // A and B have 50% duty. Move only the odd boundaries.
            // For +45 electrical degrees the spacing alternates
            // between 1.5 and 0.5 counts. Preserve the mean period.
            if(skew==0.)held=quantize(signal,pitch);
            else {
                if(!(pitch>0.))throw std::invalid_argument("zero spacing");
                double p=signal/pitch+.5;
                double base=2.*std::floor(p/2.);
                held=(base+(p-base>=1.+skew?1.:0.))*pitch;
            }
        }
        buffer[j%16]=held;
        return buffer[(j+16-delay)%16]+((shift>=0 && j>=shift)?lost*pitch:0.);
    }
};
