// Shift only the local monitor strobes and encoder latch. The motor
// and its acquisition still run on the original independent timebase.
template<class Base>
struct Aligned:Combined<Base> {
    using Parent=Combined<Base>;
    using Parent::Parent;
    double uncertainty=0.;
    double start(int i) const {
        return this->first+i*frame_s+(i%2?-uncertainty:uncertainty);
    }
    double sample_time(int n) const {
        return start(n/50)+(n%50+.5)*this->period;
    }
    double position(int n) const {
        return start(n)+25.*this->period-this->filter;
    }
    void prepared(Circuit& c) override {
        Parent::prepared(c);
        double interval;
        require(bool(std::cin>>interval>>uncertainty>>this->delivery)
            && interval>.85 && interval<=1. && std::abs(uncertainty)<=.1
            && this->delivery>=500 && this->delivery<=report_deadline,"trigger setup");
        this->period=interval*1.e-6;
        uncertainty*=1.e-6;
        this->serial=0;
        this->windows.at(0)=typename Parent::Slice{};
        while(sample_time(this->serial)<0.) {
            ++this->windows[0].samples;
            ++this->serial;
        }
        this->due=sample_time(this->serial);
        this->angle_time=position(0);
        require(this->angle_time>0. && sample_time(49)<frame_s
              && sample_time(50)-sample_time(49)>.75e-6
              && sample_time(100)-sample_time(99)>.75e-6,"window overlap");
    }
    void motion(Circuit& c,double dt) override {
        auto s=this->serial,t=this->timing;
        Parent::motion(c,dt);
        if(s!=this->serial)this->due=sample_time(this->serial);
        if(t!=this->timing)this->angle_time=position(this->timing);
    }
};
