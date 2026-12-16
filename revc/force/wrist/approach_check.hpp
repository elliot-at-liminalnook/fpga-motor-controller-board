// Independent of the tool state machine. Compare progress from the
// largest received coordinate before the first sustained indication of
// pressure. A falling pressure command is allowed to cause retraction.
struct ApproachCheck {
    double bound=0.,highest=0.,terminal_error=0.;
    int samples=0,delay=-1;
    bool enabled=false,active=false,seen=false;
    void load(std::istream& in) {
        if(!(in>>bound>>terminal_error>>delay) || !(bound>=0. && bound<=.001 &&
             std::abs(terminal_error)<=5. && delay>=-1 && delay<=1000))
             throw std::invalid_argument("approach and isolation test");
        enabled=bound>0.;
    }
    bool reverse(const Reading& r,double target) {
        if(!enabled)return false;
        if(target<=0.) {
            samples=0;
            active=seen=false;
            return false;
        }
        if(!active) {
            highest=r.position;
            active=true;
        }
        if(seen)return false;
        highest=std::max(highest,r.position);
        if(highest-r.position>bound)return true;
        samples=r.force>.18*.00980665?samples+1:0;
        seen=samples>=12;
        return false;
    }
    // A fault before the proposed independent disconnect persists
    // until it opens. A negative delay leaves the fault energized.
    double drive(int j,int denied)const{
        if(denied<0 || delay<0 || j-denied<delay)return terminal_error;
        return 0.;
    }
};
