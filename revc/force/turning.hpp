// Included only by the disposable two-pad build, inside namespace touch.
// The robot has no access to this geometry, torque or the turning record.
// All coordinates are SI. Local closing +X, upward +Z. In the world frame
// X points right. A positive turn raises the right end of the object.
struct TurnPlan {
    bool release=false;
    double threshold=.001,side=.030,offset=0.,height=0.,inertia=.0003;
};
struct TurnSample {
    double loose,angle,omega,moment,mid_angle,left_x,right_x,left_z,right_z,work,error;
};
static thread_local TurnPlan trial{};
static thread_local std::vector<TurnSample> log_turn;

extern "C" void loosen(int on,double a,double half,double bias,double z,double J) {
    trial={bool(on),a,half,bias,z,J};
}
extern "C" int read_turn(int n,int columns,double* buffer) {
    if(n!=int(log_turn.size()) || columns!=11 ||
       sizeof(TurnSample)!=columns*sizeof(double))return -1;
    std::memcpy(buffer,log_turn.data(),n*sizeof(TurnSample));
    return 0;
}

struct Side {
    double x=0.,z=0.,shear=0.;
    // x is the closing coordinate in this finger's frame. z is upward.
    // At zero rotation the nominal contact lies at (-radius,-height).
    double locate(int sign,double start,const Plane& normal,double dx,double gap) {
        double radius=trial.side+sign*trial.offset;
        x=dx-radius;
        z=gap-trial.height;
        shear=-sign*(normal.c*x+normal.s*z);
        // Shift of the old plane crossing, excluding the slope contribution
        // from gap. Rotate its normal and preserve the centre offset.
        return (radius*(normal.c-std::cos(start))+
                   trial.height*(normal.s-std::sin(start)))/normal.c;
    }
    double torque(double across,double up)const{return x*up-z*across;}
};

struct Rotating {
    Side a,b;
    double angle=0.,omega=0.,mid=0.,moment=0.,energy=0.,work=0.;
    double total=0.,rate=0.,change=0.;
    bool released=false;
    Rotating() {
        require(trial.threshold>=.0001 && trial.side>.002 &&
            std::abs(trial.offset)<.45*trial.side && std::abs(trial.height)<.1 &&
            trial.inertia>=.000001 && trial.inertia<1.,"free object parameters");
        log_turn.clear();
    }
    void start(double height) {
        if(trial.release && height>=trial.threshold)released=true;
        mid=angle+.5*dt*omega;
        total=0.;
    }
    double predict(double h,double x_a,double up_a,double x_b,double up_b) {
        moment=a.torque(x_a,up_a)-b.torque(x_b,up_b);
        rate=released?omega+h*moment/trial.inertia:0.;
        change=.5*h*(omega+rate);
        return change;
    }
    void accept(double h){
        total+=moment*(h/dt);
        work+=moment*change;
        angle+=change;
        omega=rate;
        energy=.5*trial.inertia*sq(omega);
    }
    void record() const {
        log_turn.push_back({double(released),angle,omega,total,mid,a.x,b.x,
                               a.z,b.z,work,work-energy});
    }
};

// Convert the normal stiffness to an equivalent horizontal one. Account
// for the change of elastic energy before moving the reference surface.
template<class Motor> inline void orient(Motor& axis,World& w,double pad,const Plane& p){
    double original=axis.p.energy(axis.was_surface);
    w.pad=pad/(p.c*p.c);
    axis.p.work+=original-axis.p.energy(axis.was_surface);
}
