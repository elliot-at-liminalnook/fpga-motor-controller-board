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
// embed2: fault hooks, plausibility guard, MCU (float32, recursive) form.
static constexpr int MK=24;
float m_svb[MK]={},m_sbb[MK]={},m_b[MK]={},m_d[MK]={},m_tk[MK]={},m_svv=0.f,m_p=0.f,m_pd=1.f;
int m_cnt=0,m_K=12;
// Level 3 independently checks the parameters actually used against the
// accumulated observations. A corrupted time constant changes the bin.
bool consistent_fit() const {
    for(int k=0;k<m_K;++k) {
        if(rx_tau!=m_tk[k]) continue;
        double residual=m_svv-2.*rx_A*m_svb[k]+rx_A*rx_A*m_sbb[k];
        return m_svv>0.f && residual>=-1e-4*m_svv && residual<=.10*m_svv;
    }
    return false;
}
double rx_bad=0.,rx_last=0.;
bool rx_off=false,rx_checked=false;
void rx_faults() {   // embed2 fault injection on the finished fit (deployed code has none)
    if(c.rx_fault==1.) rx_A*=c.rx_fault_k;
    if(c.rx_fault==2.) rx_A=std::nan("");
    if(c.rx_fault==4.) {rx_tau=5.;rx_A*=c.rx_fault_k;}
    if(c.rx_fault==5.) {rx_A=c.rx_fault_v;rx_tau=1e9;}   // constant feed-forward (authority test)
}
double relax_frozen() {   // learn's fit, verbatim, plus the fault hooks
    if(rx_state==1) {
        double s=rx_t-c.relax_t0;
        const double mv=c.rx_fault==3. ? move+c.rx_fault_v : move;
        for(int k=0;k<RK;++k) {
            double tk=.02*std::pow(250.,k/(RK-1.));    // 0.02 ... 5 s
            double b=std::exp(-s/tk);
            rx_svb[k]+=mv*b;rx_sbb[k]+=b*b;
        }
        rx_svv+=mv*mv;
        if(s>=c.relax_T) {
            double best=1e300;
            for(int k=0;k<RK;++k) {
                double r=rx_svv-sq(rx_svb[k])/rx_sbb[k];
                if(r<best) {best=r;rx_tau=.02*std::pow(250.,k/(RK-1.));rx_A=rx_svb[k]/rx_sbb[k];}
            }
            rx_faults();
            rx_state=2;
        }
        return 0.;
    }
    if(rx_state==2)
        return c.relax*clamp(rx_A*std::exp(-(rx_t-c.relax_t0)/rx_tau),-c.relax_max,c.relax_max);
    return 0.;
}
double relax_mcu(double elapsed) {
    // Microcontroller form: float32 only; the decay factors d_k = exp(-dt/tau_k)
    // are constants (a flash table on the MCU, computed here once per contact);
    // b_k advances by one multiply per sample, so no exp() runs in the loop.
    const int dec=int(c.rx_dec);
    if(rx_state==1) {
        if(m_cnt==0) {
            m_K=int(c.rx_grid);
            const float dt=float(dec*elapsed);
            for(int k=0;k<m_K;++k) {
                m_tk[k]=.02f*std::pow(250.f,float(k)/float(m_K-1));
                m_d[k]=std::exp(-dt/m_tk[k]);m_b[k]=1.f;m_svb[k]=m_sbb[k]=0.f;
            }
            m_svv=0.f;
        }
        if(m_cnt++%dec==0) {
            const float mv=float(c.rx_fault==3. ? move+c.rx_fault_v : move);
            for(int k=0;k<m_K;++k) {m_svb[k]+=mv*m_b[k];m_sbb[k]+=m_b[k]*m_b[k];m_b[k]*=m_d[k];}
            m_svv+=mv*mv;
        }
        const double s=rx_t-c.relax_t0;
        if(s>=c.relax_T) {
            float best=3e38f;int kb=0;
            for(int k=0;k<m_K;++k) {
                const float r=m_svv-m_svb[k]*m_svb[k]/m_sbb[k];
                if(r<best) {best=r;kb=k;}
            }
            rx_A=m_svb[kb]/m_sbb[kb];rx_tau=m_tk[kb];
            rx_faults();
            m_p=float(rx_A)*std::exp(-float(s)/float(rx_tau));
            m_pd=std::exp(-float(dec*elapsed)/float(rx_tau));
            m_cnt=0;rx_state=2;
        }
        return 0.;
    }
    if(rx_state==2) {
        if(m_cnt++%dec==0) m_p*=m_pd;
        const float lim=float(c.relax_max);
        return c.relax*double(clamp(m_p,-lim,lim));
    }
    return 0.;
}
double relax_ff(double set,bool opening,double elapsed,double error_f) {
    if(!c.relax) return 0.;
    if(set<c.relax_min || opening || abs(set-rx_ref)>c.relax_jump) {
        rx_ref=set;rx_t=0.;rx_state=0;rx_svv=0.;
        for(int k=0;k<RK;++k) rx_svb[k]=rx_sbb[k]=0.;
        m_cnt=0;rx_off=false;rx_checked=false;rx_bad=0.;rx_last=0.;
        return 0.;
    }
    rx_t+=elapsed;
    if(rx_state==0 && rx_t>=c.relax_t0) rx_state=1;
    double ff=c.rx_impl==0. ? relax_frozen() : relax_mcu(elapsed);
    if(c.rx_guard && rx_state==2) {
        // Plausibility: a finite output, and a force error that the feed-forward
        // is not holding open. Either failure turns the predictor off for the
        // rest of this contact (plain mode 4); it re-arms on the next request.
        if(!std::isfinite(ff) || !std::isfinite(rx_A)) rx_off=true;
        if(c.rx_guard>=2. && !rx_checked) {
            // Fit check (rx_guard 2): a fit whose starting prediction already
            // exceeds the clamp is extrapolating beyond its authority; reject it
            // before it acts. Catches NaN too (comparison is false).
            rx_checked=true;
            const double p0=rx_A*std::exp(-(rx_t-c.relax_t0)/rx_tau);
            if(!(abs(p0)<=c.relax_max)) rx_off=true;
            if(c.rx_guard>=3. && (!c.rx_impl || !consistent_fit())) rx_off=true;
        }
        rx_bad=abs(error_f)>c.rx_gerr ? rx_bad+elapsed : 0.;
        if(rx_bad>=c.rx_gtime) rx_off=true;
        if(rx_off) ff=0.;
    }
    rx_last=ff;
    return ff;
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
    correction+=relax_ff(set,u.opening,elapsed,error_f);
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
