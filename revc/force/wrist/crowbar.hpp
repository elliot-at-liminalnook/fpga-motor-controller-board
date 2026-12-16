// A separate current comparison drives a latched source inhibitor.
// Sampled at each integration step. Include the threshold error in point.
// No controller measurement or command is necessary to interrupt drive.
struct Crowbar {
    double point=0.,delay=0.,started=-1.,when=-1.;
    void prepare(std::istream& in){
        if(!(in>>point>>delay) || !(point>=0. && point<1.5 && delay>=0. && delay<=.001))
            throw std::invalid_argument("current stop");
    }
    void tick(double time,double amps,double& applied){
        if(point<=0.)return;
        if(started<0. && std::abs(amps)>=point)started=time;
        if(started>=0. && time+1.e-14>=started+delay) {
            applied=0.;
            if(when<0.)when=time;
        }
    }
};
