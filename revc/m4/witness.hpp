#pragma once
// Fixture for a 2 kHz joint sensor that reports in the next 50 us
// control update. Different errors before and after readout are distinct.
// The arm equations remain rigid. Here we disturb only the observation.
struct Witness {
    unsigned load=0,start=0,words=0;
    bool shared=false;
    double offset=0.,clearance=0.,stiffness=0.,largest=0.,effort=0.,extreme=0.;
    int failed=-1;
    std::string disturbance;

    void setup(Circuit& c,Cortex& chip) {
        auto& s=c.ctrl.cfg;
        require(bool(std::cin>>s.review>>s.tolerance>>shared>>offset>>clearance>>stiffness>>disturbance),
                "witness inputs");
        s.ratio=unsigned(c.motor.p.gear);
        require(s.review<=1 && (s.ratio==8 || s.ratio==12) && clearance>=0. &&
                stiffness>=0. && s.tolerance>0 && s.tolerance<=8192,"load sensor model");
        chip.setup(s);
    }
    void begin(Circuit& c,int frame) {
        if(frame%10)return;
        double mean=effort*.1;
        effort=0.;
        double extra=offset;
        if(std::abs(mean)>1.e-9)extra-=std::copysign(.5*clearance,mean);
        if(stiffness>0.)extra-=mean/stiffness;
        if(c.ctrl.bad<0)largest=std::max(largest,std::abs(extra));
        double point=c.motor.joint.q+extra;
        if(!c.broken || disturbance!="missing") {
            if(c.broken && disturbance=="flipped")point=-point;
            if(c.broken && disturbance=="branch")point+=tau/(7u*c.ctrl.cfg.ratio);
            if(c.broken && disturbance=="quarter")point+=tau/(28u*c.ctrl.cfg.ratio);
            if(!c.broken || disturbance!="frozen")
                load=unsigned(std::lround(point*65536./tau))&65535u;
            start=c.ctrl.seq+1u;
        }
    }
    void publish(Circuit& c,int request) {
        auto& in=c.ctrl.in;
        in.wanted=request;
        in.source=c.ctrl.seq;
        in.load=load;
        in.start=start;
    }
    void finish(Circuit& c,const Circuit::Stats& data) {
        auto& h=c.ctrl;
        effort+=data.q*c.motor.p.Kt*c.motor.p.gear;
        int k=int(h.seq)-1;
        if(k%10==1 && (h.bad<0 || h.bad==k)) {
            ++words;
            // This diagnostic uses the captured previous angle saved
            // outside the calculation, including on the rejecting frame.
            double u=std::remainder(double(previous)-double(load)*h.cfg.ratio*7.,65536.);
            extreme=std::max(extreme,std::abs(u));
            if(failed<0 && std::abs(u)>h.cfg.tolerance)failed=k;
        }
        previous=h.in.angle;
    }
    unsigned previous=0;
    void emit(std::ostream& out) const {
        out<<" "<<words<<" "<<largest*1000.<<" "<<extreme<<" "<<failed;
    }
};
