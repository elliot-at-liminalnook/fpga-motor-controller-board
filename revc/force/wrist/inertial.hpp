// A housing-mounted accelerometer with a separate 4 kHz sample clock.
// Gravity belongs to the virtual instrument. It also sees bias, noise,
// clipping and the mean physical acceleration over one sampling period.
struct Acceleration {
    static constexpr double g=9.80665;
    static constexpr double step=5.*frame;
    double last=0.,bias=0.,noise=0.,scale=0.,filtered=g,delivered=g;
    double queue[17]{};
    int count=0,delay=0,fault=0,when=-1;
    strain::Channel random{};
    void configure(std::istream& in) {
        if(!(in>>scale>>bias>>noise>>delay>>random.seed>>when>>fault)
              || !(scale>=.8 && scale<=1.2 && std::abs(bias)<=.1 &&
                   noise>=0. && noise<=.005 && delay>=0 && delay<17 &&
                   when>=-1 && fault>=0 && fault<=5 && random.seed!=0))
            throw std::invalid_argument("accelerometer");
        filtered=delivered=(scale+bias)*g;
        for(double& x:queue)x=filtered;
    }
    void capture(int j,double housing_speed) {
        if(j%5!=4)return;
        double actual=(housing_speed-last)/step;
        last=housing_speed;
        double reading=(actual+g)*scale+g*(bias+noise*std::sqrt(2000.)*random.random());
        // The pole is evaluated at the instrument rate. The following
        // sample queue also represents conversion and transport latency.
        filtered+=(-std::expm1(-6.283185307179586*1048.*step))*(reading-filtered);
        queue[count%17]=quantize(cap(filtered,8.*g),g/4096.);
        double sample=queue[(count+17-delay)%17];
        ++count;
        if(when>=0 && j>=when) {
            if(fault==1)sample=delivered;
            if(fault==2)sample=-sample;
            if(fault==3)sample=g;
            if(fault==4)sample+=.05*g*std::sin(6.283185307179586*39.*j*frame);
            if(fault==5)sample=0.;
        }
        delivered=sample;
    }
};

// Continuously filter the received channel. No force, simulated
// acceleration, velocity, joint states or contact point enter this map.
struct Attenuate {
    double gain=0.,limit=0.,alpha=0.,slow=0.,twice=0.,low=0.,use=0.;
    void read(std::istream& in){
        double freq=0.;
        if(!(in>>gain>>freq>>limit) || !(std::abs(gain)<=.25 && freq>=5. && freq<=200. &&
                                        limit>=0. && limit<=.03))
            throw std::invalid_argument("acceleration coefficient");
        alpha=pole(freq);
    }
    double command(double sample,bool permitted,int j) {
        if(!j)slow=sample;
        slow+=alpha*(sample-slow);
        double fast=sample-slow;
        twice+=alpha*(fast-twice);
        low+=alpha*(fast-twice-low);
        use=permitted?cap(low*gain,limit):0.;
        return use;
    }
};
