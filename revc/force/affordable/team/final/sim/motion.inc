// Force feedback moves a compliant reference. Integrate its travel,
// not torque throughout an unknown gap. A nominal compression map
// estimates how much spring motion the next change in force requires.
double point=0.,last_request=0.,move=0.,feed=0.;
// learn investigator: per-contact relaxation predictor (law.relax). On a steady
// request it fits v(t) = A exp(-(t-t0)/tau) to the controller's own commanded
// velocity over [relax_t0, relax_t0+relax_T] after the request settles (tau from
// a fixed log grid, A by least squares), then feeds the prediction forward as a
// velocity so the force loop need not hold an error to supply it.
static constexpr int RK=12;
double rx_t=0.,rx_ref=-1.,rx_A=0.,rx_tau=1.,rx_svv=0.,rx_svb[RK]={},rx_sbb[RK]={};
int rx_state=0;   // 0 waiting, 1 fitting, 2 predicting
double relax_ff(double set,bool opening,double elapsed) {
    if(!c.relax) return 0.;
    if(set<c.relax_min || opening || abs(set-rx_ref)>c.relax_jump) {
        rx_ref=set;rx_t=0.;rx_state=0;rx_svv=0.;
        for(int k=0;k<RK;++k) rx_svb[k]=rx_sbb[k]=0.;
        return 0.;
    }
    rx_t+=elapsed;
    if(rx_state==0 && rx_t>=c.relax_t0) rx_state=1;
    if(rx_state==1) {
        double s=rx_t-c.relax_t0;
        for(int k=0;k<RK;++k) {
            double tk=.02*std::pow(250.,k/(RK-1.));    // 0.02 ... 5 s
            double b=std::exp(-s/tk);
            rx_svb[k]+=move*b;rx_sbb[k]+=b*b;
        }
        rx_svv+=move*move;
        if(s>=c.relax_T) {
            double best=1e300;
            for(int k=0;k<RK;++k) {
                double r=rx_svv-sq(rx_svb[k])/rx_sbb[k];
                if(r<best) {best=r;rx_tau=.02*std::pow(250.,k/(RK-1.));rx_A=rx_svb[k]/rx_sbb[k];}
            }
            rx_state=2;
        }
        return 0.;
    }
    if(rx_state==2)
        return c.relax*clamp(rx_A*std::exp(-(rx_t-c.relax_t0)/rx_tau),-c.relax_max,c.relax_max);
    return 0.;
}

double length(double f,double object) const {
    f=max(f,0.);
    double tendon=2*f/(c.spring+std::sqrt(c.spring*c.spring+2*c.spring_curve*f));
    double shell=std::cbrt(1.e-12+f/9e8);
    for(int i=0;i<3;++i)
        shell-=(shell*(23.7+9e8*sq(shell))-f)/(23.7+2.7e9*sq(shell));
    double in=min(shell,.00026);
    if(shell>in) {
        double rest=max(0.,f-in*(23.7+9.e8*sq(in)));
        double a=23.7+2.7e9*sq(in);
        double b=24000./.00035+5.4e9*in;
        double knee=.00035;
        double threshold=knee*(a+.5*b*knee);
        in+=rest>threshold ? knee+(rest-threshold)/(a+b*knee) :
                      2*rest/(a+std::sqrt(a*a+2*b*rest));
    }
    return tendon+in+object*std::sqrt(f);
}

void shaped(const Intent& u,double elapsed) {
    double set=u.target;
    double force=max(0.,mean);
    double error_f=set-mean;
    double fmid=max(.001,.5*(set+force));
    double comp=1./std::sqrt(sq(c.spring)+2.*c.spring_curve*fmid)
                       +.50*c.model_d/std::sqrt(fmid);
    // Use one response for the first flexure and another for a loaded
    // elastic cable. This is a scheduling signal, not measured stiffness.
    comp+=.014/(1.+sq(fmid/.012))+.000055;
    comp=clamp(comp,.00025,.025);
    const bool active=abs(set-last_request)>1.e-10;
    double desired=0.;
    if(active && last_request>0. && set>0.)
        desired=c.spring_v*(length(set,c.model_d)-length(last_request,c.model_d))/elapsed;
    desired=clamp(desired,-c.max_speed,c.max_speed);
    feed+=-std::expm1(-tau*c.rate_hz*elapsed)*(desired-feed);
    last_request=set;
    double mix=c.mode>=4. ? clamp((max(set,force)-c.near_newton)/
                     (c.far_newton-c.near_newton),0.,1.) : 1.;
    double rate=mix*c.omega+(1.-mix)*c.near_rate;
    double correction=rate*comp*error_f;
    correction+=relax_ff(set,u.opening,elapsed);
    if(force<c.wall_start && set>0.) {
        double blend=std::min(1.,force/c.wall_start);
        double search=clamp(2.*correction,-c.seek,c.seek);
        correction=search+(correction-search)*blend;
    }
    if(set<.020 && force<.02)
        correction=clamp(correction,-c.seek,c.seek);
    double v_limit=mix*c.max_speed+(1.-mix)*c.near_speed;
    double req=clamp(correction+feed,-v_limit,v_limit);
    if(u.opening) req=clamp((-point-.00016)*100.,-c.leave,c.leave);
    double prev=move;
    move+=-std::expm1(-tau*c.approach_hz*elapsed)*(req-move);
    point=clamp(point+move*elapsed,x-c.slew_track,x+c.slew_track);
    double desired_v=c.ff*move;
    double position=c.reference_k*(point-x);
    double drag=c.kd*(desired_v-velocity);
    double assist=c.coulomb+c.traction*force;
    double sign=std::tanh((move+position/c.kd)/c.friction_speed);
    demand=(u.opening?0.:set)+position+drag+c.drag*move+c.guide*x+
             sign*assist+c.force_direct*error_f;
    demand+=c.inertia_feed*c.mass*clamp((move-prev)/elapsed,-4.,4.);
    double step=clamp(demand/c.newton_A,-c.max_I,c.max_I);
    wanted=clamp(step,wanted-c.slew*elapsed,wanted+c.slew*elapsed);
    want_v=move;
    error=error_f;
    last_f=set;
}
