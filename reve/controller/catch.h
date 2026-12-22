#ifndef REVE_CATCH_H
#define REVE_CATCH_H
/* Timed 1 kHz reaction inside an existing pressure mode. A supported
   grasp and a separately authorized force ceiling are prerequisites.
   The maximum reading is a guard against overshoot only. Actual force
   and separate protection do not follow from this command. */
struct ECatchPlan {
    double initial,high,late,rate,late_rate,predict,reserve;
};

struct ECatch {
    unsigned ticks;
    double last,reading,slope;
    unsigned bad;
};
static inline int ecatch_valid(double x,double low,double high){return x>=low && x<=high;}
static inline double ecatch_clip(double x,double low,double high){
    return x<low?low:x>high?high:x;
}

/* A negative return denies this action. The application has to invoke
   its independent invalid-observation and load-transfer response. */
static inline double ecatch_next(struct ECatch *s,const struct ECatchPlan *p,
                                 double estimate,unsigned live,unsigned max_age,
                                 unsigned sample_age) {
    if(!s)return -1.;
    if(!p || live!=1u || sample_age>max_age || max_age>2u ||
       !ecatch_valid(estimate,0.,7.5) || !ecatch_valid(p->initial,4.5,7.1) ||
       !ecatch_valid(p->high,p->initial,7.1) || !ecatch_valid(p->late,0.,100.) ||
       !ecatch_valid(p->rate,10.,500.) || !ecatch_valid(p->late_rate,5.,500.) ||
       !ecatch_valid(p->predict,0.,6.) || !ecatch_valid(p->reserve,0.,1.) ||
       !ecatch_valid(s->slope,-.65,.65) || !ecatch_valid(s->reading,0.,7.5) ||
       s->ticks>=600u || (s->ticks && !ecatch_valid(s->last,4.5,p->high)))s->bad=1u;
    if(s->bad)return -1.;
    if(!s->ticks){s->last=4.5;s->reading=estimate;}
    double derivative=ecatch_clip(estimate-s->reading,-.65,.65);
    s->slope=.5*(derivative+s->slope);
    s->reading=estimate;
    int second=s->ticks++>=p->late;
    double inc=(second?p->late_rate:p->rate)*.001;
    double goal=second?p->high:p->initial;
    double alarm=estimate+p->predict*(s->slope>0.?s->slope:0.)-(7.5-p->reserve);
    if(p->predict>0.)goal-=ecatch_clip(alarm,0.,.8);
    s->last=ecatch_clip(s->last+ecatch_clip(goal-s->last,-inc,inc),4.5,p->high);
    return s->last;
}
#endif
