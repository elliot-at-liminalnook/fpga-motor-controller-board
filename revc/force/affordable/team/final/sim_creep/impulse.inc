// Control investigator: event-triggered adaptive impulse hold (mode 5).
// Rationale (calculation): with a lossy gear the static friction band
// dry+per_load*F exceeds the load, so the output does not respond to current
// inside the band and any integrating loop winds up and lurches (stick-slip).
// Instead: hold the current at the band middle (set/newton_A), and when the
// slowly filtered force error leaves a deadband, fire one rectangular current
// pulse of amplitude a_dir above/below the middle for width w_dir, then wait
// imp_settle and measure the force change. Displacement grows with w^2, so
// the width is adapted by sqrt(desired/observed). If nothing moved, raise the
// amplitude (breakaway search). Uses only the force reading, own commands and
// nominal constants (newton_A, coulomb, traction). Yang & Tomizuka (1988)
// describe adaptive pulse-width control for stiction; this is a variant.
double imp_got=0.,imp_wlast=0.,imp_f=0.,imp_entry=0.,imp_still=0.,imp_last=0.,imp_before=0.,imp_req=0.;
double imp_amp[2]={0.,0.},imp_w[2]={0.,0.};
double imp_slope=0.,imp_idle_t=0.,imp_idle_f=0.,imp_since=0.;
int imp_state=0,imp_count=0,imp_dir=0,imp_pulses=0;
bool imp_on=false,imp_init=false;

void impulse(const Intent& u,double elapsed) {
    double set=u.target;
    if(!imp_init) {imp_f=mean;imp_init=true;}
    imp_f+=-std::expm1(-tau*c.imp_fc*elapsed)*(mean-imp_f);
    if(abs(set-imp_last)>1.e-12 && !imp_on) imp_still=0.; else imp_still+=elapsed;
    imp_last=set;
    if(!imp_on) {
        if(u.opening || set<c.imp_min || imp_still<c.imp_quiet) return;
        imp_on=true;imp_entry=set;imp_state=0;imp_count=0;
        if(imp_amp[0]==0.) {
            double band=(c.coulomb+c.traction*set)/c.newton_A;
            imp_amp[0]=imp_amp[1]=c.imp_margin*band;
            imp_w[0]=imp_w[1]=c.imp_width;
        }
    }
    if(u.opening || abs(set-imp_entry)>c.imp_jump || set<c.imp_min) {
        imp_on=false;imp_still=0.;return;
    }
    const double hold=c.imp_hold*set/c.newton_A;
    const double err=set-imp_f;
    double cur=hold;
    imp_since+=elapsed;
    // Drift (relaxation) estimate from idle intervals, when the gear is still.
    const double pred=err-(c.imp_drift ? imp_slope*(c.imp_settle+imp_w[err>0]) : 0.);
    if(c.imp_big>0. && imp_state==0 && abs(err)>c.imp_big) {
        imp_idle_t=0.;imp_idle_f=imp_f;
        return;                       // large error: leave the mode 4 demand in charge
    }
    if(imp_state==1 || imp_state==4) { // firing (4 = second half of a split pulse)
        cur=hold+imp_dir*imp_amp[imp_dir>0];
        if(--imp_count<=0) {
            if(imp_state==1 && c.imp_split) {
                imp_state=3;imp_count=max(1,int(std::lround(c.imp_gap/elapsed)));
            } else {imp_state=2;imp_count=int(std::lround(c.imp_settle/elapsed));}
        }
    } else if(imp_state==3) {          // gap between halves (input shaping)
        if(--imp_count<=0) {
            imp_state=4;
            imp_count=max(1,int(std::lround(imp_w[imp_dir>0]/std::sqrt(2.)/elapsed)));
        }
    } else if(imp_state==2) {          // settling, then learn
        if(--imp_count<=0) {
            imp_state=0;imp_idle_t=0.;imp_idle_f=imp_f;
            const int k=imp_dir>0;
            double got=(imp_f-imp_before-(c.imp_drift ? imp_slope*imp_since : 0.))*imp_dir;
            imp_got=got;imp_wlast=imp_w[k];
            // Desired change of one pulse: a fraction of the error, capped so a
            // single correction cannot exceed imp_step (ripple budget).
            double want=c.imp_target*min(abs(imp_req),c.imp_step);
            if(c.imp_adapt) {
                if(got<.25*want) imp_amp[k]*=c.imp_grow;   // did not break away
                else {
                    imp_w[k]*=clamp(std::sqrt(want/got),.6,1.5);
                    // Too strong even at the shortest width: lower the amplitude.
                    if(got>2.5*want && imp_w[k]<=c.imp_wmin*1.0001) imp_amp[k]/=c.imp_grow;
                }
                imp_w[k]=clamp(imp_w[k],c.imp_wmin,c.imp_wmax);
                imp_amp[k]=clamp(imp_amp[k],0.,c.max_I-abs(hold));
            }
        }
    } else if(imp_idle_t+=elapsed, abs(pred)>c.imp_band) {  // idle: fire on (predicted) error
        if(c.imp_drift && imp_idle_t>.004)
            imp_slope+=c.imp_slope_gain*((imp_f-imp_idle_f)/imp_idle_t-imp_slope);
        imp_dir=pred>0?1:-1;
        imp_before=imp_f;imp_req=pred;imp_since=0.;
        imp_state=1;++imp_pulses;
        imp_count=max(1,int(std::lround(imp_w[imp_dir>0]/(c.imp_split?std::sqrt(2.):1.)/elapsed)));
        cur=hold+imp_dir*imp_amp[imp_dir>0];
    }
    wanted=clamp(cur,-c.max_I,c.max_I);
}
