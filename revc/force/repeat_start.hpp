// Private 50 Hz experiment. A saved coefficient pair is the local
// correction, in newtons, for a signed burst. The checker has a copy
// of the authorized target, direction and number of 50 us frames.
struct SavedCycle {
    double sine=0.,cosine=0.;
    int direction=0,allowed=0,strategy=0;
};
static SavedCycle previous_cycle;
extern "C" int configure_start(double u,double v,int direction,int allowed,int strategy){
    previous_cycle={0.,0.,0,0,2};
    if(!std::isfinite(u) || !std::isfinite(v) || std::hypot(u,v)>.035 ||
        direction< -1 || direction>1 || allowed<0 || allowed>14800 ||
        strategy<0 || strategy>2 || (strategy && !direction && (u || v)))return -1;
    previous_cycle={u,v,direction,allowed,strategy};
    return 0;
}

struct Burst {
    int arm=0;
    bool finished=false;
    bool valid(double target) {
        const auto& c=previous_cycle;
        if(!c.strategy)return true;
        if(finished)return false;
        if(c.strategy==2){
            double expected=4.+c.direction*.020*
                std::sin(tau*double((arm%400)/10)/40.);
            if(arm>=c.allowed || !std::isfinite(target) || abs(target-expected)>1.e-8)finished=true;
        }
        if(finished)return false;
        ++arm;
        return true;
    }
};
