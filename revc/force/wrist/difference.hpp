// Reuse the calibrated channel without sharing the observations between
// opposite edges. The mean uses the two force estimates, never true tilt.
struct Pair {
    Sight near{},far{};
    int choice=0,serial=0;
    bool lost=false,overload=false;
    double left=0.,right=0.,output=0.;
    void prepare(const Properties& p,std::istream& in) {
        near.prepare(p,in);
        far.prepare(p,in);
        if(!(in>>left>>right>>choice) || !(left>0. && right>0. && choice>=0 && choice<=2))
            throw std::invalid_argument("optical radius");
    }
    void tick(double gauge,double distance,double sine,double time,double dt,const Properties& p) {
        near.coarse.lost=lost;
        near.lost=far.lost=lost;
        near.tick(gauge,distance+left*sine,time,dt,p);
        far.tick(gauge,distance-right*sine,time,dt,p);
    }
    void sample() {
        near.sample();
        far.sample();
        if(!choice) {
            overload=near.coarse.overload;
            serial=near.coarse.serial;
            output=near.coarse.output;
        } else {
            overload=near.overload || (choice==2 && far.overload);
            serial=near.serial;
            output=choice==2?.5*(near.output+far.output):near.output;
        }
    }
};
